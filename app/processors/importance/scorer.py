
"""
Importance Scorer

محاسبه اهمیت خبر و تشخیص Breaking.

امتیاز نهایی:
1. Event Score
2. Category Bonus
3. Source Bonus

قواعد ورزشی:
- نام لیگ و مسابقه به‌تنهایی باعث Breaking نمی‌شود.
- قهرمانی، مدال، رکورد، سهمیه و صعود اهمیت بالایی دارند.
- دستاوردهای رشته‌های مختلف ورزشی پشتیبانی می‌شوند.
- اعتبار منبع به‌تنهایی خبر ورزشی را Breaking نمی‌کند.
- از امتیازگیری چندباره برای یک رویداد جلوگیری می‌شود.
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

MAX_SPORT_EVENT_SCORE = 22

# امتیازهای ورزشی به‌صورت مستقل محاسبه می‌شوند.
# نام رقابت به‌تنهایی امتیاز Breaking ایجاد نمی‌کند.


# ----------------------------------------------------------------------
# رویدادهای مهم ورزشی
# ----------------------------------------------------------------------

SPORT_EVENT_GROUPS = {
    "major_competition": {
        "score": 3,
        "keywords": [
            "المپیک",
            "بازی های المپیک",
            "المپیک زمستانی",
            "بازی های آسیایی",
            "بازی های پاراآسیایی",
            "جام جهانی",
            "قهرمانی جهان",
            "مسابقات جهانی",
            "قهرمانی آسیا",
            "مسابقات آسیایی",
            "جام ملت های آسیا",
            "جام ملت های اروپا",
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
            "قهرمانی را کسب کرد",
            "به عنوان قهرمانی رسید",
            "عنوان قهرمانی را کسب کرد",
            "قهرمان شد",
            "به مقام قهرمانی رسید",
            "قهرمانی را به دست آورد",
            "قهرمان لیگ شد",
            "قهرمان جام شد",
            "gold medal",
            "olympic champion",
            "world champion",
            "wins the world championship",
            "wins the title",
            "claims the title",
            "becomes champion",
            "wins the championship",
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
            "مدال کسب کرد",
            "صاحب مدال شد",
            "روی سکوی قهرمانی رفت",
            "روی سکو رفت",
            "سه مدال",
            "دو مدال",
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
            "رکورد تازه ای ثبت کرد",
            "رکورد جدیدی ثبت کرد",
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
        "score": 9,
        "keywords": [
            "سهمیه المپیک گرفت",
            "سهمیه المپیک را کسب کرد",
            "سهمیه المپیک",
            "سهمیه پارالمپیک",
            "سهمیه جهانی",
            "سهمیه مسابقات جهانی",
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
            "final victory",
            "wins the final",
            "final winner",
            "claims the final",
        ],
    },

    "semifinal": {
        "score": 5,
        "keywords": [
            "نیمه نهایی",
            "صعود به نیمه نهایی",
            "راهی نیمه نهایی شد",
            "semifinal",
            "semi-final",
            "reaches the semifinals",
            "advances to the semifinals",
        ],
    },

    "major_victory": {
        "score": 8,
        "keywords": [
            "قهرمان جهان را شکست داد",
            "قهرمان المپیک را شکست داد",
            "قهرمان آسیا را شکست داد",
            "نفر اول جهان را شکست داد",
            "رنک یک جهان را شکست داد",
            "صدرنشین رده بندی جهانی را شکست داد",
            "شگفتی ساز شد",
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

    "important_victory": {
        "score": 6,
        "keywords": [
            "به پیروزی مهمی رسید",
            "پیروزی ارزشمند",
            "برد ارزشمند",
            "پیروزی تاریخی",
            "برد تاریخی",
            "به جمع چهار تیم برتر رسید",
            "به جمع هشت تیم برتر رسید",
            "راهی مرحله حذفی شد",
            "صعود به مرحله حذفی",
            "حذف از مسابقات",
            "از دور رقابت ها کنار رفت",
            "important victory",
            "historic victory",
            "historic win",
            "reaches the knockout stage",
            "advances to the knockout stage",
        ],
    },
}


# ----------------------------------------------------------------------
# نشانه‌های رشته‌های ورزشی
# ----------------------------------------------------------------------

SPORT_CONTEXT_KEYWORDS = [
    "فوتبال",
    "فوتسال",
    "بسکتبال",
    "والیبال",
    "هندبال",
    "تنیس",
    "تنیس روی میز",
    "بدمینتون",
    "کشتی",
    "بوکس",
    "کاراته",
    "تکواندو",
    "جودو",
    "ووشو",
    "کونگ فو",
    "شمشیربازی",
    "وزنه برداری",
    "پاورلیفتینگ",
    "بدنسازی",
    "دوومیدانی",
    "دو و میدانی",
    "شنا",
    "شیرجه",
    "واترپلو",
    "ژیمناستیک",
    "دوچرخه سواری",
    "دوچرخه‌سواری",
    "موتورسواری",
    "فرمول یک",
    "فرمول یک",
    "رالی",
    "اتومبیلرانی",
    "شطرنج",
    "تیراندازی",
    "تیراندازی با کمان",
    "قایقرانی",
    "کانو",
    "روئینگ",
    "اسکی",
    "اسنوبرد",
    "سنگ نوردی",
    "صخره نوردی",
    "گلف",
    "راگبی",
    "بیسبال",
    "سافتبال",
    "اسکیت",
    "پاتیناژ",
    "هاکی",
    "مبارزه آزاد",
    "MMA",
    "UFC",
    "football",
    "futsal",
    "basketball",
    "volleyball",
    "handball",
    "tennis",
    "table tennis",
    "badminton",
    "wrestling",
    "boxing",
    "karate",
    "taekwondo",
    "judo",
    "weightlifting",
    "powerlifting",
    "athletics",
    "swimming",
    "cycling",
    "motorsport",
    "formula 1",
    "formula one",
    "chess",
    "shooting",
    "archery",
    "rowing",
    "canoe",
    "skiing",
    "snowboarding",
    "gymnastics",
    "golf",
    "rugby",
    "baseball",
    "hockey",
    "mma",
]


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
    "کشتی گیر ایرانی",
    "فوتبالیست ایرانی",
    "iran",
    "iranian",
]


# ----------------------------------------------------------------------
# نرمال‌سازی
# ----------------------------------------------------------------------

def normalize_text(value) -> str:
    """یکسان‌سازی متن فارسی و انگلیسی."""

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
        "ـ": "",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = "".join(
        char
        for char in text
        if not unicodedata.category(char).startswith("M")
    )

    text = text.casefold()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def keyword_matches(text: str, keyword: str) -> bool:
    """تطبیق کلیدواژه با مرز مناسب."""

    normalized_text = normalize_text(text)
    normalized_keyword = normalize_text(keyword)

    if not normalized_text or not normalized_keyword:
        return False

    # برای فارسی و انگلیسی از مرز واژه استفاده می‌کنیم.
    pattern = (
        r"(?<!\w)"
        + re.escape(normalized_keyword)
        + r"(?!\w)"
    )

    return bool(re.search(pattern, normalized_text, re.UNICODE))


# ----------------------------------------------------------------------
# جلوگیری از امتیازگیری تکراری
# ----------------------------------------------------------------------

def _matches_without_overlap(text: str, keywords):
    """
    کلیدواژه‌های طولانی‌تر مقدم هستند.
    عبارت کوتاه‌تر داخل عبارت قبلی دوباره امتیاز نمی‌گیرد.
    """

    normalized_keywords = sorted(
        {
            normalize_text(keyword)
            for keyword in keywords
            if normalize_text(keyword)
        },
        key=len,
        reverse=True,
    )

    matched = []

    for keyword in normalized_keywords:
        if not keyword_matches(text, keyword):
            continue

        if any(
            keyword in existing
            or existing in keyword
            for existing in matched
        ):
            continue

        matched.append(keyword)

    return matched


# ----------------------------------------------------------------------
# امتیاز کلیدواژه‌های عمومی
# ----------------------------------------------------------------------

def calculate_event_score(title: str, summary: str) -> int:
    """محاسبه امتیاز عمومی رویداد."""

    text = normalize_text(
        f"{title or ''} {summary or ''}"
    )

    if not text:
        return 0

    matched_phrases = _matches_without_overlap(
        text,
        KEYWORD_SCORES.keys(),
    )

    total_score = 0

    for keyword in matched_phrases:
        # کلید اصلی ممکن است شکل نرمال‌نشده داشته باشد.
        for original, score in KEYWORD_SCORES.items():
            if normalize_text(original) == keyword:
                total_score += int(score)
                break

    return total_score


# ----------------------------------------------------------------------
# امتیاز رویدادهای ورزشی
# ----------------------------------------------------------------------

def calculate_sport_event_score(title: str, summary: str, league=None):
    """
    محاسبه اهمیت رویداد ورزشی.

    هر گروه فقط یک بار امتیاز می‌گیرد.
    نام لیگ و رشته ورزشی به‌تنهایی رویداد مهم نیستند.
    """

    text = normalize_text(
        f"{title or ''} {summary or ''}"
    )

    if not text:
        return 0, []

    total_score = 0
    matched_groups = []

    for group_name, config in SPORT_EVENT_GROUPS.items():
        if any(
            keyword_matches(text, keyword)
            for keyword in config["keywords"]
        ):
            total_score += int(config["score"])
            matched_groups.append(group_name)

    total_score = min(
        total_score,
        MAX_SPORT_EVENT_SCORE,
    )

    # رشته ورزشی یا لیگ به‌تنهایی امتیاز ایجاد نمی‌کند.
    # فقط برای ثبت زمینه و تشخیص بهتر استفاده می‌شود.
    sport_context = any(
        keyword_matches(text, keyword)
        for keyword in SPORT_CONTEXT_KEYWORDS
    )

    if league:
        sport_context = sport_context or bool(
            normalize_text(league)
        )

    # امتیاز ایران فقط وقتی اضافه می‌شود که رویداد ورزشی
    # واقعاً مهم باشد؛ نه صرفاً خبر یک ورزشکار ایرانی.
    iran_context = any(
        keyword_matches(text, keyword)
        for keyword in IRAN_SPORT_KEYWORDS
    )

    if total_score > 0 and iran_context:
        total_score = min(
            total_score + 2,
            MAX_SPORT_EVENT_SCORE,
        )
        matched_groups.append("iran_context")

    if sport_context:
        matched_groups.append("sport_context")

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
    خبر ورزشی از امتیاز منبع برای Breaking استفاده نمی‌کند.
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

        category = (
            getattr(news, "category", None)
            or "general"
        )

        sport = getattr(news, "sport", None)

        is_sport_news = (
            category == "sport"
            or bool(sport)
        )

        # --------------------------------------------------------------
        # 1. امتیاز رویداد عمومی
        # --------------------------------------------------------------

        event_score = calculate_event_score(
            title=title,
            summary=summary,
        )

        # --------------------------------------------------------------
        # 2. امتیاز اختصاصی رویداد ورزشی
        # --------------------------------------------------------------

        sport_event_score = 0
        sport_event_groups = []

        if is_sport_news:

            league = getattr(news, "league", None)

            sport_event_score, sport_event_groups = (
                calculate_sport_event_score(
                    title=title,
                    summary=summary,
                    league=league,
                )
            )

            # جلوگیری از دوباره‌شماری:
            # امتیاز ورزشی جایگزین امتیاز عمومی می‌شود.
            event_score = sport_event_score

        # --------------------------------------------------------------
        # 3. امتیاز دسته
        # --------------------------------------------------------------

        category_bonus = calculate_category_bonus(
            category
        )

        # --------------------------------------------------------------
        # 4. امتیاز منبع
        # --------------------------------------------------------------

        source_score, source_bonus = calculate_source_bonus(
            news,
            category,
        )

        # --------------------------------------------------------------
        # 5. امتیاز نهایی
        # --------------------------------------------------------------

        importance_score = (
            event_score
            + category_bonus
            + source_bonus
        )

        is_breaking = (
            importance_score >= BREAKING_THRESHOLD
        )

        # --------------------------------------------------------------
        # 6. ذخیره نتایج
        # --------------------------------------------------------------

        news.importance_score = importance_score
        news.is_breaking = is_breaking
        news.source_score = source_score

        logger.info(
            "IMPORTANCE | "
            f"category={category} | "
            f"sport={sport} | "
            f"event={event_score} | "
            f"sport_event={sport_event_score} | "
            f"sport_groups={sport_event_groups} | "
            f"category_bonus={category_bonus} | "
            f"source_score={source_score} | "
            f"source_bonus={source_bonus} | "
            f"total={importance_score} | "
            f"breaking={is_breaking}"
        )

        return news
