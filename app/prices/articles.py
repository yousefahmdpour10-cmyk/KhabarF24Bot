"""
Articles

قیمت خودرو و گوشی API ندارد؛ هر روز داخل یک «خبر» با جدول می‌آید (باشگاه
خبرنگاران، اکوایران، اقتصادنیوز ...). این ماژول در فیدهای فارسی خودِ ربات
خبرِ امروز را پیدا می‌کند، جدولش را می‌خواند و فقط ردیف‌های فهرست
catalog.py را برمی‌دارد. عدد را خودِ کد از جدول می‌خواند (بدون حدس).
"""

import re
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from . import providers
from .amounts import parse_amount, to_ascii
from .catalog import CAR_RANGE, CARS, PHONE_BRANDS, PHONE_RANGE, PHONES
from . import phones as phones_mod
from . import telegram_cars

# قیمت خودرو: فقط خبرِ «امروز / بازار آزاد» قابل‌اعتماد است. صفحه‌ی ثابتی با
# عنوان کلی «قیمت خودرو» ممکن است قیمت «کارخانه» را نشان بدهد (در اجرای
# ۱۸ آذر دنا ۳۸۰ میلیون بود به‌جای ۳٫۳ میلیارد) و با بازار آزاد قاطی می‌شود.
SPECIFIC_TITLE_HINTS = {"cars": ("امروز", "بازار آزاد")}

# جدول‌های «بازار» فقط از خبرهایی خوانده می‌شود که برند را هم در عنوان داشته
# باشند («قیمت خودروهای ایران خودرو / سایپا امروز»). جدول «قیمت خودروهای داخلی
# امروز» (جهان‌نیوز، ۲۹ آذر) عددهایی داد که با بازار نمی‌خواند (کوییک ۹۹۰ میلیون
# به‌جای حدود ۲ میلیارد).
CAR_BRAND_WORDS = ("ایران خودرو", "سایپا")

_JALALI_DATE = re.compile(
    r"(\d{1,2})\s*(فروردین|اردیبهشت|خرداد|تیر|مرداد|شهریور|مهر|آبان|آذر|دی|بهمن|اسفند)"
)


def car_title_problem(title: str, now=None) -> str:
    """متن مشکل (برای لاگ) یا رشته‌ی خالی اگر عنوان قابل‌اعتماد است."""

    plain = norm_fa(title)

    if not any(norm_fa(h) in plain for h in SPECIFIC_TITLE_HINTS["cars"]):
        return "generic title (could be factory prices)"

    if not any(norm_fa(b) in plain for b in CAR_BRAND_WORDS):
        return "no brand in the title (Iran Khodro / Saipa tables are the verified ones)"

    match = _JALALI_DATE.search(plain)

    if match:
        from .jalali import MONTHS, now_tehran, to_jalali

        _, today_month, today_day = to_jalali(now or now_tehran())
        day, month = int(match.group(1)), MONTHS.index(match.group(2)) + 1

        if (day, month) != (today_day, today_month):
            return f"stale: dated {day} {match.group(2)}, not today"

    return ""

KEYWORDS = {
    "cars": ("قیمت خودرو", "قیمت ماشین", "قیمت روز خودرو", "جدول قیمت خودرو"),
    "phones": (
        "قیمت گوشی", "قیمت موبایل", "قیمت روز گوشی", "قیمت روز موبایل",
        "قیمت انواع موبایل", "قیمت انواع گوشی",
    ),
    # خلاصه‌ی بازی (برای ابزار پیدا کردن خبرهای ویدئویی)
    "highlights": ("خلاصه بازی", "خلاصه دیدار", "خلاصه مسابقه"),
}

_UNIT_RE = re.compile(r"تومان|ریال|میلیون|میلیارد")
_COMMA_NUM_RE = re.compile(r"\d{1,3}(?:,\d{3}){2,}")
_ITEM_RE = re.compile(r"<(?:item|entry)\b.*?</(?:item|entry)>", re.S | re.I)
_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
_LINK_RE = re.compile(r"<link[^>]*>(?:<!\[CDATA\[)?\s*(https?://[^<\s\]]+)|<link[^>]*href=[\"'](https?://[^\"']+)", re.S | re.I)
_ANCHOR_RE = re.compile(r"""<a\b[^>]*href=["']([^"']+)["'][^>]*>(.*?)</a>""", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")


def norm_fa(text) -> str:
    """ی/ک فارسی، نیم‌فاصله ← فاصله، رقم لاتین، حروف کوچک."""

    text = to_ascii(text).replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    text = re.sub(r"<!\[CDATA\[|\]\]>", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def is_price_cell(cell: str) -> bool:
    plain = to_ascii(cell)
    return bool(_UNIT_RE.search(plain) or _COMMA_NUM_RE.search(plain))


# ----------------------------------------------------------------------
# یافتن خبر
# ----------------------------------------------------------------------

def _scan_source(source) -> List[Tuple[str, str, str]]:
    """[(نوع، عنوان، لینک)] برای عنوان‌هایی که «قیمت خودرو/گوشی» دارند."""

    kind = str(getattr(source, "source_type", "")).lower()
    url = getattr(source, "url", "") or getattr(source, "website_url", "")
    status, text, _ = providers.http_get(url, timeout=15)

    if status != 200:
        return []

    if kind == "website":
        items = [(norm_fa(_TAG_RE.sub(" ", inner)), urljoin(url, href)) for href, inner in _ANCHOR_RE.findall(text)]
    else:
        items = []

        for block in _ITEM_RE.findall(text):
            title, link = _TITLE_RE.search(block), _LINK_RE.search(block)

            if title:
                items.append((norm_fa(title.group(1)), (link.group(1) or link.group(2)) if link else ""))

    found = []

    for title, link in items:
        if not link:
            continue

        for group, words in KEYWORDS.items():
            if any(norm_fa(w) in title for w in words):
                found.append((group, title, link))

    return found


def find_price_articles(sources) -> Dict[str, List[Tuple[str, str, str]]]:
    """{'cars': [(منبع، عنوان، لینک)...], 'phones': [...]}؛ به ترتیب خودِ فید (تازه‌ترین اول)."""

    sources = [
        s for s in sources
        if str(getattr(s, "source_type", "")).lower() in ("rss", "website")
        and getattr(s, "enabled", True)
        and str(getattr(s, "language", "")).lower() == "fa"
    ]

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(_scan_source, sources))

    out: Dict[str, List] = {group: [] for group in KEYWORDS}
    seen = set()

    for source, items in zip(sources, results):
        taken = {group: 0 for group in KEYWORDS}

        for group, title, link in items:
            # صفحه‌ی دسته‌بندی فروشگاه (technolife ...) «خبر» نیست
            if "/category/" in link or link in seen or taken[group] >= (4 if group == "highlights" else 2):
                continue

            seen.add(link)
            taken[group] += 1
            out[group].append((getattr(source, "name", "?"), title, link))

    return out


# ----------------------------------------------------------------------
# خواندن جدول
# ----------------------------------------------------------------------

def extract_rows(html: str) -> List[Tuple[str, List[int]]]:
    """[(متن نام، مبلغ‌ها)] از ردیف‌های جدول و خط‌های «نام: قیمت» داخل متن."""

    try:
        soup = BeautifulSoup(html, "lxml")
    except Exception:
        soup = BeautifulSoup(html, "html.parser")

    rows: List[Tuple[str, List[int]]] = []

    def add(name_parts, price_parts):
        amounts = [a for a in (parse_amount(p) for p in price_parts) if a]

        if amounts and name_parts:
            rows.append((norm_fa(" ".join(name_parts)), amounts))

    for table in soup.find_all("table"):
        first = table.find("tr")
        header_cells = (
            [c.get_text(" ", strip=True) for c in first.find_all(["td", "th"])]
            if first
            else []
        )
        header = to_ascii(" ".join(header_cells))
        million = bool(re.search(r"میلیون\s*تومان", header))

        # جدولی که ستون «بازار» دارد (کنار «کارخانه»): فقط همان ستون
        market_idx = next(
            (
                i
                for i, h in enumerate(header_cells)
                if "بازار" in norm_fa(h) and "کارخانه" not in norm_fa(h)
            ),
            None,
        )

        for tr in table.find_all("tr"):
            cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
            price_cells = [c for c in cells if is_price_cell(c)]

            if (
                market_idx is not None
                and market_idx < len(cells)
                and is_price_cell(cells[market_idx])
            ):
                price_cells = [cells[market_idx]]

            # جدول «قیمت (میلیون تومان)»: عدد ساده مثل 582 یا 582.5 یعنی میلیون
            if million and not price_cells:
                bare = [c for c in cells if re.fullmatch(r"\d{1,4}(?:\.\d+)?", to_ascii(c).strip())]

                if bare:
                    price_cells = [f"{bare[-1]} میلیون تومان"]
                    cells = [c for c in cells if c != bare[-1]]

            add([c for c in cells if c not in price_cells and not is_price_cell(c)], price_cells)

    for tag in soup.find_all(["li", "p"]):
        text = tag.get_text(" ", strip=True)

        if len(text) > 240 or not is_price_cell(text):
            continue

        parts = [p.strip() for p in re.split(r"\s*[:：–—]\s*|\s+-\s+", text) if p.strip()]
        add([p for p in parts if not is_price_cell(p)], [p for p in parts if is_price_cell(p)])

    return rows


def match_items(
    rows,
    patterns: Dict[str, str],
    price_range,
    prefer: str = "first",
) -> Tuple[Dict[str, int], List[str]]:
    """
    {نام: قیمت} با اولین ردیفِ مطابق و داخل بازه‌ی منطقی؛ و توضیح برای لاگ.

    prefer="max": اگر ردیف چند عدد معتبر دارد (کارخانه، بازار، تغییر) بزرگ‌ترین؛
    برای خودرو، چون قیمت بازار از کارخانه بالاتر است و ستون تغییر کوچک.
    """

    found, notes = {}, []
    low, high = price_range

    for name, pattern in patterns.items():
        regex = re.compile(pattern, re.IGNORECASE)
        candidates = []

        for row_name, amounts in rows:
            if regex.search(row_name):
                valid = [a for a in amounts if low <= a <= high]
                value = (max(valid) if prefer == "max" else valid[0]) if valid else None

                if value:
                    candidates.append((value, row_name, amounts))

        if candidates:
            found[name] = candidates[0][0]
            shown = ", ".join(f"{a:,}" for a in candidates[0][2][:4])
            notes.append(
                f"{name}: {candidates[0][0]:,} <- «{candidates[0][1][:60]}» "
                f"[row amounts: {shown}]"
                + (f" (+{len(candidates) - 1} more rows)" if len(candidates) > 1 else "")
            )
        else:
            notes.append(f"{name}: NOT FOUND")

    return found, notes


def brand_rows(rows, limit: int = 10) -> Dict[str, List[str]]:
    """برای انتخاب مدل گوشی: ردیف‌های هر برند (نام، قیمت)."""

    out: Dict[str, List[str]] = {}
    low, high = PHONE_RANGE

    for brand, pattern in PHONE_BRANDS.items():
        regex = re.compile(pattern, re.IGNORECASE)
        lines = []

        for row_name, amounts in rows:
            value = next((a for a in amounts if low <= a <= high), None)

            if value and regex.search(row_name):
                lines.append(f"{row_name[:70]} = {value:,}")

        out[brand] = lines[:limit]

    return out


def find_highlight_articles(sources):
    """[(منبع، عنوان، لینک)] خبرهای «خلاصه بازی» در فیدهای فارسی."""

    return find_price_articles(sources).get("highlights", [])


def collect_article_prices(sources) -> Tuple[Dict, Dict, List[str], Dict]:
    """(خودروها، گوشی‌ها، لاگ تشخیصی، ردیف‌های برندهای گوشی)."""

    articles = find_price_articles(sources)
    notes: List[str] = []
    cars: Dict[str, int] = {}
    phones: Dict[str, int] = {}
    brands: Dict[str, List[str]] = {}

    # ---- گوشی: فقط از «یک» جدول (بیشترین مدل)؛ هرگز قاطی‌کردن چند خبر ----
    phone_candidates = articles.get("phones", [])
    notes.append(f"phones: {len(phone_candidates)} candidate articles in your feeds")
    best = None
    fetched_phones = 0

    for source_name, title, link in phone_candidates:
        if fetched_phones >= 4:
            break

        fetched_phones += 1
        status, html, error = providers.http_get(link, timeout=20)
        notes.append(f"  [{status or 'ERR'}] {source_name}: {title[:60]} | {link[:90]}" + (f" | {error}" if error else ""))

        if status != 200:
            continue

        rows = extract_rows(html)
        models = phones_mod.models_from_rows(rows)
        notes.append(f"      rows with prices: {len(rows)} | phone models found: {len(models)}")

        if len(models) >= phones_mod.MIN_MODELS and (best is None or len(models) > len(best[1])):
            best = (rows, models, source_name, title)

    if best:
        rows, models, source_name, title = best
        problem = phones_mod.inconsistent(models)

        if problem:
            notes.append(f"      [phones omitted] inconsistent table: {problem}")
        else:
            phones.update(phones_mod.select_for_post(models))
            brands = brand_rows(rows)
            notes.append(f"      [phones] one table used: {source_name}: «{title[:50]}» -> {len(phones)} lines")
            notes += [f"        {name}: {value:,}" for name, value in list(phones.items())[:40]]
    else:
        notes.append("      [phones omitted] no single table with enough models")

    for group, patterns, price_range, bucket in (
        ("cars", CARS, CAR_RANGE, cars),
    ):
        candidates = articles.get(group, [])
        notes.append(f"{group}: {len(candidates)} candidate articles in your feeds")

        fetched = 0

        for source_name, title, link in candidates:
            if group == "cars":
                problem = car_title_problem(title)

                if problem:
                    notes.append(f"  [skipped] {source_name}: «{title[:50]}» ({problem})")
                    continue

            if fetched >= 4:
                break

            fetched += 1
            status, html, error = providers.http_get(link, timeout=20)
            notes.append(f"  [{status or 'ERR'}] {source_name}: {title[:60]} | {link[:90]}" + (f" | {error}" if error else ""))

            if status != 200:
                continue

            rows = extract_rows(html)
            notes.append(f"      table/list rows with prices: {len(rows)}")
            notes.append("      row names: " + " ; ".join(name[:34] for name, _ in rows[:30]))

            remaining = {k: v for k, v in patterns.items() if k not in bucket}
            found, detail = match_items(
                rows,
                remaining,
                price_range,
                prefer="max" if group == "cars" else "first",
            )
            bucket.update(found)
            notes += ["      " + d for d in detail]

            if len(bucket) == len(patterns):
                break

    # قیمت ساعتی از کانال تلگرام (اگر تنظیم و تازه باشد) جای قیمت روزانه‌ی خبرها را می‌گیرد
    tg_cars, tg_notes = telegram_cars.collect()
    notes += tg_notes

    for name, value in tg_cars.items():
        old = cars.get(name)

        if old and abs(value - old) / old > 0.15:
            notes.append(f"  [WARN] {name}: telegram {value:,} differs >15% from article {old:,}; telegram used")

        cars[name] = value

    cars = {name: cars[name] for name in CARS if name in cars}

    return cars, phones, notes, brands
