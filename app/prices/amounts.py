"""
Amounts

خواندن و نوشتن مبلغ: رقم فارسی/عربی، جداکننده‌ی هزارگان، و عبارت‌هایی مثل
«۷۰۰ میلیون تومان» یا «۱ میلیارد و ۲۰۰ میلیون». خروجی همیشه «تومان» است.
"""

import re
from typing import Optional

_TO_ASCII = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬،", "01234567890123456789.,,")
_TO_PERSIAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

UNITS = {"میلیارد": 10 ** 9, "میلیون": 10 ** 6, "هزار": 10 ** 3}

_PART_RE = re.compile(
    r"(\d[\d,]*(?:\.\d+)?)\s*(میلیارد|میلیون|هزار)?"
)


def to_ascii(text) -> str:
    return str(text or "").translate(_TO_ASCII)


def fa_number(value, decimals: int = 0) -> str:
    """۲۶٬۸۳۷٬۶۰۰ (با ویرگول لاتین، مثل نمونه‌ی خودت)."""

    if decimals:
        text = f"{value:,.{decimals}f}".replace(".", "٫")
    else:
        text = f"{int(round(value)):,}"

    return text.translate(_TO_PERSIAN)


def parse_amount(text) -> Optional[int]:
    """
    مبلغ به «تومان»؛ نامعلوم ← None.

    «۷۰۰ میلیون تومان» ← 700000000
    «۱ میلیارد و ۲۰۰ میلیون» ← 1200000000
    «۶۲,۵۰۰,۰۰۰ تومان» ← 62500000
    «۶۲۵,۰۰۰,۰۰۰ ریال» ← 62500000
    """

    plain = to_ascii(text)

    if not plain.strip():
        return None

    total = 0.0
    found = False

    for number, unit in _PART_RE.findall(plain):
        try:
            value = float(number.replace(",", ""))
        except ValueError:
            continue

        total += value * UNITS.get(unit, 1)
        found = True

    if not found or total <= 0:
        return None

    if "ریال" in plain:
        total /= 10

    return int(round(total))
