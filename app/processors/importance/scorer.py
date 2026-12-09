
"""
Importance Scorer

محاسبه اهمیت خبر و تشخیص Breaking.

امتیاز نهایی از سه بخش تشکیل می‌شود:
1. Event Score     → اهمیت رویداد و کلیدواژه‌های آن
2. Category Bonus  → اهمیت ذاتی دسته خبر
3. Source Bonus    → اعتبار منبع، فقط در دسته‌های مناسب

در خبرهای ورزشی:
- صرف نام مسابقه یا لیگ باعث Breaking نمی‌شود.
- قهرمانی، مدال، رکورد، سهمیه و صعود اهمیت بالاتری دارند.
- اعتبار منبع به‌تنهایی خبر ورزشی را Breaking نمی‌کند.
"""

import re
import unicodedata

from app.models.raw_news import RawNews
from app.processors.importance.category_scores import CATEGORY_SCORES
from app.processors.importance.keywords import KEYWORD_SCORES
from app.processors.importance.source_scores import get_source_score
from app.utils.logger import logger


# ----------------------------------------------------------------------
# تنظیمات عمومی
# ----------------------------------------------------------------------

BREAKING_THRESHOLD = 25
DEFAULT_SOURCE_SCORE = 5

SOURCE_BONUS_CATEGORIES = {
    "politics",
    "iran",
    "economy",
    "health",
    "weather",
    "technology",
}

SOURCE_BONUS_HIGH = 2
SOURCE_BONUS_MEDIUM = 1

# حداکثر امتیاز رویدادهای ورزشی قبل از اضافه شدن امتیاز دسته و ایران
MAX_SPORT_EVENT_SCORE = 22


# ----------------------------------------------------------------------
# رویدادهای ورزشی مهم
# ----------------------------------------------------------------------

SPORT_EVENT_GROUPS = {
    "major_competition": {
        "score": 6,
        "keywords": [
            "المپیک",
            "بازی های المپیک",
            "بازی‌های المپیک",
            "المپیک زمستانی",
            "بازی های آسیایی",
            "بازی‌های آسیایی",
            "بازی های پاراآسیایی",
            "بازی‌های پاراآسیایی",
            "جام جهانی",
            "قهرمانی جهان",
            "مسابقات جهانی",
            "قهرمانی آسیا",
            "مسابقات آسیایی",
            "جام ملت های آسیا",
            "جام ملت‌های آسیا",
            "جام ملت های اروپا",
            "جام ملت‌های اروپا",
            "لیگ قهرمانان اروپا",
            "لیگ قهرمانان آسیا",
            "world cup",
            "world championship",
            "world championships",
            "olympic games",
            "olympics",
            "asian games",
            "paralympic games",
            "continental championship",
            "champions league",
        ],
    },

    "championship": {
        "score": 12,
        "keywords": [
            "قهرمان جهان شد",
            "قهرمان جهان",
            "قهرمان المپیک شد",
            "قهرمان المپیک",
            "قهرمان آسیا شد",
            "قهرمان آسیا",
            "قهرمان اروپا شد",
            "قهرمان اروپا",
            "قهرمان مسابقات شد",
            "قهرمان رقابت ها شد",
            "قهرمان رقابت‌ها شد",
            "قهرمانی را کسب کرد",
            "به عنوان قهرمانی رسید",
            "عنوان قهرمانی را کسب کرد",
            "مدال طلای المپیک",
            "مدال طلای جهان",
            "مدال طلای آسیا",
            "gold medal",
            "olympic champion",
            "world champion",
            "wins the world championship",
            "wins the title",
            "claims the title",
        ],
    },

    "medal": {
        "score": 10,
        "keywords": [
            "مدال المپیک",
            "مدال جهانی",
            "مدال آسیایی",
            "مدال طلا",
            "مدال نقره",
            "مدال برنز",
            "مدال آور شد",
            "مدال‌آور شد",
            "مدال کسب کرد",
            "صاحب مدال شد",
            "روی سکوی قهرمانی رفت",
            "روی سکو رفت",
            "gold medal",
            "silver medal",
            "bronze medal",
            "wins a medal",
            "medal winner",
            "medalist",
            "podium finish",
        ],
    },

    "record": {
        "score": 12,
        "keywords": [
            "رکورد جهانی را شکست",
            "رکورد جهان را شکست",
            "رکورد جهانی ثبت کرد",
            "رکورد جدید جهان",
            "رکورد المپیک را شکست",
            "رکورد المپیک",
            "رکورد آسیا را شکست",
            "رکورد آسیایی ثبت کرد",
            "رکورد ملی را شکست",
            "رکورد ملی ثبت کرد",
            "رکوردشکنی کرد",
            "رکورد شکنی کرد",
            "world record",
            "breaks the world record",
            "sets a world record",
            "olympic record",
            "asian record",
            "national record",
            "record-breaking",
        ],
    },

    "qualification": {
        "score": 8,
        "keywords": [
            "سهمیه المپیک گرفت",
            "سهمیه المپیک را کسب کرد",
            "سهمیه المپیک",
            "سهمیه پارالمپیک",
            "سهمیه جهانی",
            "صعود به جام جهانی",
            "به جام جهانی صعود کرد",
            "راهی جام جهانی شد",
            "به المپیک صعود کرد",
            "جواز حضور در المپیک",
            "جواز حضور در مسابقات جهانی",
            "به فینال راه یافت",
            "فینالیست شد",
            "صعود به فینال",
            "به دور بعد صعود کرد",
            "راهی مرحله بعد شد",
            "qualifies for the olympics",
            "olympic qualification",
            "qualifies for the world cup",
            "qualified for the final",
            "reaches the final",
            "advances to the final",
            "secures qualification",
        ],
    },

    "final": {
        "score": 8,
        "keywords": [
            "قهرمان فینال شد",
            "برنده فینال",
            "پیروزی در فینال",
            "فینال مسابقات",
            "فینال رقابت ها",
            "فینال رقابت‌ها",
            "final victory",
            "wins the final",
            "final winner",
            "claims the final",
        ],
    },

    "semifinal": {
        "score": 6,
        "keywords": [
            "نیمه نهایی",
            "نیمه‌نهایی",
            "صعود به نیمه نهایی",
            "صعود به نیمه‌نهایی",
            "راهی نیمه نهایی شد",
            "راهی نیمه‌نهایی شد",
            "semifinal",
            "semi-final",
            "reaches the semifinals",
            "advances to the semifinals",
        ],
    },

    "major_victory": {
        "score": 7,
        "keywords": [
            "قهرمان جهان را شکست داد",
            "قهرمان المپیک را شکست داد",
            "قهرمان آسیا را شکست داد",
            "نفر اول جهان را شکست داد",
            "رنک یک جهان را شکست داد",
            "صدرنشین رده بندی جهانی را شکست داد",
            "صدرنشین رده‌بندی جهانی را شکست داد",
            "شگفتی ساز شد",
            "شگفتی‌ساز شد",
            "قهرمان را حذف کرد",
            "حذف قهرمان جهان",
            "حذف قهرمان المپیک",
            "upsets the world champion",
            "defeats the olympic champion",
            "beats the world number one",
            "major upset",
            "stuns the champion",
        ],
    },
}


# ----------------------------------------------------------------------
# نشانه‌های ارتباط رویداد ورزشی با ایران
# ----------------------------------------------------------------------

IRAN_SPORT_KEYWORDS = [
    "ایران",
    "ایرانی",
    "تیم ملی ایران",
    "نماینده ایران",
    "نمایندگان ایران",
    "ورزشکار ایرانی",
    "ملی پوش ایران",
    "ملی‌پوش ایران",
    "کشتی گیر ایرانی",
    "کشتی‌گیر ایرانی",
    "فوتبالیست ایرانی",
    "iran",
    "iranian",
]


# ----------------------------------------------------------------------
# نرمال‌سازی متن
# ----------------------------------------------------------------------

def normalize_text(value) -> str:
    """یکسان‌سازی متن فارسی و انگلیسی برای بررسی کلیدواژه‌ها."""

    if value is None:
        return ""

    text = str(value)

    text = unicodedata.normalize("NFKC", text)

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


def keyword_matches(text: str, keyword: str) -> bool:
    """
    بررسی امن کلیدواژه.

    برای عبارت‌های انگلیسی از مرز واژه استفاده می‌شود
    تا تطبیق‌های ناخواسته کمتر شوند.
    """

    normalized_text = normalize_text(text)
    normalized_keyword = normalize_text(keyword)

    if not normalized_text or not normalized_keyword:
        return False

    if re.search(r"[a-z]", normalized_keyword):
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(normalized_keyword)
            + r"(?![a-z0-9])"
        )
        return bool(re.search(pattern, normalized_text))

    return normalized_keyword in normalized_text


# ----------------------------------------------------------------------
# امتیاز کلیدواژه‌های عمومی
# ----------------------------------------------------------------------

def calculate_event_score(title: str, summary: str) -> int:
    """
    محاسبه امتیاز رویداد از کلیدواژه‌های اهمیت.

    کلیدواژه‌های طولانی‌تر بررسی می‌شوند و در صورت هم‌پوشانی،
    یک عبارت کوتاه‌تر دوباره امتیاز نمی‌گیرد.
    """

    text = normalize_text(f"{title or ''} {summary or ''}")

    if not text:
        return 0

    matched_phrases = []
    total_score = 0

    keywords = sorted(
        KEYWORD_SCORES.items(),
        key=lambda item: len(normalize_text(item[0])),
        reverse=True,
    )

    for keyword, score in keywords:
        normalized_keyword = normalize_text(keyword)

        if not normalized_keyword:
            continue

        if not keyword_matches(text, normalized_keyword):
            continue

        # جلوگیری از امتیازگیری دوباره برای عبارت‌های هم‌پوشان
        if any(
            normalized_keyword in existing
            or existing in normalized_keyword
            for existing in matched_phrases
        ):
            continue

        matched_phrases.append(normalized_keyword)
        total_score += int(score)

    return total_score


# ----------------------------------------------------------------------
# امتیاز رویدادهای ورزشی
# ----------------------------------------------------------------------

def calculate_sport_event_score(title: str, summary: str, league=None):
    """
    محاسبه اهمیت رویدادهای ورزشی.

    هر گروه فقط بالاترین امتیاز تطبیق خود را دریافت می‌کند.
    سپس امتیاز گروه‌ها جمع می‌شود.

    نام لیگ به‌تنهایی برای تشخیص اهمیت کافی نیست؛
    فقط در کنار یک رویداد مهم می‌تواند امتیاز رقابت را اضافه کند.
    """

    text = normalize_text(
        f"{title or ''} {summary or ''} {league or ''}"
    )

    if not text:
        return 0, []

    total_score = 0
    matched_groups = []

    for group_name, config in SPORT_EVENT_GROUPS.items():
        group_score = 0
        group_matched = False

        for keyword in config["keywords"]:
            if keyword_matches(text, keyword):
                group_score = max(
                    group_score,
                    int(config["score"]),
                )
                group_matched = True

        if group_matched:
            total_score += group_score
            matched_groups.append(group_name)

    total_score = min(total_score, MAX_SPORT_EVENT_SCORE)

    # اشاره به ایران فقط در صورتی امتیاز می‌گیرد که
    # متن قبلاً یک رویداد مهم ورزشی داشته باشد.
    iran_context = any(
        keyword_matches(text, keyword)
        for keyword in IRAN_SPORT_KEYWORDS
    )

    if total_score > 0 and iran_context:
        total_score = min(
            total_score + 4,
            MAX_SPORT_EVENT_SCORE,
        )
        matched_groups.append("iran_context")

    return total_score, matched_groups


# ----------------------------------------------------------------------
# امتیاز دسته‌بندی
# ----------------------------------------------------------------------

def calculate_category_bonus(category: str) -> int:
    """محاسبه امتیاز پایه دسته خبر."""

    if not category:
        return 0

    try:
        score = CATEGORY_SCORES.get(category, 0)
        return min(int(score), 6)
    except (TypeError, ValueError):
        return 0


# ----------------------------------------------------------------------
# امتیاز اعتبار منبع
# ----------------------------------------------------------------------

def calculate_source_bonus(news, category: str):
    """
    اعتبار منبع فقط در دسته‌های مجاز اثر دارد.
    ورزش از این امتیاز مستقل است.
    """

    if category not in SOURCE_BONUS_CATEGORIES:
        return DEFAULT_SOURCE_SCORE, 0

    source_id = getattr(news, "source_id", None)

    try:
        source_score = get_source_score(
            source=news,
            source_id=source_id,
            default=DEFAULT_SOURCE_SCORE,
        )
        source_score = int(source_score)
    except (TypeError, ValueError, AttributeError):
        source_score = DEFAULT_SOURCE_SCORE
    except Exception:
        source_score = DEFAULT_SOURCE_SCORE

    if source_score >= 9:
        return source_score, SOURCE_BONUS_HIGH

    if source_score >= 8:
        return source_score, SOURCE_BONUS_MEDIUM

    return source_score, 0


# ----------------------------------------------------------------------
# Importance Scorer
# ----------------------------------------------------------------------

class ImportanceScorer:
    """محاسبه اهمیت خبر و تشخیص خبر فوری."""

    async def process(self, news: RawNews) -> RawNews:
        title = getattr(news, "title", "") or ""
        summary = getattr(news, "summary", "") or ""

        category = getattr(news, "category", None) or "general"

        # 1. امتیاز رویداد عمومی
        event_score = calculate_event_score(
            title=title,
            summary=summary,
        )

        # 2. امتیاز رویداد ورزشی
        sport_event_score = 0
        sport_event_groups = []

        sport = getattr(news, "sport", None)

        if category == "sport" or sport:
            league = getattr(news, "league", None)

            sport_event_score, sport_event_groups = (
                calculate_sport_event_score(
                    title=title,
                    summary=summary,
                    league=league,
                )
            )

        # 3. جلوگیری از دوباره‌شماری کلیدواژه‌های عمومی
        # در خبرهای ورزشی، امتیاز اختصاصی رویداد ورزشی
        # جایگزین امتیاز عمومی می‌شود.
        if category == "sport" or sport:
            event_score = sport_event_score

        # 4. امتیاز پایه دسته
        category_bonus = calculate_category_bonus(category)

        # 5. امتیاز منبع
        source_score, source_bonus = calculate_source_bonus(
            news,
            category,
        )

        # 6. امتیاز نهایی
        importance_score = (
            event_score
            + category_bonus
            + source_bonus
        )

        is_breaking = importance_score >= BREAKING_THRESHOLD

        # 7. ذخیره نتایج
        news.importance_score = importance_score
        news.is_breaking = is_breaking
        news.source_score = source_score

        logger.info(
            "IMPORTANCE | "
            f"category={category} | "
            f"event={event_score} | "
            f"sport_groups={sport_event_groups} | "
            f"category_bonus={category_bonus} | "
            f"source_score={source_score} | "
            f"source_bonus={source_bonus} | "
            f"total={importance_score} | "
            f"breaking={is_breaking}"
        )

        return news
