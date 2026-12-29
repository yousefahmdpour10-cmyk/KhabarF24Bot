"""
Jalali (شمسی)

تبدیل تاریخ میلادی به شمسی و نوشتن آن با رقم و اسم ماه فارسی.
الگوریتم دوره‌ی ۳۳ ساله (برای سال‌های ۱۲۰۶ تا ۱۵۰۰ شمسی دقیق است).
"""

from datetime import date, datetime, timedelta, timezone

# ایران ساعت تابستانی ندارد (سال ۱۴۰۱ لغو شد): همیشه UTC+3:30
TEHRAN_TZ = timezone(timedelta(hours=3, minutes=30))

MONTHS = (
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
)

_PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def to_jalali(value) -> tuple:
    """(سال، ماه، روز) شمسی؛ ورودی date یا datetime میلادی."""

    gy, gm, gd = value.year, value.month, value.day
    offsets = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    gy2 = gy + 1 if gm > 2 else gy

    days = (
        355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100
        + (gy2 + 399) // 400 + gd + offsets[gm - 1]
    )

    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461

    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365

    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30

    return jy, jm, jd


def now_tehran() -> datetime:
    return datetime.now(TEHRAN_TZ)


def format_jalali(value=None) -> str:
    """«۱۳ آذر ۱۴۰۵»؛ بدون ورودی: امروز به وقت تهران."""

    value = value or now_tehran()
    jy, jm, jd = to_jalali(value)

    return f"{jd} {MONTHS[jm - 1]} {jy}".translate(_PERSIAN_DIGITS)


def format_time(value=None) -> str:
    """«۱۱:۰۰» به وقت تهران."""

    value = value or now_tehran()
    return value.strftime("%H:%M").translate(_PERSIAN_DIGITS)


def format_jalali_numeric(value=None) -> str:
    """«1405/10/07» (رقم لاتین)."""

    jy, jm, jd = to_jalali(value or now_tehran())
    return f"{jy}/{jm:02d}/{jd:02d}"


def format_time_latin(value=None) -> str:
    """«09:00» (رقم لاتین)."""

    return (value or now_tehran()).strftime("%H:%M")


_CLOCKS_FULL = "🕛🕐🕑🕒🕓🕔🕕🕖🕗🕘🕙🕚"   # ۱۲، ۱، ۲ ... ۱۱
_CLOCKS_HALF = "🕧🕜🕝🕞🕟🕠🕡🕢🕣🕤🕥🕦"   # ۱۲:۳۰، ۱:۳۰ ...


def clock_emoji(value=None) -> str:
    """ایموجی ساعتِ نزدیک‌ترین نیم‌ساعت (۰۹:۰۰ ← 🕘، ۱۵:۰۰ ← 🕒، ۲۲:۰۰ ← 🕙)."""

    value = value or now_tehran()
    half_hours = round((value.hour * 60 + value.minute) / 30) % 48
    hour12 = (half_hours // 2) % 12
    return (_CLOCKS_HALF if half_hours % 2 else _CLOCKS_FULL)[hour12]
