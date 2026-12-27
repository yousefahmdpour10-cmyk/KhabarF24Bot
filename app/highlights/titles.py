"""
Titles

خواندن «تیم‌ها، نتیجه و مسابقه» از عنوان خبر خلاصه‌ی بازی.

نمونه‌ها:
  «خلاصه بازی آرسنال 3 - منچستریونایتد 2»
  «خلاصه بازی آرسنال مقابل منچستر یونایتد را ببینید + ویدیو»
  «خلاصه بازی منچستر سیتی – چلسی؛ ۳ - ۳ (هفته پانزدهم لیگ برتر انگلستان)»
  «گل گهر 0 - پرسپولیس1 ؛ سرخ پوشان در مسیر پیروزی+خلاصه بازی, گل ها و حواشی»
"""

import re
from typing import Dict, Optional

from .teams import norm

KEYWORDS = ("خلاصه بازی", "خلاصه دیدار", "خلاصه مسابقه")

_PREFIX = re.compile(r"^\s*(?:فیلم|ویدیو|ویدئو)?\s*خلاصه\s+(?:بازی|دیدار|مسابقه)\s*")
_NOT_NAME = r"[^\d؛;()+|]"

_DIGI = re.compile(
    rf"^(?P<a>{_NOT_NAME}+?)\s*[–-]\s*(?P<b>{_NOT_NAME}+?)\s*"
    r"(?:[؛;]\s*(?P<sa>\d{1,2})\s*[–-]\s*(?P<sb>\d{1,2}))?\s*(?:\((?P<comp>[^)]*)\))?\s*$"
)
_SCORE = re.compile(
    rf"(?P<a>{_NOT_NAME}+?)\s*(?P<sa>\d{{1,2}})\s*[–-]\s*(?P<b>{_NOT_NAME}+?)\s*(?P<sb>\d{{1,2}})(?!\d)"
)
_VS = re.compile(
    rf"^(?P<a>{_NOT_NAME}+?)\s+(?:مقابل|با|در برابر)\s+(?P<b>{_NOT_NAME}+?)\s*(?:\((?P<comp>[^)]*)\))?\s*$"
)


def has_keyword(title: str) -> bool:
    plain = norm(title)
    return any(k in plain for k in KEYWORDS)


def parse_title(raw: str) -> Optional[Dict]:
    """{a, b, sa, sb, competition} یا None اگر دو تیم پیدا نشد."""

    text = norm(raw)
    text = re.sub(r"\s*را ببینید\b", " ", text)
    text = re.sub(r"\bببینید\b", " ", text)
    # هرچه بعد از «+» یا «|» است (ویدیو، لینک دانلود، نام سایت) خبر نیست
    text = re.split(r"\s*[+|]", text)[0]
    text = _PREFIX.sub("", text).strip(" ،,:-–")

    for pattern in (_DIGI, _SCORE, _VS):
        match = pattern.search(text)

        if not match:
            continue

        groups = match.groupdict()
        a = (groups.get("a") or "").strip(" ،,:-–")
        b = (groups.get("b") or "").strip(" ،,:-–")

        if len(a) < 2 or len(b) < 2 or len(a) > 40 or len(b) > 40:
            continue

        sa, sb = groups.get("sa"), groups.get("sb")

        return {
            "a": a,
            "b": b,
            "sa": int(sa) if sa is not None else None,
            "sb": int(sb) if sb is not None else None,
            "competition": (groups.get("comp") or "").strip(),
        }

    return None
