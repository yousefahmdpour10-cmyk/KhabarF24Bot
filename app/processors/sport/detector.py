
"""
Sport Detector

تشخیص رشته ورزشی و مسابقه مرتبط با آن برای KhabarF24.

ویژگی‌ها:
- پشتیبانی از تمام رشته‌های تعریف‌شده در keywords.py
- پشتیبانی از SPORT_ALIASES
- تشخیص نام رشته از عنوان و خلاصه خبر
- استفاده کنترل‌شده از source_category_hint
- اولویت رشته تخصصی نسبت به رشته مادر
- جلوگیری از انتخاب تصادفی در تشخیص‌های مبهم
- حفظ رشته معتبر قبلی، مگر آنکه متن رشته تخصصی‌تری را ثابت کند
- تکمیل خودکار اطلاعات رشته و لیگ
- سازگار با ساختار فعلی RawNews و LeagueDetector
- سازگار با قرارداد process در Pipeline

این فایل منطق مسابقات زنده و ESPN را تغییر نمی‌دهد.
"""

import re
from collections import defaultdict
from typing import Any, Optional

from app.models.raw_news import RawNews
from app.processors.sport.keywords import SPORTS, SPORT_ALIASES
from app.processors.sport.league_detector import detect_league
from app.utils.logger import logger
from app.utils.text_matching import keyword_in_text


# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------

MIN_SPORT_SCORE = 2

MAX_NORMAL_KEYWORD_BONUS = 2
MAX_EXTRA_STRONG_BONUS = 2

GENERIC_SPORT_HINTS = {
    "sport",
    "sports",
    "ورزش",
    "ورزشی",
}

FOOTBALL_TRANSFER_HINTS = {
    "transfer",
    "transfers",
    "transfer news",
    "football transfer",
    "soccer transfer",
    "نقل و انتقالات",
    "نقل وانتقالات",
    "بازار نقل و انتقالات",
}

PERSIAN_LANGUAGES = {
    "fa",
    "fas",
    "per",
}


# ----------------------------------------------------------------------
# Sport specialization hierarchy
# ----------------------------------------------------------------------
#
# اگر رشته تخصصی با کلیدواژه قوی شناسایی شود،
# رشته مادر از رقابت حذف می‌شود.
#
# مثال:
# beach_volleyball -> volleyball
# ice_hockey      -> hockey
# beach_soccer    -> football
#
# این کار مانع از آن می‌شود که یک خبر تخصصی
# با نام رشته عمومی منتشر شود.
# ----------------------------------------------------------------------

SPECIALIZATION_PARENTS = {
    "beach_volleyball": "volleyball",
    "sitting_volleyball": "volleyball",

    "ice_hockey": "hockey",
    "roller_hockey": "hockey",

    "mountain_biking": "cycling",
    "bmx": "cycling",
    "para_cycling": "cycling",

    "ski_mountaineering": "skiing",

    "beach_soccer": "football",
    "blind_football": "football",

    "para_athletics": "athletics",
    "para_swimming": "swimming",
    "para_canoe": "canoeing",
    "para_taekwondo": "taekwondo",
    "para_powerlifting": "powerlifting",

    "wheelchair_basketball": "basketball",
    "wheelchair_rugby": "rugby",
    "wheelchair_tennis": "tennis",

    "trampoline": "gymnastics",

    "tug_of_war_indoor": "tug_of_war",
}


# ----------------------------------------------------------------------
# Text normalization
# ----------------------------------------------------------------------

def _normalize(value: Any) -> str:
    """یکسان‌سازی متن فارسی و انگلیسی."""

    if value is None:
        return ""

    text = str(value).strip().lower()

    text = text.replace("ي", "ی")
    text = text.replace("ك", "ک")
    text = text.replace("\u200c", " ")
    text = text.replace("\u200f", "")
    text = text.replace("\u200e", "")

    text = re.sub(r"[_\-–—]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def _as_list(value: Any) -> list:
    """تبدیل مقادیر مختلف به لیست."""

    if value is None:
        return []

    if isinstance(value, str):
        return [value]

    if isinstance(value, (list, tuple, set)):
        return list(value)

    return []


def _language_code(value: Any) -> str:
    """استخراج کد اصلی زبان."""

    normalized = _normalize(value)

    if not normalized:
        return ""

    return normalized.split("-")[0].split("_")[0]


# ----------------------------------------------------------------------
# Sport alias mapping
# ----------------------------------------------------------------------

def _build_alias_map() -> dict:
    """ساخت نقشه alias به شناسه استاندارد رشته."""

    candidates = defaultdict(set)

    for sport_id, sport_data in SPORTS.items():

        candidates[_normalize(sport_id)].add(sport_id)

        if not isinstance(sport_data, dict):
            continue

        sport_name = sport_data.get("name")

        if sport_name:
            candidates[_normalize(sport_name)].add(sport_id)

    for sport_id, aliases in SPORT_ALIASES.items():

        if sport_id not in SPORTS:
            continue

        for alias in _as_list(aliases):

            normalized_alias = _normalize(alias)

            if normalized_alias:
                candidates[normalized_alias].add(sport_id)

    # aliasهای مشترک و مبهم عمداً وارد نقشه نمی‌شوند.
    return {
        alias: next(iter(sport_ids))
        for alias, sport_ids in candidates.items()
        if alias and len(sport_ids) == 1
    }


_ALIAS_TO_SPORT = _build_alias_map()


def _resolve_sport(value: Any) -> Optional[str]:
    """تبدیل شناسه، نام یا alias به شناسه استاندارد."""

    normalized = _normalize(value)

    if not normalized or normalized in GENERIC_SPORT_HINTS:
        return None

    return _ALIAS_TO_SPORT.get(normalized)


# ----------------------------------------------------------------------
# News text
# ----------------------------------------------------------------------

def _get_news_text(news: RawNews) -> str:
    """متن عنوان و خلاصه خبر."""

    title = getattr(news, "title", "") or ""
    summary = getattr(news, "summary", "") or ""

    return f"{title} {summary}".strip()


# ----------------------------------------------------------------------
# Source hints
# ----------------------------------------------------------------------

def _get_source_hints(news: RawNews) -> list:
    """دریافت source_category_hint با پشتیبانی از string و list."""

    hints = getattr(news, "source_category_hint", None)

    return [
        _normalize(item)
        for item in _as_list(hints)
        if _normalize(item)
    ]


def _hint_sport(news: RawNews) -> Optional[str]:
    """تشخیص رشته از راهنمای دسته‌بندی منبع."""

    resolved_sports = set()

    for hint in _get_source_hints(news):

        if hint in GENERIC_SPORT_HINTS:
            continue

        if hint in FOOTBALL_TRANSFER_HINTS:
            resolved_sports.add("football")
            continue

        sport_id = _resolve_sport(hint)

        if sport_id:
            resolved_sports.add(sport_id)

    if len(resolved_sports) == 1:
        return next(iter(resolved_sports))

    return None


def _has_football_specific_hint(news: RawNews) -> bool:
    """بررسی اینکه منبع به‌طور مشخص فوتبالی است یا نه."""

    for hint in _get_source_hints(news):

        if hint in FOOTBALL_TRANSFER_HINTS:
            return True

        if _resolve_sport(hint) == "football":
            return True

    return False


# ----------------------------------------------------------------------
# Keyword matching
# ----------------------------------------------------------------------

def _unique_keywords(values: Any) -> list:
    """حذف کلیدواژه‌های تکراری پس از نرمال‌سازی."""

    result = []
    seen = set()

    for value in _as_list(values):

        normalized = _normalize(value)

        if not normalized or normalized in seen:
            continue

        seen.add(normalized)
        result.append(str(value))

    return result


def _find_matches(text: str, keywords: Any) -> list:
    """پیدا کردن کلیدواژه‌های منطبق با متن."""

    matches = []

    for keyword in _unique_keywords(keywords):

        try:
            if keyword_in_text(text, keyword):
                matches.append(keyword)

        except Exception as exc:
            logger.warning(
                "SPORT_KEYWORD_MATCH_ERROR | "
                f"keyword={keyword!r} | error={exc}"
            )

    return matches


def _get_sport_keywords(sport_data: dict) -> tuple:
    """استخراج کلیدواژه‌های قوی و عادی."""

    strong = _unique_keywords(
        sport_data.get("strong_keywords", [])
    )

    normal = _unique_keywords(
        sport_data.get("keywords", [])
    )

    strong_normalized = {
        _normalize(keyword)
        for keyword in strong
    }

    normal = [
        keyword
        for keyword in normal
        if _normalize(keyword) not in strong_normalized
    ]

    return strong, normal


# ----------------------------------------------------------------------
# Sport scoring
# ----------------------------------------------------------------------

def _specificity_score(
    text: str,
    sport_data: dict,
) -> tuple:
    """محاسبه امتیاز تشخیص رشته."""

    strong_keywords, normal_keywords = _get_sport_keywords(
        sport_data
    )

    strong_hits = _find_matches(text, strong_keywords)
    normal_hits = _find_matches(text, normal_keywords)

    strong_count = len(strong_hits)
    normal_count = len(normal_hits)

    score = 0

    if strong_count:
        score += 3
        score += min(
            strong_count - 1,
            MAX_EXTRA_STRONG_BONUS,
        )

    score += min(
        normal_count,
        MAX_NORMAL_KEYWORD_BONUS,
    )

    return score, strong_hits, normal_hits


def _calculate_scores(text: str) -> dict:
    """محاسبه امتیاز تمام رشته‌های ورزشی."""

    scores = {}

    for sport_id, sport_data in SPORTS.items():

        if not isinstance(sport_data, dict):
            continue

        score, strong_hits, normal_hits = _specificity_score(
            text,
            sport_data,
        )

        if score < MIN_SPORT_SCORE:
            continue

        scores[sport_id] = {
            "score": score,
            "strong_hits": strong_hits,
            "normal_hits": normal_hits,
            "specificity": len(strong_hits),
        }

    return scores


def _apply_specialization_priority(scores: dict) -> dict:
    """
    حذف رشته مادر در صورت تشخیص قطعی رشته تخصصی.

    فقط strong_hits باعث حذف رشته مادر می‌شود؛
    تطبیق یک کلیدواژه عادی برای این کار کافی نیست.
    """

    suppressed_parents = set()

    for child_sport, parent_sport in SPECIALIZATION_PARENTS.items():

        child_data = scores.get(child_sport)

        if not child_data:
            continue

        if child_data.get("strong_hits"):
            suppressed_parents.add(parent_sport)

    for parent_sport in suppressed_parents:

        if parent_sport in scores:
            logger.debug(
                "SPORT_PARENT_SUPPRESSED | "
                f"parent={parent_sport}"
            )

            scores.pop(parent_sport, None)

    return scores


def _select_best_sport(scores: dict) -> Optional[str]:
    """
    انتخاب بهترین رشته.

    اگر دو رشته امتیاز و اختصاصی‌بودن یکسان داشته باشند،
    بدون راهنمای معتبر منبع، انتخاب انجام نمی‌شود.
    """

    if not scores:
        return None

    ranked = sorted(
        scores.items(),
        key=lambda item: (
            item[1]["score"],
            item[1]["specificity"],
        ),
        reverse=True,
    )

    best_sport, best_data = ranked[0]

    if len(ranked) > 1:

        second_sport, second_data = ranked[1]

        if (
            best_data["score"] == second_data["score"]
            and best_data["specificity"]
            == second_data["specificity"]
        ):
            logger.info(
                "SPORT_DETECTION_AMBIGUOUS | "
                f"first={best_sport} | "
                f"second={second_sport} | "
                f"score={best_data['score']}"
            )

            return None

    return best_sport


# ----------------------------------------------------------------------
# Existing sport handling
# ----------------------------------------------------------------------

def _clear_sport(news: RawNews) -> None:
    """پاک کردن اطلاعات رشته نامعتبر."""

    news.sport = None
    news.sport_name = None
    news.sport_emoji = None
    news.sport_hashtag = None


def _fill_sport_metadata(news: RawNews, sport_id: str) -> None:
    """تکمیل اطلاعات رشته در RawNews."""

    sport_data = SPORTS.get(sport_id)

    if not isinstance(sport_data, dict):
        _clear_sport(news)
        return

    news.sport = sport_id
    news.sport_name = sport_data.get("name")
    news.sport_emoji = sport_data.get("emoji")
    news.sport_hashtag = sport_data.get("hashtag")


def _fill_league_if_missing(news: RawNews, text: str) -> None:
    """تشخیص لیگ در صورت نبود مقدار قبلی."""

    if getattr(news, "league", None) or not text:
        return

    try:
        league = detect_league(text)

        if league:
            news.league = league

    except Exception as exc:
        logger.warning(
            "SPORT_LEAGUE_DETECTION_ERROR | error=%s",
            exc,
        )


# ----------------------------------------------------------------------
# Main detector
# ----------------------------------------------------------------------

class SportDetector:
    """تشخیص رشته ورزشی خبر."""

    async def detect(self, news: RawNews) -> RawNews:
        """تشخیص رشته و تکمیل اطلاعات آن."""

        if news is None:
            return news

        # --------------------------------------------------------------
        # 1. آماده‌سازی متن و امتیازها
        # --------------------------------------------------------------

        text = _get_news_text(news)

        if not text:
            existing_sport = _resolve_sport(
                getattr(news, "sport", None)
            )

            if existing_sport:
                _fill_sport_metadata(news, existing_sport)

            return news

        scores = _calculate_scores(text)
        scores = _apply_specialization_priority(scores)

        # --------------------------------------------------------------
        # 2. بررسی رشته قبلی
        # --------------------------------------------------------------

        existing_value = getattr(news, "sport", None)
        existing_sport = _resolve_sport(existing_value)

        if existing_sport:

            # اگر رشته قبلی، رشته مادر باشد و متن خبر
            # رشته تخصصی آن را با کلیدواژه قوی ثابت کند،
            # اجازه می‌دهیم تشخیص جدید جایگزین شود.
            has_specialized_child = any(
                parent == existing_sport
                and child in scores
                and bool(scores[child].get("strong_hits"))
                for child, parent in SPECIALIZATION_PARENTS.items()
            )

            if not has_specialized_child:

                _fill_sport_metadata(news, existing_sport)

                _fill_league_if_missing(news, text)

                return news

        elif existing_value:

            logger.warning(
                "SPORT_INVALID_EXISTING_VALUE | "
                f"value={existing_value!r}"
            )

            _clear_sport(news)

        # --------------------------------------------------------------
        # 3. بررسی source hint
        # --------------------------------------------------------------

        hint_sport = _hint_sport(news)

        # --------------------------------------------------------------
        # 4. انتخاب بهترین رشته از متن
        # --------------------------------------------------------------

        detected_sport = _select_best_sport(scores)

        # --------------------------------------------------------------
        # 5. تقویت محدود تشخیص فوتبال از منابع فوتبالی
        # --------------------------------------------------------------

        language = _language_code(
            getattr(news, "language", None)
        )

        is_foreign_language = (
            bool(language)
            and language not in PERSIAN_LANGUAGES
        )

        football_source = _has_football_specific_hint(news)

        if (
            football_source
            and is_foreign_language
            and hint_sport == "football"
            and "football" not in scores
        ):
            scores["football"] = {
                "score": MIN_SPORT_SCORE,
                "strong_hits": [],
                "normal_hits": [],
                "specificity": 0,
            }

        # --------------------------------------------------------------
        # 6. استفاده محتاطانه از hint
        # --------------------------------------------------------------

        if hint_sport:

            hint_score = scores.get(
                hint_sport,
                {},
            ).get("score", 0)

            top_score = max(
                (
                    data["score"]
                    for data in scores.values()
                ),
                default=0,
            )

            # hint فقط زمانی حق انتخاب دارد که شواهد متنی
            # کافی داشته باشد و بیش از یک امتیاز عقب نباشد.
            if (
                hint_score >= MIN_SPORT_SCORE
                and hint_score >= top_score - 1
            ):
                detected_sport = hint_sport

        # --------------------------------------------------------------
        # 7. عدم تشخیص
        # --------------------------------------------------------------

        if not detected_sport:

            _clear_sport(news)

            logger.debug(
                "SPORT_NOT_DETECTED | "
                f"title={(getattr(news, 'title', '') or '')[:100]}"
            )

            return news

        # --------------------------------------------------------------
        # 8. ثبت رشته
        # --------------------------------------------------------------

        _fill_sport_metadata(
            news,
            detected_sport,
        )

        # --------------------------------------------------------------
        # 9. تشخیص لیگ / رقابت
        # --------------------------------------------------------------

        _fill_league_if_missing(news, text)

        # --------------------------------------------------------------
        # 10. Logging
        # --------------------------------------------------------------

        selected_data = scores.get(
            detected_sport,
            {},
        )

        logger.info(
            "SPORT_DETECTED | "
            f"sport={detected_sport} | "
            f"score={selected_data.get('score', 0)} | "
            f"strong={selected_data.get('strong_hits', [])} | "
            f"normal={selected_data.get('normal_hits', [])} | "
            f"hint={hint_sport} | "
            f"league={getattr(news, 'league', None)}"
        )

        return news

    async def process(self, news: RawNews) -> RawNews:
        """
        سازگاری با قرارداد NewsPipeline.

        منطق اصلی تشخیص در detect نگهداری می‌شود.
        """
        return await self.detect(news)
