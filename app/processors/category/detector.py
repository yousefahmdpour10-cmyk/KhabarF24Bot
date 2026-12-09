
"""
Category Detector

تشخیص دسته اصلی خبرهای KhabarF24.

دسته‌ها:
politics, economy, technology, health, weather, gaming, iran, sport

اصول:
- متن خبر معیار اصلی تشخیص دسته است.
- source_category_hint به‌تنهایی دسته ایجاد نمی‌کند.
- ایران یک زمینه جغرافیایی است و نباید موضوع اصلی خبر را بپوشاند.
- تشخیص رشته ورزشی بر عهده SportDetector است.
- اخبار صنعت بازی باید از اخبار عمومی فناوری تفکیک شوند.
"""

import re
import unicodedata
from collections import defaultdict

from app.models.raw_news import RawNews
from app.processors.category.keywords import CATEGORY_KEYWORDS
from app.utils.logger import logger
from app.utils.text_matching import keyword_in_text


MIN_CATEGORY_SCORE = 2
MAX_CATEGORY_SCORE = 20

# ترتیب در تساوی امتیازها استفاده می‌شود.
# gaming قبل از technology قرار گرفته تا در خبرهای
# تخصصی صنعت بازی، دسته بازی اولویت داشته باشد.
CATEGORY_PRIORITY = (
    "politics",
    "economy",
    "health",
    "weather",
    "gaming",
    "technology",
    "sport",
    "iran",
)

# دسته‌های موضوعی که در صورت وجود شواهد معتبر،
# بر دسته جغرافیایی ایران اولویت دارند.
SUBJECT_CATEGORIES = {
    "politics",
    "economy",
    "technology",
    "health",
    "weather",
    "gaming",
    "sport",
}

# کلمات ضعیف سیاسی؛ حضور نام کشور یا سیاستمدار به‌تنهایی
# نباید هر خبری را سیاسی کند.
WEAK_POLITICAL_KEYWORDS = {
    "اسرائیل",
    "فلسطین",
    "غزه",
    "حماس",
    "حزب الله",
    "اوکراین",
    "روسیه",
    "ترامپ",
    "بایدن",
    "نتانیاهو",
    "پوتین",
    "زلنسکی",
    "عراقچی",
    "پزشکیان",
    "خامنه ای",
    "رهبر انقلاب",
    "israel",
    "gaza",
    "hamas",
    "hezbollah",
    "ukraine",
    "russia",
    "trump",
    "netanyahu",
    "putin",
    "zelensky",
}

# نشانه‌های قوی موضوع سیاسی
STRONG_POLITICAL_KEYWORDS = {
    "رئیس جمهور",
    "رئیس جمهوری",
    "نخست وزیر",
    "وزیر خارجه",
    "وزیر امور خارجه",
    "انتخابات",
    "انتخابات ریاست جمهوری",
    "پارلمان",
    "مجلس",
    "دولت",
    "کابینه",
    "مذاکرات",
    "مذاکرات هسته ای",
    "دیپلماسی",
    "تحریم",
    "تحریم ها",
    "قطعنامه",
    "سازمان ملل",
    "شورای امنیت",
    "ناتو",
    "آتش بس",
    "جنگ",
    "حمله نظامی",
    "حمله هوایی",
    "حمله موشکی",
    "حمله پهپادی",
    "درگیری نظامی",
    "درگیری مسلحانه",
    "عملیات نظامی",
    "موشک بالستیک",
    "پدافند هوایی",
    "حکومت نظامی",
    "بحران سیاسی",
    "بحران دیپلماتیک",
    "president",
    "prime minister",
    "foreign minister",
    "foreign ministry",
    "election",
    "parliament",
    "government",
    "diplomacy",
    "sanctions",
    "united nations",
    "security council",
    "ceasefire",
    "military attack",
    "airstrike",
    "missile attack",
    "armed conflict",
    "military conflict",
    "state of emergency",
}


def normalize_text(value) -> str:
    """نرمال‌سازی متن فارسی و انگلیسی."""

    if value is None:
        return ""

    text = unicodedata.normalize("NFKC", str(value))

    replacements = {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
        "ة": "ه",
        "ۀ": "ه",
        "ؤ": "و",
        "إ": "ا",
        "أ": "ا",
        "آ": "ا",
        "\u200c": " ",
        "\u200f": " ",
        "\u200e": " ",
        "\ufeff": " ",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = text.casefold()
    text = re.sub(r"[\u064b-\u065f\u0670]", "", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def normalized_keyword_match(keyword: str, text: str) -> bool:
    """تطبیق کلیدواژه پس از نرمال‌سازی."""

    normalized_keyword = normalize_text(keyword)
    normalized_text = normalize_text(text)

    if not normalized_keyword or not normalized_text:
        return False

    return keyword_in_text(normalized_keyword, normalized_text)


def normalize_source_hints(value) -> set:
    """
    تبدیل source_category_hint به مجموعه‌ای از دسته‌ها.

    ورودی می‌تواند رشته، لیست، tuple، set یا دیکشنری باشد.
    رشته به‌اشتباه به حروف جداگانه تبدیل نمی‌شود.
    """

    if not value:
        return set()

    if isinstance(value, str):
        items = [value]

    elif isinstance(value, dict):
        items = [
            key
            for key, enabled in value.items()
            if enabled
        ]

    elif isinstance(value, (list, tuple, set)):
        items = list(value)

    else:
        items = [value]

    result = set()

    for item in items:
        if not item:
            continue

        normalized = normalize_text(item)

        if normalized:
            result.add(normalized)

    return result


def unique_keywords(keywords) -> list:
    """حذف کلیدواژه‌های تکراری پس از نرمال‌سازی."""

    result = []
    seen = set()

    for keyword in keywords or []:
        normalized = normalize_text(keyword)

        if not normalized or normalized in seen:
            continue

        seen.add(normalized)
        result.append(keyword)

    return result


class CategoryDetector:
    """تشخیص دسته اصلی خبر."""

    async def process(self, news: RawNews) -> RawNews:

        # --------------------------------------------------------------
        # مرحله اول: تشخیص معتبر ورزش
        # --------------------------------------------------------------

        detected_sport = getattr(news, "sport", None)

        if (
            isinstance(detected_sport, str)
            and normalize_text(detected_sport)
            and normalize_text(detected_sport) not in {
                "sport",
                "sports",
                "unknown",
                "none",
            }
        ):
            news.category = "sport"

            logger.info(
                "Category: sport | detected_sport=%s",
                detected_sport,
            )

            return news

        # --------------------------------------------------------------
        # متن خبر
        # --------------------------------------------------------------

        title = getattr(news, "title", "") or ""
        summary = getattr(news, "summary", "") or ""
        content = getattr(news, "content", "") or ""

        primary_text = f"{title} {summary}".strip()
        full_text = f"{primary_text} {content}".strip()

        normalized_primary = normalize_text(primary_text)
        normalized_full = normalize_text(full_text)

        scores = defaultdict(int)
        matched_keywords = defaultdict(list)

        # --------------------------------------------------------------
        # امتیازدهی متن
        #
        # عنوان و خلاصه: 2 امتیاز
        # متن کامل: 1 امتیاز
        #
        # هر کلیدواژه در هر دسته فقط یک بار امتیاز می‌گیرد.
        # --------------------------------------------------------------

        for category, keywords in CATEGORY_KEYWORDS.items():

            category_seen = set()

            for keyword in unique_keywords(keywords):

                normalized_keyword = normalize_text(keyword)

                if not normalized_keyword:
                    continue

                if normalized_keyword in category_seen:
                    continue

                category_seen.add(normalized_keyword)

                if normalized_keyword_match(
                    normalized_keyword,
                    normalized_primary,
                ):
                    scores[category] += 2
                    matched_keywords[category].append(keyword)

                elif normalized_keyword_match(
                    normalized_keyword,
                    normalized_full,
                ):
                    scores[category] += 1
                    matched_keywords[category].append(keyword)

            scores[category] = min(
                scores[category],
                MAX_CATEGORY_SCORE,
            )

        # --------------------------------------------------------------
        # جلوگیری از سیاسی شدن خبر صرفاً با نام کشور یا سیاستمدار
        # --------------------------------------------------------------

        political_matches = {
            normalize_text(item)
            for item in matched_keywords.get("politics", [])
        }

        weak_matches = {
            normalize_text(item)
            for item in WEAK_POLITICAL_KEYWORDS
        }

        strong_matches = {
            normalize_text(item)
            for item in STRONG_POLITICAL_KEYWORDS
        }

        has_weak_political_match = bool(
            political_matches & weak_matches
        )

        has_strong_political_match = bool(
            political_matches & strong_matches
        )

        if (
            has_weak_political_match
            and not has_strong_political_match
        ):
            scores["politics"] = 0

        # --------------------------------------------------------------
        # source hints فقط برای حل تساوی استفاده می‌شوند.
        # هیچ امتیاز مستقلی به دسته اضافه نمی‌کنند.
        # --------------------------------------------------------------

        source_hints = normalize_source_hints(
            getattr(news, "source_category_hint", None)
        )

        valid_categories = set(CATEGORY_KEYWORDS.keys())

        normalized_hints = {
            hint
            for hint in source_hints
            if hint in valid_categories
        }

        # --------------------------------------------------------------
        # حذف دسته‌هایی که شواهد کافی ندارند
        # --------------------------------------------------------------

        valid_scores = {
            category: score
            for category, score in scores.items()
            if score >= MIN_CATEGORY_SCORE
        }

        # --------------------------------------------------------------
        # ایران موضوع جغرافیایی است.
        #
        # اگر یک دسته موضوعی معتبر وجود داشته باشد،
        # ایران نباید صرفاً به دلیل نام کشور یا شهر برنده شود.
        # --------------------------------------------------------------

        subject_evidence = {
            category: score
            for category, score in valid_scores.items()
            if category in SUBJECT_CATEGORIES
        }

        if subject_evidence:
            valid_scores.pop("iran", None)

        # --------------------------------------------------------------
        # انتخاب دسته با امتیاز بیشتر
        # --------------------------------------------------------------

        final_category = "general"

        if valid_scores:

            best_score = max(valid_scores.values())

            tied_categories = {
                category
                for category, score in valid_scores.items()
                if score == best_score
            }

            # اگر چند دسته امتیاز برابر داشته باشند،
            # hint فقط بین همان دسته‌های دارای شواهد انتخاب می‌کند.
            hinted_ties = tied_categories & normalized_hints

            if len(hinted_ties) == 1:
                final_category = next(iter(hinted_ties))

            else:
                final_category = next(
                    (
                        category
                        for category in CATEGORY_PRIORITY
                        if category in tied_categories
                    ),
                    sorted(tied_categories)[0],
                )

        # --------------------------------------------------------------
        # fallback
        #
        # source hint به‌تنهایی هرگز دسته ایجاد نمی‌کند.
        # --------------------------------------------------------------

        if final_category == "general":
            final_category = "general"

        # --------------------------------------------------------------
        # ثبت نتیجه
        # --------------------------------------------------------------

        news.category = final_category

        logger.info(
            "CATEGORY | category=%s | scores=%s | "
            "source_hints=%s | matched=%s",
            final_category,
            dict(scores),
            sorted(normalized_hints),
            {
                category: words[:8]
                for category, words in matched_keywords.items()
                if words
            },
        )

        return news
