"""
Telegram Cars

قیمت خودرو از یک کانال عمومی تلگرام که «لیست قیمت خودروهای داخلی» را چند بار در روز
با فرمت متنی می‌گذارد (پیش‌نمایش عمومی https://t.me/s/<کانال>).

فرمت لیست (نمونه‌ی ۷ دی ۱۴۰۵، ساعت ۱۴:۰۶؛ قیمت‌ها به میلیون تومان):
    #ایران_خودرو
    🚗 سورن (TU5P) — 3,320
    🚗 207 تیوتری — 2,780
    ...
    🕒 ۷ دی ۱۴۰۵ - ساعت ۱۴:۰۶

دقت:
- فقط پیام‌های «تازه» (حداکثر MAX_AGE_HOURS ساعت) و فقط وقتی لیست حداقل MIN_MODELS
  مدل از مدل‌های ما را داشته باشد؛ بقیه کنار گذاشته می‌شوند.
- برای هر مدل یک خطِ مشخص (پایه‌ترین نسخه) انتخاب می‌شود؛ نسخه‌ی اتومات/فول قاطی نمی‌شود.
- کانال را در catalog.CAR_TELEGRAM_CHANNELS (یا PRICE_CAR_CHANNELS) بگذار؛ تا خالی است
  این ماژول کاری نمی‌کند.
"""

import re
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

from bs4 import BeautifulSoup

from . import providers
from .amounts import parse_amount
from .catalog import CAR_RANGE, CAR_TELEGRAM_CHANNELS, CARS

MAX_AGE_HOURS = 6
MIN_MODELS = 5

# نام مدل در پست ما ← الگوی خطِ لیست کانال (بعد از نرمال‌سازی و حروف کوچک)
LINE_PATTERNS: Dict[str, str] = {
    "دنا": r"^دنا 6 دنده قالپاق",
    "پژو ۲۰۷": r"^207 تیوتری",
    "تارا": r"^تارا دستی",
    "سورن": r"^سورن \(tu5p\)",
    "رانا پلاس": r"^رانا پلاس",
    "شاهین": r"^شاهین بدون سانروف",
    "کوییک": r"^کوییک \(rs\)",
    "پراید ۱۵۱": r"^پراید 151 پاششی",
}

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
_LINE = re.compile(r"^\W*?(?P<name>[^\n—–]+?)\s*[—–-]\s*(?P<price>[\d,٬.]+)\s*$")


def _norm(text: str) -> str:
    text = str(text or "").translate(_DIGITS)
    text = text.replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    return re.sub(r"[ \t]+", " ", text).strip().lower()


def parse_list(text: str) -> Dict[str, int]:
    """{نام مدل ما: قیمت به تومان} از متن یک لیست؛ قیمت‌ها در متن «میلیون تومان» است."""

    found: Dict[str, int] = {}
    low, high = CAR_RANGE

    for raw in str(text or "").splitlines():
        line = _norm(raw)
        line = re.sub(r"^[^\w(]+", "", line)  # ایموجی ابتدای خط

        match = _LINE.match(line)

        if not match:
            continue

        name = match.group("name").strip()
        digits = re.sub(r"[^\d]", "", match.group("price"))

        if not digits:
            continue

        value = int(digits)
        value = value * 1_000_000 if value < 100_000 else value  # «3,320» ← ۳٫۳۲ میلیارد

        if not low <= value <= high:
            continue

        for ours, pattern in LINE_PATTERNS.items():
            if ours not in found and re.search(pattern, name):
                found[ours] = value

    return found


def messages(html: str) -> List[Tuple[Optional[datetime], str]]:
    """[(زمان پیام (UTC)، متن)] از صفحه‌ی عمومی کانال."""

    soup = BeautifulSoup(html or "", "html.parser")
    out = []

    for block in soup.select("div.tgme_widget_message"):
        text_tag = block.select_one("div.tgme_widget_message_text")

        if not text_tag:
            continue

        for br in text_tag.find_all("br"):
            br.replace_with("\n")

        stamp = None
        time_tag = block.select_one("a.tgme_widget_message_date time")

        if time_tag and time_tag.get("datetime"):
            try:
                stamp = datetime.fromisoformat(time_tag["datetime"].replace("Z", "+00:00"))
            except ValueError:
                stamp = None

        out.append((stamp, text_tag.get_text()))

    return out


def collect(now: Optional[datetime] = None, channels=None) -> Tuple[Dict[str, int], List[str]]:
    """(قیمت‌ها، یادداشت‌ها) تازه‌ترین لیست معتبر از کانال‌های تنظیم‌شده."""

    channels = tuple(CAR_TELEGRAM_CHANNELS if channels is None else channels)
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    notes: List[str] = []

    if not channels:
        return {}, ["telegram cars: no channel configured (catalog.CAR_TELEGRAM_CHANNELS)"]

    best: Dict[str, int] = {}
    best_time: Optional[datetime] = None

    for channel in channels:
        status, html, error = providers.http_get(f"https://t.me/s/{channel}", timeout=20)
        notes.append(f"telegram cars: @{channel} -> HTTP {status or 'ERR'}" + (f" | {error}" if error else ""))

        if status != 200:
            continue

        for stamp, text in reversed(messages(html)):  # تازه‌ترین اول
            if "لیست قیمت" not in _norm(text) and "خودرو" not in _norm(text):
                continue

            prices = parse_list(text)

            if len(prices) < MIN_MODELS:
                continue

            if stamp is None or now - stamp > timedelta(hours=MAX_AGE_HOURS):
                notes.append(f"  [stale] newest list is {'undated' if stamp is None else str(now - stamp).split('.')[0] + ' old'}; ignored")
                break

            if best_time is None or stamp > best_time:
                best, best_time = prices, stamp

            notes.append(f"  [ok] list from {stamp.isoformat()} with {len(prices)} of {len(LINE_PATTERNS)} models")
            break

    return best, notes
