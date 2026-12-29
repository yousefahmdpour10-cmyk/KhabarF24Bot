"""
KhabarF24 Daily Weather Publisher

گزارش هواشناسی مراکز ۳۱ استان در یک پست تلگرام، با قالب همیشگی کانال:
- «today»: هوای امروز (حدود ۰۷:۰۰ تهران)
- «tomorrow»: پیش‌بینی فردا (حدود ۲۲:۰۰ تهران)

قالب: تیتر قرمز و خط‌های جداکننده، «نکات مهم» (برف/باران/مه، سردترین و گرم‌ترین)،
بعد یک خط کوتاه برای هر مرکز استان. ارقام فارسی؛ دمای منفی به‌صورت «منفی ۵°» تا در
متن راست‌به‌چپ وارونه دیده نشود.
"""

import asyncio
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from telegram import Bot

from config import settings
from app.weather.weather_service import WeatherService
from app.utils.logger import logger


IRAN_TZ = ZoneInfo("Asia/Tehran")

MAX_CONCURRENT_REQUESTS = 5
MAX_TELEGRAM_MESSAGE_LENGTH = 4000
RAIN_PROBABILITY_SHOWN_FROM = 40

DIVIDER = "━━━━━━━━━━━━━━━━"


# ============================================================
# ۳۱ استان ایران
# ============================================================

# نام استان، مرکز استان، عرض جغرافیایی، طول جغرافیایی
PROVINCES = [
    ("آذربایجان شرقی", "تبریز", 38.0962, 46.2738),
    ("آذربایجان غربی", "ارومیه", 37.5527, 45.0761),
    ("اردبیل", "اردبیل", 38.2498, 48.2933),
    ("اصفهان", "اصفهان", 32.6546, 51.6680),
    ("البرز", "کرج", 35.8400, 50.9391),
    ("ایلام", "ایلام", 33.6374, 46.4227),
    ("بوشهر", "بوشهر", 28.9234, 50.8203),
    ("تهران", "تهران", 35.6892, 51.3890),
    ("چهارمحال و بختیاری", "شهرکرد", 32.3256, 50.8644),
    ("خراسان جنوبی", "بیرجند", 32.8663, 59.2211),
    ("خراسان رضوی", "مشهد", 36.2972, 59.6067),
    ("خراسان شمالی", "بجنورد", 37.4747, 57.3290),
    ("خوزستان", "اهواز", 31.3183, 48.6706),
    ("زنجان", "زنجان", 36.6736, 48.4787),
    ("سمنان", "سمنان", 35.5769, 53.3921),
    ("سیستان و بلوچستان", "زاهدان", 29.4963, 60.8629),
    ("فارس", "شیراز", 29.5918, 52.5837),
    ("قزوین", "قزوین", 36.2688, 50.0041),
    ("قم", "قم", 34.6416, 50.8746),
    ("کردستان", "سنندج", 35.3149, 46.9988),
    ("کرمان", "کرمان", 30.2839, 57.0834),
    ("کرمانشاه", "کرمانشاه", 34.3142, 47.0650),
    ("کهگیلویه و بویراحمد", "یاسوج", 30.6682, 51.5879),
    ("گلستان", "گرگان", 36.8456, 54.4393),
    ("گیلان", "رشت", 37.2808, 49.5832),
    ("لرستان", "خرم‌آباد", 33.4878, 48.3558),
    ("مازندران", "ساری", 36.5633, 53.0601),
    ("مرکزی", "اراک", 34.0917, 49.6892),
    ("هرمزگان", "بندرعباس", 27.1832, 56.2666),
    ("همدان", "همدان", 34.7992, 48.5146),
    ("یزد", "یزد", 31.8974, 54.3569),
]


# ============================================================
# تاریخ شمسی، ساعت
# ============================================================

def gregorian_to_jalali(year, month, day):
    """تبدیل تاریخ میلادی به شمسی بدون کتابخانه‌ی خارجی. خروجی: سال، ماه، روز."""

    g_days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    j_days_in_month = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 29]

    gy = year - 1600
    gm = month - 1
    gd = day - 1

    g_day_no = 365 * gy + (gy + 3) // 4 - (gy + 99) // 100 + (gy + 399) // 400

    for i in range(gm):
        g_day_no += g_days_in_month[i]

    if gm > 1 and ((year % 4 == 0 and year % 100 != 0) or year % 400 == 0):
        g_day_no += 1

    g_day_no += gd
    j_day_no = g_day_no - 79
    j_np = j_day_no // 12053
    j_day_no %= 12053
    jy = 979 + 33 * j_np + 4 * (j_day_no // 1461)
    j_day_no %= 1461

    if j_day_no >= 366:
        jy += (j_day_no - 1) // 365
        j_day_no = (j_day_no - 1) % 365

    i = 0

    while i < 11 and j_day_no >= j_days_in_month[i]:
        j_day_no -= j_days_in_month[i]
        i += 1

    return jy, i + 1, j_day_no + 1


def jalali_numeric(moment: datetime) -> str:
    """«1405/10/08» (رقم لاتین، مثل پست قیمت)."""

    jy, jm, jd = gregorian_to_jalali(moment.year, moment.month, moment.day)
    return f"{jy:04d}/{jm:02d}/{jd:02d}"


_CLOCKS_FULL = "🕛🕐🕑🕒🕓🕔🕕🕖🕗🕘🕙🕚"
_CLOCKS_HALF = "🕧🕜🕝🕞🕟🕠🕡🕢🕣🕤🕥🕦"


def clock_emoji(moment: datetime) -> str:
    half_hours = round((moment.hour * 60 + moment.minute) / 30) % 48
    return (_CLOCKS_HALF if half_hours % 2 else _CLOCKS_FULL)[(half_hours // 2) % 12]


# ============================================================
# قالب‌بندی
# ============================================================

_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(value) -> str:
    return str(value).translate(_FA)


def format_temperature(value) -> str:
    """۱۰° | منفی ۵° (علامت منفی با حروف تا در متن راست‌به‌چپ جابه‌جا نشود)."""

    try:
        number = round(float(value))
    except (TypeError, ValueError):
        return "؟"

    return f"منفی {fa(abs(number))}°" if number < 0 else f"{fa(number)}°"


def temperature_range(low, high) -> str:
    return f"{format_temperature(low)} تا {format_temperature(high)}"


def rain_probability(value):
    try:
        number = round(float(value))
    except (TypeError, ValueError):
        return None

    return number if number >= RAIN_PROBABILITY_SHOWN_FROM else None


# گروه‌های «نکات مهم» به ترتیب اهمیت؛ هر شهر فقط در یک گروه می‌آید
BUCKETS = [
    ("thunder", "⛈️ رعدوبرق"),
    ("freezing", "🧊 باران یخ‌زن"),
    ("snow", "🌨️ برف"),
    ("rain", "🌧️ باران و رگبار"),
    ("fog", "🌫️ مه"),
]


def bucket_of(description: str):
    text = description or ""

    if "رعد" in text:
        return "thunder"

    if "یخ‌زن" in text:
        return "freezing"

    if "برف" in text or "دانه‌های یخ" in text:
        return "snow"

    if "باران" in text or "رگبار" in text or "نم‌نم" in text:
        return "rain"

    if text.startswith("مه"):  # «مه‌آلود»؛ نه «نیمه‌ابری»
        return "fog"

    return None


def _header_footer():
    try:
        from app.formatter.header import build_header
        from app.formatter.footer import build_footer

        return build_header("🌤️ هواشناسی", False), build_footer()
    except Exception:
        return (
            f"{DIVIDER}\n🔴 KhabarF24 | 🌤️ هواشناسی\n{DIVIDER}",
            f"{DIVIDER}\n📢 @KhabarF24",
        )


# ============================================================
# دریافت وضعیت یک استان
# ============================================================

async def fetch_province(service, semaphore, province, day_offset=0):
    name, capital, latitude, longitude = province

    async with semaphore:

        try:
            result = await service.get_weather(
                latitude=latitude,
                longitude=longitude,
                forecast_days=day_offset + 1,
            )

            if not result:
                logger.warning("Weather unavailable for %s", name)
                return name, capital, None

            daily = result.get("daily") or []

            if len(daily) <= day_offset:
                logger.warning("Weather: no day %s for %s", day_offset, name)
                return name, capital, None

            day = daily[day_offset]

            return name, capital, {
                "icon": day.get("icon") or "🌡️",
                "description": day.get("description") or "نامشخص",
                "min": day.get("temperature_min"),
                "max": day.get("temperature_max"),
                "rain_probability": day.get("precipitation_probability"),
            }

        except Exception:
            logger.exception("Weather failed for %s", name)
            return name, capital, None


# ============================================================
# ساخت پیام
# ============================================================

def build_weather_message(results, day="today", now=None):
    now = now or datetime.now(IRAN_TZ)
    tomorrow = day == "tomorrow"
    forecast_date = now + timedelta(days=1) if tomorrow else now

    header, footer = _header_footer()

    if tomorrow:
        title = "🌙 پیش‌بینی هوای فردا · مراکز استان‌ها"
        date_line = f"📅 فردا {jalali_numeric(forecast_date)} · {clock_emoji(now)} ساعت {now.strftime('%H:%M')}"
        tags = ["#هواشناسی", "#هوای_فردا"]
    else:
        title = "🌤️ هوای امروز · مراکز استان‌ها"
        date_line = f"📅 {jalali_numeric(forecast_date)} · {clock_emoji(now)} ساعت {now.strftime('%H:%M')}"
        tags = ["#هواشناسی", "#ایران"]

    valid = [(capital, w) for _, capital, w in results if w]

    # ---------- نکات مهم ----------
    highlights = []
    groups = {key: [] for key, _ in BUCKETS}

    for capital, w in valid:
        key = bucket_of(w["description"])

        if key:
            groups[key].append(capital)

    for key, label in BUCKETS:
        if groups[key]:
            highlights.append(f"{label}: {'، '.join(groups[key])}")

    if valid and not any(groups.values()):
        highlights.append("☀️ بارش یا مه قابل‌توجهی پیش‌بینی نشده")

    with_min = [(c, w) for c, w in valid if w["min"] is not None]
    with_max = [(c, w) for c, w in valid if w["max"] is not None]

    if with_min:
        city, w = min(with_min, key=lambda item: item[1]["min"])
        highlights.append(f"🥶 سردترین: {city} ({format_temperature(w['min'])})")

    if with_max:
        city, w = max(with_max, key=lambda item: item[1]["max"])
        highlights.append(f"🔥 گرم‌ترین: {city} ({format_temperature(w['max'])})")

    # ---------- خط هر شهر ----------
    def city_lines(compact=False):
        out = []

        for _, capital, w in results:
            if w is None:
                out.append(f"▫️ {capital}: داده در دسترس نیست")
                continue

            line = f"{w['icon']} {capital}: {temperature_range(w['min'], w['max'])}"

            if not compact:
                line += f" · {w['description']}"

            probability = rain_probability(w["rain_probability"])

            if probability is not None:
                line += f" · ☔ {fa(probability)}٪"

            out.append(line)

        return out

    def assemble(lines):
        parts = [header, title, date_line, ""]

        if highlights:
            parts += ["📌 نکات مهم"] + highlights + [""]

        parts += lines + ["", "🗞️ منبع: Open-Meteo", footer] + tags
        return "\n".join(parts)

    message = assemble(city_lines())

    if len(message) > MAX_TELEGRAM_MESSAGE_LENGTH:
        logger.warning("Weather message is too long (%s characters); dropping descriptions", len(message))
        message = assemble(city_lines(compact=True))

    if len(message) > MAX_TELEGRAM_MESSAGE_LENGTH:
        raise ValueError("گزارش هواشناسی از محدودیت طول پیام تلگرام بیشتر است.")

    return message


# ============================================================
# انتشار گزارش
# ============================================================

async def publish_daily_weather(day: str = "today"):

    if day not in ("today", "tomorrow"):
        raise ValueError("day باید today یا tomorrow باشد")

    if not settings.BOT_TOKEN:
        raise ValueError("BOT_TOKEN تنظیم نشده است")

    if not settings.CHANNEL_ID:
        raise ValueError("CHANNEL_ID تنظیم نشده است")

    logger.info("Starting weather publication (%s)", day)

    service = WeatherService()
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
    day_offset = 1 if day == "tomorrow" else 0

    results = await asyncio.gather(
        *[fetch_province(service, semaphore, province, day_offset) for province in PROVINCES]
    )

    successful = sum(1 for item in results if item[2] is not None)

    if successful < len(PROVINCES) // 2:
        # گزارش نیمه‌کاره منتشر نمی‌شود
        raise RuntimeError(f"Weather: only {successful}/{len(PROVINCES)} provinces available; not publishing")

    message = build_weather_message(results, day)

    async with Bot(token=settings.BOT_TOKEN) as bot:
        await bot.send_message(
            chat_id=settings.CHANNEL_ID,
            text=message,
            disable_web_page_preview=True,
        )

    logger.info("Weather report (%s) published. Successful provinces: %s/%s", day, successful, len(PROVINCES))
