"""
Providers

گرفتن قیمت‌ها از منبع‌های عددی (API). هر تابع (مقدارها، یادداشت‌ها) برمی‌گرداند
و هرگز خطا پرتاب نمی‌کند؛ منبعِ خراب یعنی «آن مقدار نیست»، نه «پست نیست».

قاعده‌ی واحد: tgju ریال می‌دهد و نوبیتکس ریال؛ اما مطمئن نیستم. پس واحد
(ریال یا تومان) را با «مقایسه با تتر» یا دیروز یا بازه‌ی منطقی می‌سنجیم
و فقط اگر جور بود می‌پذیریم.
"""

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, List, Optional, Tuple

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

# tgju: کلید در ajax.json ← کلید پست
TGJU_RIAL = {
    "price_dollar_rl": "usd",
    "price_eur": "eur",
    "price_try": "try",
    "price_aed": "aed",
    "geram18": "gold18",
    "geram24": "gold24",
    "sekee": "coin_full",
    "nim": "coin_half",
    "rob": "coin_quarter",
}
TGJU_SILVER_KEYS = ("silver_999", "silver", "gram_silver", "silver_gram")
TGJU_OUNCE_KEYS = ("ons", "ounce", "gold_ons")

# بازه‌ی منطقی دلار (تومان) وقتی نه تتر هست نه قیمت دیروز
DOLLAR_RANGE = (50_000, 3_000_000)


def safe_url(url: str) -> str:
    """آدرس با حروف فارسی را ASCII می‌کند (percent-encode)؛ آدرسِ از قبل کدشده را دست نمی‌زند."""

    return urllib.parse.quote(str(url), safe=":/?&=%#@+,;~!*'()[]$")


def http_get(url, method="GET", body=None, timeout=20) -> Tuple[int, str, str]:
    """(کد HTTP، متن، خطا)."""

    url = safe_url(url)
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json,text/html;q=0.8,*/*;q=0.5", "Accept-Language": "fa-IR,fa;q=0.9,en;q=0.8"}

    if data is not None:
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(url, data=data, method=method, headers=headers)

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read(3_000_000).decode("utf-8", "ignore"), ""
    except urllib.error.HTTPError as exc:
        return exc.code, "", f"HTTP {exc.code}"
    except Exception as exc:
        return 0, "", f"{type(exc).__name__}: {exc}"


def _json(url, **kw):
    status, text, error = http_get(url, **kw)

    if status != 200:
        return None, error or f"HTTP {status}"

    try:
        return json.loads(text), ""
    except ValueError:
        return None, "not JSON"


def to_number(value) -> Optional[float]:
    """«1,234,500» ← 1234500.0؛ نامعتبر ← None."""

    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


# ----------------------------------------------------------------------
# منبع‌ها
# ----------------------------------------------------------------------

def fetch_nobitex() -> Tuple[Dict, List[str]]:
    """تتر (تومان) و بیت‌کوین (دلار) از نوبیتکس."""

    data, error = _json("https://api.nobitex.ir/market/stats?srcCurrency=btc,usdt&dstCurrency=rls,usdt")

    if not isinstance(data, dict) or not isinstance(data.get("stats"), dict):
        return {}, [f"nobitex: unavailable ({error or 'unexpected shape'})"]

    stats, out, notes = data["stats"], {}, []
    usdt = to_number((stats.get("usdt-rls") or {}).get("latest"))
    btc = to_number((stats.get("btc-usdt") or {}).get("latest"))

    if usdt:
        out["usdt_rial"] = usdt
        notes.append(f"nobitex: usdt-rls latest={usdt:,.0f} (rial)")

    if btc:
        out["btc"] = btc
        notes.append(f"nobitex: btc-usdt latest={btc:,.2f}")

    return out, notes or [f"nobitex: no usable keys, got {list(stats)[:6]}"]


def fetch_wallex() -> Tuple[Dict, List[str]]:
    """تتر (تومان، مستقیم) از والکس؛ جایگزین نوبیتکس وقتی آن از GitHub جواب نمی‌دهد."""

    data, error = _json("https://api.wallex.ir/v1/markets")
    symbols = (((data or {}).get("result") or {}).get("symbols")) if isinstance(data, dict) else None

    if not isinstance(symbols, dict):
        return {}, [f"wallex: unavailable ({error or 'unexpected shape'})"]

    value = to_number(((symbols.get("USDTTMN") or {}).get("stats") or {}).get("lastPrice"))

    if value:
        return {"usdt_toman": value}, [f"wallex: USDTTMN lastPrice={value:,.0f} (toman)"]

    return {}, [f"wallex: no USDTTMN price, symbols seen: {list(symbols)[:6]}"]


def fetch_coingecko_btc() -> Tuple[Dict, List[str]]:
    data, error = _json("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd")
    value = to_number(((data or {}).get("bitcoin") or {}).get("usd")) if isinstance(data, dict) else None
    return ({"btc": value}, [f"coingecko: btc={value}"]) if value else ({}, [f"coingecko: unavailable ({error or 'unexpected shape'})"])


def fetch_tgju() -> Tuple[Dict, List[str]]:
    """مقدارهای خام tgju (ریال برای دلار و طلا؛ دلار برای انس)."""

    data, error = _json("https://call1.tgju.org/ajax.json")

    if not isinstance(data, dict) or not isinstance(data.get("current"), dict):
        return {}, [f"tgju: unavailable ({error or 'no \"current\" section; keys=' + str(list(data)[:8] if isinstance(data, dict) else '-')})"]

    current, raw, notes = data["current"], {}, []

    def price(key):
        item = current.get(key)
        return to_number(item.get("p")) if isinstance(item, dict) else None

    for source_key, post_key in TGJU_RIAL.items():
        value = price(source_key)

        if value:
            raw[post_key] = value

    for key in TGJU_OUNCE_KEYS:
        if price(key):
            raw["ounce"] = price(key)
            break

    for key in TGJU_SILVER_KEYS:
        if price(key):
            raw["silver999"] = price(key)
            break

    missing = [k for k in TGJU_RIAL if k not in {kk for kk, vv in TGJU_RIAL.items() if vv in raw}]
    notes.append(f"tgju: {len(raw)} values; missing keys: {missing}")
    notes.append("tgju: sample of its keys: " + ", ".join(list(current)[:30]))

    return raw, notes


# ----------------------------------------------------------------------
# ترکیب و کنترل واحد
# ----------------------------------------------------------------------

def choose_scale(raw_usd, reference=None) -> Tuple[Optional[float], str]:
    """
    ریال را به تومان تبدیل می‌کنیم (۰٫۱) یا نه (۱)؟ گزینه‌ای که به مرجع
    (تتر، یا دلارِ دیروز) نزدیک‌تر و حداکثر ۲۵٪ فاصله دارد.
    """

    if not raw_usd:
        return None, "no dollar value"

    if reference:
        best = min((0.1, 1.0), key=lambda s: abs(raw_usd * s / reference - 1))

        if abs(raw_usd * best / reference - 1) <= 0.25:
            return best, f"unit checked against reference {reference:,.0f}: scale={best}"

        return None, f"dollar {raw_usd:,.0f} does not match the reference {reference:,.0f} in either unit"

    fits = [s for s in (0.1, 1.0) if DOLLAR_RANGE[0] <= raw_usd * s <= DOLLAR_RANGE[1]]

    if len(fits) == 1:
        return fits[0], f"unit chosen by plausible range: scale={fits[0]}"

    if len(fits) == 2:
        return 0.1, "unit ambiguous, assuming rial (scale=0.1)"

    return None, f"dollar {raw_usd:,.0f} is outside the plausible range in both units"


def collect_api_prices(previous: Optional[Dict] = None) -> Tuple[Dict, List[str]]:
    """(قیمت‌ها به تومان/دلار، یادداشت‌های تشخیصی)."""

    previous = previous or {}
    prices: Dict = {}
    notes: List[str] = []

    nobitex, n = fetch_nobitex()
    notes += n
    tgju, n = fetch_tgju()
    notes += n

    usdt_toman = nobitex["usdt_rial"] / 10 if nobitex.get("usdt_rial") else None

    if not usdt_toman:
        wallex, n = fetch_wallex()
        notes += n
        usdt_toman = wallex.get("usdt_toman")

    if usdt_toman:
        prices["usdt"] = int(round(usdt_toman))

    if nobitex.get("btc"):
        prices["btc"] = nobitex["btc"]
    else:
        btc, n = fetch_coingecko_btc()
        notes += n
        prices.update(btc)

    if tgju:
        scale, why = choose_scale(tgju.get("usd"), usdt_toman or previous.get("usd"))
        notes.append("tgju unit: " + why)

        if scale:
            for key, value in tgju.items():
                if key == "ounce":
                    prices["ounce"] = value
                elif key == "silver999":
                    prices["silver999"] = int(round(value * scale))
                else:
                    prices[key] = int(round(value * scale))

    return prices, notes
