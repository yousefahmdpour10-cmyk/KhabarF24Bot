"""
Refine

اصلاح «دسته» و «رشته‌ی ورزشی» بعد از تولید متن فارسی.

چرا بعد از تولید متن: تیتر و خلاصه‌ی فارسیِ Gemini کوتاه، تمیز و به یک زبان است؛
کلیدواژه‌ها روی آن خیلی دقیق‌تر کار می‌کنند تا روی متن خام هر منبع (انگلیسی، ژاپنی ...).

چهار ایرادی که از پست‌های واقعی کانال دیده شد:
۱) خبر بازی (Warhammer، Owlcat) ← «جهان»: دسته‌ی gaming از قبل قالب دارد ولی تشخیص نداشت.
۲) خبر کره‌ی شمالی ← «ایران»: چون در خلاصه‌اش یک‌بار «ایران» آمده بود.
۳) خبر تراشه‌ی چین از Zoomit ← «سیاست».
۴) خبر پرسپولیس ← «ورزش» کلی: رشته (فوتبال) تشخیص داده نشده بود؛ دوباره روی متن فارسی
   تشخیص رشته اجرا می‌شود.
پست‌های آماده (prebuilt_text: خلاصه‌ی بازی، قیمت) دست نمی‌خورند.
"""

from typing import Iterable, List

from app.utils.logger import logger
from app.utils.text_matching import keyword_in_text

GAMING_TERMS = (
    "پلی‌استیشن", "پلی استیشن", "PlayStation", "PS5", "PS4", "ایکس‌باکس", "ایکس باکس", "Xbox",
    "نینتندو", "Nintendo", "Switch 2", "استیم", "Steam", "Epic Games", "اپیک گیمز",
    "گیمر", "گیمینگ", "گیم‌پلی", "گیمپلی", "بازی ویدیویی", "بازی‌های ویدیویی", "بازی ویدئویی",
    "بازی نقش‌آفرینی", "بازی نقش آفرینی", "بازی‌سازی", "بازی‌ساز", "بازی رایانه‌ای", "بازی کامپیوتری",
    "بازی موبایلی", "عنوان بازی", "انتشار بازی", "تاریخ انتشار", "DLC", "کنسول", "تریلر بازی",
    "Rockstar", "راکستار", "GTA", "Grand Theft Auto", "Ubisoft", "یوبیسافت", "Capcom", "Square Enix",
    "Bethesda", "Blizzard", "Valve", "Owlcat", "CD Projekt", "Sony Interactive", "Activision",
    "Warhammer", "Elden Ring", "Call of Duty", "Fortnite", "Minecraft", "Cyberpunk", "Zelda",
    "Pokémon", "Pokemon", "Resident Evil", "Final Fantasy", "Assassin's Creed", "FIFA", "EA Sports",
)

IRAN_TERMS = ("ایران", "ایرانی", "ایرانیان", "تهران", "جمهوری اسلامی", "Iran", "Tehran")

POLITICS_TERMS = (
    "رهبر", "دولت", "رئیس‌جمهور", "رئیس جمهور", "تحریم", "حمله", "نظامی", "هسته‌ای", "وزیر",
    "پارلمان", "سفیر", "جنگ", "مذاکره", "آتش‌بس", "کاخ سفید", "کنگره",
)

TECH_TERMS = (
    "تراشه", "نیمه‌رسانا", "نیمه رسانا", "پردازنده", "هوش مصنوعی", "سخت‌افزار", "نرم‌افزار",
    "اپلیکیشن", "گوشی", "استارلینک", "انویدیا", "Nvidia", "اینتل", "Intel", "AMD", "TSMC",
    "مایکروسافت", "گوگل", "اپل", "OpenAI", "سیستم‌عامل", "اندروید", "iOS", "چت‌بات", "ربات",
)

GAMING_HINTS = {"gaming", "games", "game", "videogames", "video_games"}
NON_REFINED = {"weather", "health", "sport"}


def _hits(text: str, terms: Iterable[str]) -> List[str]:
    return [t for t in terms if keyword_in_text(t, text)]


def _first_hint(news) -> str:
    hints = getattr(news, "source_category_hint", None) or []

    if isinstance(hints, str):
        hints = [hints]

    return str(hints[0]).lower() if hints else ""


def _all_hints(news) -> set:
    hints = getattr(news, "source_category_hint", None) or []

    if isinstance(hints, str):
        hints = [hints]

    return {str(h).lower() for h in hints}


async def refine_classification(news, sport_detector=None):
    """دسته و رشته را اصلاح می‌کند؛ همان news را برمی‌گرداند و هرگز خطا نمی‌دهد."""

    try:
        if getattr(news, "prebuilt_text", None):
            return news

        title = str(getattr(news, "title", "") or "")
        summary = str(getattr(news, "summary", "") or "")
        text = f"{title}\n{summary}"
        category = str(getattr(news, "category", "") or "general")
        original = category

        # ---------- ۱) بازی ----------
        if category not in NON_REFINED and not getattr(news, "sport", None):
            in_title = _hits(title, GAMING_TERMS)
            in_all = _hits(text, GAMING_TERMS)
            game_source = bool(_all_hints(news) & GAMING_HINTS)

            if (in_title and len(in_all) >= 2) or len(in_all) >= 3 or (game_source and in_all):
                category = "gaming"

        # ---------- ۲) «ایران» بی‌دلیل ----------
        if category == "iran" and not _hits(title, IRAN_TERMS) and text.count("ایران") < 2:
            category = "politics" if _hits(text, POLITICS_TERMS) else "general"

        # ---------- ۳) سایت فناوری ← فناوری ----------
        if category in ("politics", "general") and _first_hint(news) == "technology" and _hits(text, TECH_TERMS):
            category = "technology"

        if category != original:
            news.category = category
            logger.info("REFINE | category %s -> %s | %s", original, category, title[:60])

        # ---------- ۴) رشته‌ی ورزشی روی متن فارسی ----------
        if getattr(news, "category", "") == "sport" and not getattr(news, "sport", None) and sport_detector is not None:
            await sport_detector.process(news)

            if getattr(news, "sport", None):
                news.category = "sport"
                logger.info("REFINE | sport detected on the Persian text -> %s | %s", getattr(news, "sport_name", ""), title[:60])
            else:
                logger.info("REFINE | sport still unknown | %s", title[:60])

    except Exception:
        logger.exception("REFINE failed (ignored)")

    return news
