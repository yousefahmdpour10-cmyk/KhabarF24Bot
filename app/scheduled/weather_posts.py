"""
Weather Posts

گزارش هواشناسی در ساعت دقیق، از داخل خود ربات (مثل پست قیمت):
  ۰۷:۰۰ تهران ← هوای امروز
  ۲۲:۰۰ تهران ← پیش‌بینی هوای فردا

چرا نه cron گیت‌هاب: GitHub اجرای زمان‌بندی‌شده را گاهی ساعت‌ها دیر اجرا یا رد می‌کند
(پست «۰۷:۰۰» ساعت ۱۴:۰۰ آمد). ربات هر ۶ ساعت اجرا می‌شود و هر دقیقه ساعت را می‌سنجد.

- هر نوبت یک‌بار در روز (data/state/weather.json در همان cache).
- اگر ربات دیر برسد تا CATCHUP_HOURS ساعت بعد از نوبت هم می‌فرستد؛ بعد از آن آن نوبت
  رد می‌شود (هوای «امروز صبح» ظهر معنی ندارد).
- اگر انتشار شکست بخورد (داده‌ی کم، خطای تلگرام) هر RETRY_MINUTES دقیقه دوباره.
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Awaitable, Callable, Dict, Optional
from zoneinfo import ZoneInfo

from app.utils.logger import logger

IRAN_TZ = ZoneInfo("Asia/Tehran")

# (ساعت، دقیقه، گزارش)
WEATHER_SLOTS = ((7, 0, "today"), (22, 0, "tomorrow"))
CATCHUP_HOURS = 3
CHECK_EVERY_SECONDS = 60
RETRY_MINUTES = 10

STATE_PATH = Path(__file__).resolve().parents[2] / "data" / "state" / "weather.json"


def _key(slot) -> str:
    return f"{slot[0]:02d}:{slot[1]:02d}"


def _load(path) -> Dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save(state: Dict, path) -> None:
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        logger.warning("WEATHER_POSTS | cannot save state: %s", exc)


def pick_slot(now: datetime, state: Dict):
    """(نوبت یا None، وضعیت): due | early | late | already."""

    today = now.strftime("%Y-%m-%d")
    done = set((state.get("posted") or {}).get(today, []))
    waiting = missed = False

    for slot in WEATHER_SLOTS:
        if _key(slot) in done:
            continue

        start = now.replace(hour=slot[0], minute=slot[1], second=0, microsecond=0)

        if now < start:
            waiting = True
        elif now > start + timedelta(hours=CATCHUP_HOURS):
            missed = True
        else:
            return slot, "due"

    if waiting:
        return None, "early"

    return None, "late" if missed else "already"


async def maybe_publish(
    publish: Optional[Callable[[str], Awaitable[None]]] = None,
    now: Optional[datetime] = None,
    state_path=None,
) -> str:
    """یک بار بررسی. خروجی: posted | already | early | late | retry | failed."""

    now = now or datetime.now(IRAN_TZ)
    path = state_path or STATE_PATH
    state = _load(path)
    slot, status = pick_slot(now, state)

    if slot is None:
        return status

    last_try = state.get("last_try_ts")

    if last_try and time.time() - last_try < RETRY_MINUTES * 60:
        return "retry"

    state["last_try_ts"] = time.time()
    _save(state, path)

    if publish is None:
        from app.weather.daily_weather_publisher import publish_daily_weather as publish

    try:
        await publish(slot[2])
    except Exception:
        logger.exception("WEATHER_POSTS | %s (%s) failed; will retry in %d min", _key(slot), slot[2], RETRY_MINUTES)
        return "failed"

    today = now.strftime("%Y-%m-%d")
    state = _load(path)
    state["posted"] = {today: sorted(set((state.get("posted") or {}).get(today, [])) | {_key(slot)})}
    state.pop("last_try_ts", None)
    _save(state, path)

    logger.info("WEATHER_POSTS | posted %s (%s) for %s", _key(slot), slot[2], today)
    return "posted"


async def weather_posts_loop(deadline: float) -> None:
    """حلقه‌ی پس‌زمینه تا پایان اجرای ربات (deadline = time.monotonic())."""

    logger.info(
        "WEATHER_POSTS | scheduler started (%s Tehran, catch-up %dh)",
        ", ".join(f"{_key(s)} {s[2]}" for s in WEATHER_SLOTS),
        CATCHUP_HOURS,
    )

    while time.monotonic() < deadline:
        try:
            await maybe_publish()
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("WEATHER_POSTS | unexpected error")

        await asyncio.sleep(CHECK_EVERY_SECONDS)
