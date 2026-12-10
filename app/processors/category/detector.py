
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
- اشاره سیاسی در یک خبر تخصصی، لزوماً موضوع اصلی خبر را سیاسی نمی‌کند.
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

SUBJECT_CATEGORIES = {
    "politics",
    "economy",
    "technology",
    "health",
    "weather",
    "gaming",
    "sport",
}

# اشاره‌های سیاسی ضعیف؛ به‌تنهایی برای سیاسی شدن کافی نیستند.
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
    "palestine",
    "gaza",
    "hamas",
    "hezbollah",
    "ukraine",
    "russia",
    "trump",
    "netanyahu",
    "putin",
    "zelensky",
    "bds",
}

# نشانه‌های سیاسی قوی.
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

# نشانه‌های سیاسی محوری؛ وجود این موارد نشان می‌دهد
# احتمالاً خود رویداد سیاسی، موضوع اصلی خبر است.
CORE_POLITICAL_KEYWORDS = {
    "رئیس جمهور",
    "رئیس جمهوری",
    "نخست وزیر",
    "وزیر خارجه",
    "وزیر امور خارجه",
    "انتخابات",
    "انتخابات ریاست جمهوری",
    "پارلمان",
    "مجلس",
    "کابینه",
    "مذاکرات",
    "مذاکرات هسته ای",
    "دیپلماسی",
    "قطعنامه",
    "سازمان ملل",
    "شورای امنیت",
    "ناتو",
    "آتش بس",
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

# نشانه‌های مکمل صنعت بازی.
# این موارد به‌تنهایی دسته gaming ایجاد نمی‌کنند؛
# باید همراه با شواهد اصلی بازی باشند.
GAMING_CONTEXT_KEYWORDS = {
    "بازی",
    "بازی جدید",
    "بازی ویدیویی",
    "بازی ویدئویی",
    "بازی رایانه ای",
    "بازی کنسولی",
    "صنعت بازی",
    "صنعت گیم",
    "بازی سازی",
    "بازی ساز",
    "توسعه دهنده",
    "توسعه دهنده بازی",
    "ناشر",
    "ناشر بازی",
    "استودیو",
    "استودیوی بازی سازی",
    "شخصیت بازی",
    "شخصیت ها",
    "حالت بازی",
    "مراحل بازی",
    "گیم پلی",
    "گیمینگ",
    "کنسول",
    "بازی موبایلی",
    "بازی آنلاین",
    "video game",
    "video games",
    "game",
    "gaming",
    "game developer",
    "game development",
    "game studio",
    "game publisher",
    "publisher",
    "developer",
    "gaming studio",
    "character",
    "characters",
    "game mode",
    "gameplay",
    "console game",
    "game industry",
}

# نشانه‌های اختصاصی و قوی صنعت بازی.
GAMING_STRONG_KEYWORDS = {
    "بازی ویدیویی",
    "بازی ویدئویی",
    "بازی رایانه ای",
    "بازی کنسولی",
    "صنعت بازی",
    "صنعت گیم",
    "بازی سازی",
    "بازی ساز",
    "گیم پلی",
    "گیمینگ",
    "video game",
    "video games",
    "gaming",
    "game industry",
    "game developer",
    "game development",
    "game studio",
    "game publisher",
    "gameplay",
    "xbox",
    "ایکس باکس",
    "playstation",
    "پلی استیشن",
    "nintendo",
    "نینتندو",
    "steam",
    "استیم",
    "epic games",
    "اپیک گیمز",
    "rockstar games",
    "راک استار",
    "ubisoft",
    "یوبی سافت",
    "capcom",
    "کپکام",
    "ea sports",
    "electronic arts",
    "bandai namco",
    "square enix",
    "sega",
    "konami",
    "activision",
    "bethesda",
    "take two",
    "compile heart",
    "idea factory",
    "sting",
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
    """تبدیل source_category_hint به مجموعه دسته‌ها."""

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


def find_matches(keywords, text):
    """برگرداندن کلیدواژه‌های پیدا شده در متن."""

    matches = set()

    for keyword in keywords:
        normalized = normalize_text(keyword)

        if normalized and normalized_keyword_match(
            normalized,
            text,
        ):
            matches.add(normalized)

    return matches


class CategoryDetector:
    """تشخیص دسته اصلی خبر."""

    async def process(self, news: RawNews) -> RawNews:

        # ----------------------------------------------------------
        # مرحله اول: تشخیص معتبر ورزش
        # ----------------------------------------------------------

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

        # ----------------------------------------------------------
        # متن خبر
        # ----------------------------------------------------------

        title = getattr(news, "title", "") or ""
        summary = getattr(news, "summary", "") or ""
        content = getattr(news, "content", "") or ""

        primary_text = f"{title} {summary}".strip()
        full_text = f"{primary_text} {content}".strip()

        normalized_primary = normalize_text(primary_text)
        normalized_full = normalize_text(full_text)
        normalized_title = normalize_text(title)

        scores = defaultdict(int)
        matched_keywords = defaultdict(list)

        # ----------------------------------------------------------
        # امتیازدهی عادی دسته‌ها
        # عنوان و خلاصه: 2 امتیاز
        # متن کامل: 1 امتیاز
        # ----------------------------------------------------------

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

        # ----------------------------------------------------------
        # تشخیص تخصصی صنعت بازی
        # ----------------------------------------------------------

        gaming_strong_primary = find_matches(
            GAMING_STRONG_KEYWORDS,
            normalized_primary,
        )

        gaming_strong_full = find_matches(
            GAMING_STRONG_KEYWORDS,
            normalized_full,
        )

        gaming_context_primary = find_matches(
            GAMING_CONTEXT_KEYWORDS,
            normalized_primary,
        )

        gaming_context_full = find_matches(
            GAMING_CONTEXT_KEYWORDS,
            normalized_full,
        )

        # شواهد اصلی بازی در عنوان و خلاصه اهمیت بیشتری دارند.
        gaming_evidence = len(gaming_strong_primary) * 3

        # شواهد متن کامل وزن کمتری دارند.
        if not gaming_strong_primary:
            gaming_evidence += len(gaming_strong_full)

        # وجود چند نشانه مکمل، تشخیص بازی را تقویت می‌کند.
        if gaming_context_primary:
            gaming_evidence += min(
                len(gaming_context_primary),
                3,
            )

        elif gaming_context_full:
            gaming_evidence += 1

        # اگر عنوان صریحاً درباره بازی باشد و متن هم
        # نشانه‌های توسعه‌دهنده، ناشر یا شخصیت‌ها داشته باشد،
        # خبر به‌احتمال زیاد درباره صنعت بازی است.
        title_has_game = bool(
            find_matches(
                {
                    "بازی",
                    "بازی جدید",
                    "بازی ویدیویی",
                    "بازی ویدئویی",
                    "video game",
                    "video games",
                    "game",
                    "gaming",
                },
                normalized_title,
            )
        )

        has_game_industry_context = bool(
            find_matches(
                {
                    "توسعه دهنده",
                    "توسعه دهنده بازی",
                    "ناشر",
                    "ناشر بازی",
                    "استودیو",
                    "استودیوی بازی سازی",
                    "شخصیت بازی",
                    "شخصیت ها",
                    "حالت بازی",
                    "گیم پلی",
                    "game developer",
                    "game development",
                    "game studio",
                    "game publisher",
                    "character",
                    "characters",
                    "game mode",
                    "gameplay",
                },
                normalized_primary,
            )
        )

        if title_has_game and has_game_industry_context:
            gaming_evidence += 5

        # نام شرکت‌های شناخته‌شده بازی‌سازی در متن عنوان و خلاصه
        # به تشخیص خبرهای مربوط به بازی کمک می‌کند.
        if gaming_strong_primary:
            scores["gaming"] += min(
                len(gaming_strong_primary) * 2,
                8,
            )

        elif gaming_strong_full:
            scores["gaming"] += min(
                len(gaming_strong_full),
                4,
            )

        scores["gaming"] = min(
            scores["gaming"],
            MAX_CATEGORY_SCORE,
        )

        # وقتی چند نشانه مستقل بازی وجود دارد،
        # دسته gaming باید شواهد کافی برای رقابت داشته باشد.
        if gaming_evidence >= 5:
            scores["gaming"] = max(
                scores["gaming"],
                min(gaming_evidence, 12),
            )

        if gaming_strong_primary:
            matched_keywords["gaming"].extend(
                sorted(gaming_strong_primary)
            )

        if gaming_context_primary:
            matched_keywords["gaming"].extend(
                sorted(gaming_context_primary)
            )

        # ----------------------------------------------------------
        # جلوگیری از سیاسی شدن خبرهای تخصصی بازی
        # ----------------------------------------------------------

        political_matches = find_matches(
            CATEGORY_KEYWORDS.get("politics", []),
            normalized_primary,
        )

        political_matches.update(
            find_matches(
                CATEGORY_KEYWORDS.get("politics", []),
                normalized_full,
            )
        )

        weak_matches = {
            normalize_text(item)
            for item in WEAK_POLITICAL_KEYWORDS
        }

        strong_matches = {
            normalize_text(item)
            for item in STRONG_POLITICAL_KEYWORDS
        }

        core_political_matches = find_matches(
            CORE_POLITICAL_KEYWORDS,
            normalized_primary,
        )

        has_weak_political_match = bool(
            political_matches & weak_matches
        )

        has_strong_political_match = bool(
            political_matches & strong_matches
        )

        has_core_political_event = bool(
            core_political_matches
        )

        # اگر خبر شواهد قوی صنعت بازی دارد و موضوع محوری
        # آن یک رویداد سیاسی واقعی نیست، اشاره سیاسی فرعی
        # نباید دسته gaming را کنار بزند.
        is_primary_gaming_story = (
            scores["gaming"] >= 5
            and gaming_evidence >= 5
            and not has_core_political_event
        )

        if is_primary_gaming_story:
            scores["politics"] = 0

        elif (
            has_weak_political_match
            and not has_strong_political_match
        ):
            scores["politics"] = 0

        # ----------------------------------------------------------
        # source hints فقط برای حل تساوی
        # ----------------------------------------------------------

        source_hints = normalize_source_hints(
            getattr(news, "source_category_hint", None)
        )

        valid_categories = set(CATEGORY_KEYWORDS.keys())
        valid_categories.add("gaming")

        normalized_hints = {
            hint
            for hint in source_hints
            if hint in valid_categories
        }

        # ----------------------------------------------------------
        # حذف دسته‌هایی که شواهد کافی ندارند
        # ----------------------------------------------------------

        valid_scores = {
            category: score
            for category, score in scores.items()
            if score >= MIN_CATEGORY_SCORE
        }

        # ----------------------------------------------------------
        # ایران موضوع جغرافیایی است.
        # ----------------------------------------------------------

        subject_evidence = {
            category: score
            for category, score in valid_scores.items()
            if category in SUBJECT_CATEGORIES
        }

        if subject_evidence:
            valid_scores.pop("iran", None)

        # ----------------------------------------------------------
        # انتخاب دسته نهایی
        # ----------------------------------------------------------

        final_category = "general"

        if valid_scores:

            best_score = max(valid_scores.values())

            tied_categories = {
                category
                for category, score in valid_scores.items()
                if score == best_score
            }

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

        # ----------------------------------------------------------
        # ثبت نتیجه
        # ----------------------------------------------------------

        news.category = final_category

        logger.info(
            "CATEGORY | category=%s | scores=%s | "
            "gaming_evidence=%s | gaming_primary=%s | "
            "political_core=%s | source_hints=%s | matched=%s",
            final_category,
            dict(scores),
            gaming_evidence,
            is_primary_gaming_story,
            sorted(core_political_matches),
            sorted(normalized_hints),
            {
                category: words[:12]
                for category, words in matched_keywords.items()
                if words
            },
        )

        return news
