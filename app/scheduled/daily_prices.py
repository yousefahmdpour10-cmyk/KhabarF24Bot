"""
Daily Prices

پست قیمت (طلا، سکه، ارز، گوشی، خودرو) سه بار در روز به وقت تهران:
۰۹:۰۰، ۱۵:۰۰ و ۲۲:۰۰ (= ۰۵:۳۰، ۱۱:۳۰ و ۱۸:۳۰ UTC؛ تهران UTC+3:30 و بدون ساعت تابستانی).

- ربات هر ۶ ساعت اجرا می‌شود و این حلقه هر دقیقه ساعت را می‌سنجد.
- هر نوبت فقط یک‌بار در روز: در data/state/prices.json (همان پوشه‌ی cache) ثبت می‌شود.
- اگر ربات دیر برسد، تا CATCHUP_HOURS ساعت بعد از نوبت هم می‌فرستد؛ بعد از آن آن
  نوبت را رد می‌کند (پست «۹ صبح» ظهر معنی ندارد).
- دقت: اگر موارد اصلی کم بود (کمتر از MIN_CORE از ۶ تا)، پست نمی‌رود و هر
  RETRY_MINUTES دقیقه دوباره امتحان می‌شود؛ پست ناقص منتشر نمی‌شود.
- فلش‌ها (🟢🔺 🔴🔻 ⚪) نسبت به «پست قبلی» هستند.
- نوبت ۰۹:۰۰: اگر خودروها هنوز نیامده‌اند تا ۰۹:۳۰ صبر می‌کند (خبر قیمت خودرو
  کمی بعد از ۹ می‌آید).
"""

import asyncio
import time
from datetime import datetime, timedelta
from typing import Dict, Optional

from app.utils.logger import logger

from app.prices import articles, post, providers
from app.prices.jalali import now_tehran

POST_SLOTS = ((9, 0), (15, 0), (22, 0))
CATCHUP_HOURS = 3
CHECK_EVERY_SECONDS = 60
RETRY_MINUTES = 10

CORE_KEYS = ("gold18", "coin_full", "ounce", "usd", "usdt", "btc")
MIN_CORE = 4

# خبر قیمت خودرو معمولاً کمی بعد از ۹ می‌آید: تا ۰۹:۳۰ منتظر می‌مانیم (هر ۱۰ دقیقه
# دوباره)، بعد از آن بدون خودرو (یا با آنچه پیدا شده) منتشر می‌شود.
SOFT_WAIT_MINUTES = 30
SOFT_MIN_CARS = 5


def _scheduled_time(now: datetime, slot=POST_SLOTS[0]) -> datetime:
    return now.replace(hour=slot[0], minute=slot[1], second=0, microsecond=0)


def _slot_key(slot) -> str:
    return f"{slot[0]:02d}:{slot[1]:02d}"


def _posted_slots(state: Dict, today: str) -> set:
    done = set((state.get("posted_slots") or {}).get(today, []))

    if state.get("posted_date") == today:  # نسخه‌ی قبلی (فقط ۰۹:۰۰)
        done.add(_slot_key(POST_SLOTS[0]))

    return done


def pick_slot(now: datetime, state: Dict):
    """(نوبت یا None، وضعیت): early | late | already | due."""

    today = now.strftime("%Y-%m-%d")
    done = _posted_slots(state, today)
    waiting = missed = False

    for slot in POST_SLOTS:
        if _slot_key(slot) in done:
            continue

        scheduled = _scheduled_time(now, slot)

        if now < scheduled:
            waiting = True
        elif now > scheduled + timedelta(hours=CATCHUP_HOURS):
            missed = True
        else:
            return slot, "due"

    if waiting:
        return None, "early"

    if missed:
        return None, "late"

    return None, "already"


def _collect(sources, previous: Dict):
    """(قیمت‌ها، یادداشت‌ها). کارِ سنگین و blocking؛ داخل thread اجرا می‌شود."""

    prices, notes = providers.collect_api_prices(previous)

    try:
        cars, phones, article_notes, _ = articles.collect_article_prices(sources)
        prices["cars"], prices["phones"] = cars, phones
        notes += article_notes
    except Exception as exc:
        notes.append(f"articles failed: {type(exc).__name__}: {exc}")

    return prices, notes


def build_news(text: str):
    """RawNews با متن آماده؛ TelegramPublisher آن را بدون Formatter می‌فرستد."""

    from app.models.raw_news import RawNews

    news = RawNews(
        source="KhabarF24",
        title="قیمت‌های امروز بازار",
        content="",
        summary="",
        url="",
    )
    news.prebuilt_text = text
    news.category = "economy"
    return news


async def maybe_publish(publisher, sources, now: Optional[datetime] = None, state_path=None) -> str:
    """
    یک بار بررسی. خروجی (برای لاگ و آزمون): 'posted' | 'already' | 'early' |
    'late' | 'retry' | 'failed'.
    """

    now = now or now_tehran()
    today = now.strftime("%Y-%m-%d")
    path = state_path or post.STATE_PATH
    state = post.load_state(path)

    slot, status = pick_slot(now, state)

    if slot is None:
        if status == "late" and state.get("late_logged") != today:
            logger.warning("DAILY_PRICES | window missed for %s; skipping that slot", today)
            state["late_logged"] = today
            post.save_state(state, path)

        return status

    scheduled = _scheduled_time(now, slot)

    # بعد از یک تلاش ناموفق، تا RETRY_MINUTES دقیقه صبر
    last_try = state.get("last_try_ts")

    if last_try and time.time() - last_try < RETRY_MINUTES * 60:
        return "retry"

    previous = post.previous_prices(state, today)
    state["last_try_ts"] = time.time()
    post.save_state(state, path)

    prices, notes = await asyncio.to_thread(_collect, sources, previous)
    core = sum(1 for key in CORE_KEYS if prices.get(key))

    if core < MIN_CORE:
        logger.warning(
            "DAILY_PRICES | only %d/%d core prices available; not posting, will retry in %d min | %s",
            core, len(CORE_KEYS), RETRY_MINUTES, " || ".join(notes[:4]),
        )
        return "retry"

    if (
        slot == POST_SLOTS[0]
        and len(prices.get("cars") or {}) < SOFT_MIN_CARS
        and now < scheduled + timedelta(minutes=SOFT_WAIT_MINUTES)
    ):
        logger.info(
            "DAILY_PRICES | only %d cars so far; waiting until %02d:%02d for today's car-price articles",
            len(prices.get("cars") or {}), slot[0], slot[1] + SOFT_WAIT_MINUTES,
        )
        return "retry"

    text, omitted = post.build_price_post(
        prices, previous, now, source_note="منبع: tgju · والکس · خبرگزاری‌ها"
    )

    if omitted:
        logger.info("DAILY_PRICES | omitted lines: %s", omitted)

    published = await publisher.publish(build_news(text))

    if not published:
        logger.warning("DAILY_PRICES | publish failed; will retry")
        return "failed"

    state = post.load_state(path)
    state = post.remember(state, today, prices)
    slots = {today: sorted(_posted_slots(state, today) | {_slot_key(slot)})}
    state["posted_slots"] = slots
    state.pop("posted_date", None)
    state.pop("last_try_ts", None)
    post.save_state(state, path)

    logger.info(
        "DAILY_PRICES | posted %s for %s | core=%d/%d | omitted=%d | chars=%d",
        _slot_key(slot), today, core, len(CORE_KEYS), len(omitted), len(text),
    )
    return "posted"


async def daily_prices_loop(publisher, deadline: float, sources=None) -> None:
    """حلقه‌ی پس‌زمینه تا پایان اجرای ربات (deadline = time.monotonic())."""

    if sources is None:
        from config.sources import load_sources

        sources = load_sources()

    logger.info("DAILY_PRICES | scheduler started (%s Tehran, catch-up %dh)", ", ".join(_slot_key(x) for x in POST_SLOTS), CATCHUP_HOURS)

    while time.monotonic() < deadline:
        try:
            await maybe_publish(publisher, sources)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("DAILY_PRICES | unexpected error")

        await asyncio.sleep(CHECK_EVERY_SECONDS)
