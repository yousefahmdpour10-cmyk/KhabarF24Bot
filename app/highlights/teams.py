"""
Teams

شناسایی تیم‌های پرطرفدار در عنوان فارسی خبر («خلاصه بازی آرسنال ۳ - منچستریونایتد ۲»).

- متن اول نرمال می‌شود (ی/ک عربی، نیم‌فاصله، رقم فارسی).
- نام‌های طولانی‌تر اول بررسی و از متن حذف می‌شوند: «اینتر میلان» قبل از «میلان»
  و «اینتر میامی» قبل از «اینتر»، تا اشتباه نشوند.
- «رم» و «لیل» فقط به‌صورت کلمه‌ی کامل جور می‌شوند (نه داخل «رمضان»).
برای افزودن تیم فقط TEAMS را ویرایش کن.
"""

import html
import re
from typing import Dict, List, Tuple

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def norm(text) -> str:
    text = html.unescape(str(text or ""))
    text = (
        text.translate(_DIGITS)
        .replace("ي", "ی")
        .replace("ك", "ک")
        .replace("\u200c", " ")
        .replace("\u200f", "")
        .replace("\u200e", "")
    )
    return re.sub(r"\s+", " ", text).strip()


# نام نمایشی ← (گروه، [الگوها])؛ فاصله‌ی داخل الگو «نیم‌فاصله/فاصله/هیچ» را می‌پذیرد
TEAMS: Dict[str, Tuple[str, List[str]]] = {
    # انگلیس
    "منچستریونایتد": ("foreign", ["منچستر یونایتد", "منچستر یو"]),
    "چلسی": ("foreign", ["چلسی"]),
    "آرسنال": ("foreign", ["آرسنال"]),
    "لیورپول": ("foreign", ["لیورپول"]),
    "منچسترسیتی": ("foreign", ["منچستر سیتی"]),
    "تاتنهام": ("foreign", ["تاتنهام"]),
    # ایتالیا
    "اینتر": ("foreign", ["اینتر میلان", "اینتر"]),
    "میلان": ("foreign", ["آ ث میلان", "میلان"]),
    "رم": ("foreign", ["رم"]),
    "یوونتوس": ("foreign", ["یوونتوس"]),
    "ناپولی": ("foreign", ["ناپولی"]),
    "لاتزیو": ("foreign", ["لاتزیو"]),
    # فرانسه
    "پاری‌سن‌ژرمن": ("foreign", ["پاری سن ژرمن", "پاریس سن ژرمن", "پی اس جی"]),
    "لیل": ("foreign", ["لیل"]),
    "موناکو": ("foreign", ["موناکو"]),
    # آلمان
    "بایرن مونیخ": ("foreign", ["بایرن مونیخ", "بایرن"]),
    "لورکوزن": ("foreign", ["بایر لورکوزن", "لورکوزن"]),
    "دورتموند": ("foreign", ["بوروسیا دورتموند", "دورتموند"]),
    "لایپزیگ": ("foreign", ["آر بی لایپزیگ", "لایپزیگ"]),
    # اسپانیا
    "بارسلونا": ("foreign", ["بارسلونا"]),
    "رئال مادرید": ("foreign", ["رئال مادرید"]),
    "اتلتیکو مادرید": ("foreign", ["اتلتیکو مادرید", "اتلتیکو"]),
    "والنسیا": ("foreign", ["والنسیا"]),
    "رئال بتیس": ("foreign", ["رئال بتیس", "بتیس"]),
    # پرتغال
    "اسپورتینگ": ("foreign", ["اسپورتینگ لیسبون", "اسپورتینگ"]),
    "پورتو": ("foreign", ["پورتو"]),
    # تیم‌های رونالدو و مسی (باشگاه و ملی)
    "النصر": ("star", ["النصر"]),
    "اینترمیامی": ("star", ["اینتر میامی"]),
    "پرتغال": ("star", ["پرتغال"]),
    "آرژانتین": ("star", ["آرژانتین"]),
    # لیگ برتر ایران
    "استقلال": ("iran", [r"استقلال(?!\s*خوزستان)"]),
    "پرسپولیس": ("iran", ["پرسپولیس"]),
    "سپاهان": ("iran", ["سپاهان"]),
    "تراکتور": ("iran", ["تراکتور"]),
}

_L = "آ-ی"


def _compile(alias: str):
    pattern = alias if any(c in alias for c in "(?\\") else re.escape(alias).replace(r"\ ", r"\s*")
    return re.compile(rf"(?<![{_L}])" + pattern + rf"(?![{_L}])")


# (طول الگو، نام، regex)؛ طولانی‌ترین اول
_ALIASES = sorted(
    (
        (len(alias), name, _compile(alias))
        for name, (group, aliases) in TEAMS.items()
        for alias in aliases
    ),
    key=lambda item: -item[0],
)


def find_teams(text: str) -> List[str]:
    """نام‌های نمایشیِ تیم‌های شناخته‌شده، به ترتیب جای آمدن در متن."""

    work = norm(text)
    found: List[Tuple[int, str]] = []

    for _, name, regex in _ALIASES:
        while True:
            match = regex.search(work)

            if not match:
                break

            found.append((match.start(), name))
            work = work[: match.start()] + " " * (match.end() - match.start()) + work[match.end():]

    found.sort()
    names: List[str] = []

    for _, name in found:
        if name not in names:
            names.append(name)

    return names


def group_of(name: str) -> str:
    return TEAMS.get(name, ("", []))[0]
