"""
Phones

گوشی‌ها فقط از «یک» جدول خوانده می‌شوند (همان که بیشترین مدل را دارد).
خواندن هر مدل از یک خبر دیگر (فرارو، تجارت‌نیوز ...) باعث می‌شد قیمت‌ها قاطی شوند:
۷ دی آیفون ۱۷ پرو مکس ۳۴۹ میلیون درآمد، ارزان‌تر از ۱۷ پرو (۵۹۰ میلیون).

برندها: آیفون، سامسونگ، شیائومی (ردمی)، پوکو. از هر برند گران‌ترین مدل‌ها تا سقف
BRAND_LIMITS. نام نمایشی کلید حافظه‌ی «قیمت قبلی» هم هست.
"""

import re
from typing import Dict, List, Optional, Tuple

from .catalog import PHONE_RANGE

# برند ← (الگوی ابتدای نام ردیف، سقف تعداد در پست)
BRANDS: List[Tuple[str, str, int]] = [
    ("آیفون", r"^(?:iphone|آیفون)\s*", 8),
    ("سامسونگ", r"^(?:گلکسی|galaxy|سامسونگ)\s*", 10),
    ("شیائومی", r"^(?:ردمی|redmi|شیائومی|xiaomi)\s*", 8),
    ("پوکو", r"^(?:پوکو|poco)\s*", 4),
]

MIN_MODELS = 6

_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_STORAGE = re.compile(r"\(\s*(\d{2,4})\s*(?:گیگابایت|گیگ|gb)", re.I)


def _token(token: str) -> str:
    if token.isdigit():
        return token.translate(_FA)

    if re.search(r"[a-z]", token):
        return token.upper()

    return token


def _model_text(model: str) -> str:
    model = re.sub(r"پرو\s*مکس", "پرو مکس", model)
    model = re.sub(r"\bpro\s*max\b", "پرو مکس", model)
    return " ".join(_token(t) for t in model.split())


def parse_row(name: str) -> Optional[Dict]:
    """{brand, key، display، storage} یا None اگر برند موردنظر نیست."""

    storage = _STORAGE.search(name)
    core = name[: storage.start()] if storage else name
    core = re.sub(r"\s+", " ", core).strip()

    for brand, regex, _ in BRANDS:
        match = re.match(regex, core, re.I)

        if not match:
            continue

        model = core[match.end():].strip()

        if not model:
            return None

        text = _model_text(model)

        if brand == "آیفون":
            display = f"آیفون {text}"
        elif brand == "سامسونگ":
            display = f"سامسونگ {text}"
        elif brand == "پوکو":
            display = f"پوکو {text}"
        else:
            display = f"شیائومی ردمی {text}" if not model.startswith(("ردمی", "redmi")) else f"شیائومی {text}"
            display = re.sub(r"^شیائومی ردمی ردمی", "شیائومی ردمی", display)

        gb = storage.group(1) if storage else ""
        return {"brand": brand, "key": core, "display": display, "storage": gb}

    return None


def models_from_rows(rows) -> List[Dict]:
    """همه‌ی مدل‌های برندهای موردنظر، هر مدل یک‌بار (اولین ردیف)."""

    low, high = PHONE_RANGE
    seen, found = set(), []

    for name, amounts in rows:
        info = parse_row(name)

        if not info or info["key"] in seen:
            continue

        value = next((a for a in amounts if low <= a <= high), None)

        if not value:
            continue

        seen.add(info["key"])
        info["price"] = value
        found.append(info)

    return found


def select_for_post(models: List[Dict]) -> Dict[str, int]:
    """{نام نمایشی: قیمت}؛ برندها به ترتیب، در هر برند گران‌ترین‌ها اول."""

    out: Dict[str, int] = {}

    for brand, _, limit in BRANDS:
        group = sorted((m for m in models if m["brand"] == brand), key=lambda m: -m["price"])[:limit]

        for m in group:
            label = m["display"] + (f" ({m['storage'].translate(_FA)} گیگ)" if m["storage"] else "")
            out[label] = m["price"]

    return out


def inconsistent(models: List[Dict]) -> str:
    """توضیح ناهماهنگی (مثلاً پرو مکس ارزان‌تر از پرو) یا رشته‌ی خالی."""

    iphones: Dict[str, Dict[str, int]] = {}

    for m in models:
        if m["brand"] != "آیفون":
            continue

        match = re.match(r"^(?:iphone|آیفون)\s*(\d{2})\s*(.*)$", m["key"], re.I)

        if not match:
            continue

        rest = match.group(2).strip()

        if re.search(r"مکس|max", rest, re.I):
            tier = "max"
        elif re.search(r"پرو|pro", rest, re.I):
            tier = "pro"
        elif not rest:
            tier = "base"
        else:
            continue  # ایر، پلاس، e ...

        iphones.setdefault(match.group(1), {})[tier] = m["price"]

    for gen, tiers in iphones.items():
        for high, low in (("max", "pro"), ("pro", "base"), ("max", "base")):
            if high in tiers and low in tiers and tiers[high] < tiers[low]:
                return f"iPhone {gen}: {high} ({tiers[high]:,}) is cheaper than {low} ({tiers[low]:,})"

    return ""
