"""
Price Post

پست روزانه‌ی قیمت (متنی، نه عکس): طلا و سکه، ارز و رمزارز، گوشی، خودرو.
همه‌ی قیمت‌ها «تومان»، تاریخ شمسی، و فلش رنگی نسبت به دیروز.

قاعده‌ی دقت: عددی که معتبر نیست (صفر، یا بیش از ۲۵٪ با دیروز فرق دارد)
منتشر نمی‌شود؛ خطش حذف می‌شود، حدس زده نمی‌شود.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .amounts import fa_number
from .jalali import format_jalali, format_time, now_tehran

STATE_PATH = Path(__file__).resolve().parents[2] / "data" / "state" / "prices.json"

# تغییر روزانه‌ی بیشتر از این، مشکوک است و منتشر نمی‌شود
MAX_DAILY_CHANGE = 0.25
# تغییر کمتر از این «بدون تغییر» حساب می‌شود
FLAT_THRESHOLD = 0.0005

UP, DOWN, FLAT = "🟢🔺", "🔴🔻", "⚪"

# (کلید، عنوان، واحد) به ترتیب نمایش
SECTIONS = (
    ("🥇 طلا و سکه (تومان)", (
        ("gold18", "طلای ۱۸ عیار (هر گرم)", ""),
        ("gold24", "طلای ۲۴ عیار (هر گرم)", ""),
        ("coin_full", "سکه تمام", ""),
        ("coin_half", "نیم‌سکه", ""),
        ("coin_quarter", "ربع‌سکه", ""),
        ("ounce", "انس جهانی طلا", " دلار"),
        ("silver999", "نقره ۹۹۹ (هر گرم)", ""),
    )),
    ("💵 ارز و رمزارز (تومان)", (
        ("usd", "دلار", ""),
        ("usdt", "تتر", ""),
        ("eur", "یورو", ""),
        ("try", "لیر", ""),
        ("aed", "درهم", ""),
        ("btc", "بیت‌کوین", " دلار"),
    )),
)

# کلیدهایی که قیمتشان «دلار» است (اعشار دارند)
DECIMAL_KEYS = {"ounce": 2, "btc": 2}


def change_arrow(today: float, yesterday: Optional[float]) -> str:
    """🟢🔺 گران‌تر، 🔴🔻 ارزان‌تر، ⚪ بدون تغییر؛ بدون قیمت دیروز: هیچ."""

    if not yesterday:
        return ""

    ratio = today / yesterday - 1

    if abs(ratio) < FLAT_THRESHOLD:
        return f" {FLAT}"

    return f" {UP}" if ratio > 0 else f" {DOWN}"


def is_sane(value, previous) -> bool:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return False

    if value <= 0:
        return False

    if previous:
        return abs(value / float(previous) - 1) <= MAX_DAILY_CHANGE

    return True


def _line(label, value, unit, previous, decimals=0) -> str:
    return f"{label}: {fa_number(value, decimals)}{unit}{change_arrow(value, previous)}"


def build_price_body(
    prices: Dict,
    previous: Optional[Dict] = None,
    now=None,
) -> Tuple[str, List[str]]:
    """(متن پست بدون سرتیتر/پاورقی، فهرست خط‌های حذف‌شده با دلیل)."""

    previous = previous or {}
    now = now or now_tehran()
    omitted: List[str] = []
    blocks: List[List[str]] = [[
        "💰 قیمت‌های امروز بازار",
        f"📅 {format_jalali(now)} · ساعت {format_time(now)}",
    ]]

    def keep(key, value, label):
        if value is None:
            omitted.append(f"{label}: no value")
            return False

        if not is_sane(value, previous.get(key)):
            omitted.append(f"{label}: suspicious value {value} (yesterday {previous.get(key)})")
            return False

        return True

    for title, items in SECTIONS:
        lines = []

        for key, label, unit in items:
            value = prices.get(key)

            if keep(key, value, label):
                lines.append(_line(label, value, unit, previous.get(key), DECIMAL_KEYS.get(key, 0)))

        if lines:
            blocks.append([title] + lines)

    for key, title in (
        ("phones", "📱 گوشی (تومان)"),
        ("cars", "🚗 خودرو، بازار آزاد (تومان)"),
    ):
        group = prices.get(key) or {}
        before = previous.get(key) or {}
        lines = []

        for name, value in group.items():
            if value is None:
                omitted.append(f"{name}: no value")
            elif not is_sane(value, before.get(name)):
                omitted.append(
                    f"{name}: suspicious value {value} (yesterday {before.get(name)})"
                )
            else:
                lines.append(_line(name, value, "", before.get(name)))

        if lines:
            blocks.append([title] + lines)

    return "\n\n".join("\n".join(b) for b in blocks), omitted


def build_price_post(prices, previous=None, now=None, source_note: str = "") -> Tuple[str, List[str]]:
    """متن کامل با سرتیتر کانال، پاورقی و هشتگ‌ها."""

    body, omitted = build_price_body(prices, previous, now)

    try:
        from app.formatter.header import build_header
        from app.formatter.footer import build_footer

        header, footer = build_header("💰 اقتصاد", False), build_footer()
    except Exception:
        divider = "━━━━━━━━━━━━━━━━"
        header = f"{divider}\n🔴 KhabarF24 | 💰 اقتصاد\n{divider}"
        footer = f"{divider}\n📢 @KhabarF24"

    text = f"{header}\n{body}\n\n"

    if source_note:
        text += f"🗞️ {source_note}\n"

    text += footer + "\n#قیمت_طلا\n#قیمت_دلار\n#اقتصاد"

    return text, omitted


# ----------------------------------------------------------------------
# حافظه‌ی قیمت دیروز (در data/state، همان پوشه‌ی cache)
# ----------------------------------------------------------------------

def load_state(path: Path = STATE_PATH) -> Dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_state(state: Dict, path: Path = STATE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def previous_prices(state: Dict, today: str) -> Dict:
    """قیمت‌های «دیروز» (آخرین روزِ قبل از امروز)."""

    if state.get("date") == today:
        return state.get("previous") or {}

    return state.get("latest") or {}


def remember(state: Dict, today: str, prices: Dict) -> Dict:
    """امروز را ذخیره می‌کند؛ اگر روز عوض شده، «آخرین» می‌شود «دیروز»."""

    if state.get("date") != today:
        state = {"date": today, "previous": state.get("latest") or {}, "latest": prices}
    else:
        state = {**state, "latest": prices}

    return state
