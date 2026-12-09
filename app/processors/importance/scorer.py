
"""
Importance Scorer

محاسبه اهمیت خبر و تشخیص Breaking.

امتیاز نهایی از چهار بخش تشکیل می‌شود:
1. Event Score       → اهمیت عمومی رویداد
2. Sport Event Score → اهمیت اختصاصی رویدادهای ورزشی
3. Category Bonus    → اهمیت ذاتی دسته خبر
4. Source Bonus      → اعتبار منبع، فقط در دسته‌های مناسب

نکته:
اعتبار منبع به‌تنهایی نباید یک خبر معمولی را Breaking کند.
"""

from app.models.raw_news import RawNews
from app.utils.logger import logger
from app.utils.text_matching import keyword_in_text

from .category_scores import CATEGORY_SCORES
from .keywords import KEYWORD_SCORES
from .source_scores import get_source_score


# ----------------------------------------------------------------------
# تنظیمات اصلی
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


# ----------------------------------------------------------------------
# کلیدواژه‌های اهمیت اختصاصی ورزش
#
# هر گروه فقط بالاترین امتیاز خود را وارد محاسبه می‌کند.
# به این ترتیب چند عبارت مشابه باعث چندباره‌شماری نمی‌شوند.
# ----------------------------------------------------------------------

SPORT_EVENT_GROUPS = {

    # مسابقات بزرگ و معتبر
    "major_competition": {
        6: (
            "olympic games",
            "olympics",
            "پارالمپیک",
            "المپیک",
            "بازی‌های آسیایی",
            "بازی های آسیایی",
            "بازی‌های پاراآسیایی",
            "بازی های پاراآسیایی",
            "قهرمانی جهان",
            "جام جهانی",
            "world championship",
            "world championships",
            "world cup",
            "asian games",
            "european championship",
            "continental championship",
            "قهرمانی آسیا",
            "قهرمانی اروپا",
        ),
    },

    # مدال و قهرمانی
    "achievement": {
        12: (
            "قهرمان جهان شد",
            "قهرمان المپیک شد",
            "قهرمان آسیا شد",
            "قهرمان اروپا شد",
            "قهرمان مسابقات شد",
            "به مدال طلا رسید",
            "مدال طلای المپیک",
            "مدال طلای جهان",
            "مدال طلای آسیا",
            "مدال نقره المپیک",
            "مدال برنز المپیک",
            "قهرمانی را کسب کرد",
            "عنوان قهرمانی را کسب کرد",
            "champion of the world",
            "world champion",
            "olympic champion",
            "wins the gold medal",
            "gold medalist",
            "gold medal",
            "wins the championship",
            "claims the title",
        ),
        10: (
            "مدال طلا",
            "مدال نقره",
            "مدال برنز",
            "کسب مدال",
            "مدال‌آور",
            "مدال آور",
            "روی سکوی قهرمانی",
            "روی سکو رفت",
            "قهرمان شد",
            "به مقام قهرمانی رسید",
            "champion",
            "wins gold",
            "silver medal",
            "bronze medal",
            "medal winner",
            "podium finish",
        ),
    },

    # فینال و مراحل تعیین‌کننده
    "decisive_stage": {
        8: (
            "فینال المپیک",
            "فینال جام جهانی",
            "فینال قهرمانی جهان",
            "فینال مسابقات جهانی",
            "فینال مسابقات آسیایی",
            "راهی فینال شد",
            "به فینال رسید",
            "final of the world championship",
            "olympic final",
            "world cup final",
            "reaches the final",
            "into the final",
        ),
        6: (
            "نیمه‌نهایی جام جهانی",
            "نیمه نهایی جام جهانی",
            "نیمه‌نهایی قهرمانی جهان",
            "نیمه نهایی قهرمانی جهان",
            "نیمه‌نهایی المپیک",
            "نیمه نهایی المپیک",
            "به نیمه‌نهایی رسید",
            "به نیمه نهایی رسید",
            "reaches the semi-final",
            "reaches the semifinal",
            "semi-final",
            "semifinal",
        ),
    },

    # رکوردشکنی
    "record": {
        12: (
            "رکورد جهانی را شکست",
            "رکورد المپیک را شکست",
            "رکورد جهان را جابه‌جا کرد",
            "رکورد جدید جهان",
            "رکوردشکنی تاریخی",
            "رکورد تاریخی جهان",
            "رکورد جهانی جدید",
            "world record",
            "breaks the world record",
            "sets a new world record",
            "olympic record",
            "new world record",
        ),
        9: (
            "رکورد ملی را شکست",
            "رکورد آسیا را شکست",
            "رکورد قاره‌ای",
            "رکورد جدید ایران",
            "رکورد جدید آسیا",
            "رکوردشکنی کرد",
            "رکورد جدید ثبت کرد",
            "breaks the national record",
            "asian record",
            "national record",
            "record-breaking",
        ),
    },

    # صعود و راه‌یابی
    "qualification": {
        8: (
            "به المپیک صعود کرد",
            "سهمیه المپیک گرفت",
            "سهمیه پارالمپیک گرفت",
            "به جام جهانی صعود کرد",
            "صعود به جام جهانی",
            "راهی المپیک شد",
            "جواز حضور در المپیک",
            "جواز حضور در جام جهانی",
            "به فینال المپیک راه یافت",
            "qualified for the olympics",
            "qualifies for the world cup",
            "secures olympic qualification",
            "books a place at the olympics",
        ),
        6: (
            "به مرحله بعد صعود کرد",
            "صعود به مرحله بعد",
            "به دور بعد راه یافت",
            "راهی دور بعد شد",
            "به مرحله حذفی رسید",
            "صعود به مرحله حذفی",
            "qualified for the next round",
            "advances to the next round",
            "reaches the knockout stage",
        ),
    },

    # پیروزی‌های بسیار مهم
    "major_victory": {
        7: (
            "قهرمان المپیک را شکست داد",
            "قهرمان جهان را شکست داد",
            "نفر اول رده‌بندی جهان را شکست داد",
            "صدرنشین رده‌بندی جهانی را شکست داد",
            "شگفتی‌ساز شد",
            "پیروزی تاریخی مقابل",
            "defeats the world champion",
            "upsets the world number one",
            "historic victory over",
            "stuns the defending champion",
        ),
    },
}


# ----------------------------------------------------------------------
# نشانه‌های مرتبط با دستاورد ایران
#
# این امتیاز فقط زمانی اضافه می‌شود که یک رویداد مهم ورزشی
# هم در خبر تشخیص داده شده باشد.
# ----------------------------------------------------------------------

IRAN_SPORT_KEYWORDS = (
    "ایران",
    "ایرانی",
    "تیم ملی ایران",
    "ملی‌پوش ایران",
    "ملی پوش ایران",
    "ورزشکار ایرانی",
    "نماینده ایران",
    "iran",
    "iranian",
    "team iran",
)


class ImportanceScorer:
    """
    محاسبه امتیاز اهمیت خبر.

    فرمول:

        total =
            event_score
            + sport_event_score
            + category_bonus
            + source_bonus

    Breaking زمانی فعال می‌شود که امتیاز نهایی
    به BREAKING_THRESHOLD برسد.
    """

    async def process(
        self,
        news: RawNews,
    ) -> RawNews:

        title = str(
            getattr(news, "title", "") or ""
        )

        summary = str(
            getattr(news, "summary", "") or ""
        )

        source = str(
            getattr(news, "source", "") or "Unknown"
        )

        source_id = getattr(
            news,
            "source_id",
            None,
        )

        text = f"{title} {summary}".strip()

        category = str(
            getattr(news, "category", None) or ""
        ).strip().lower()

        # --------------------------------------------------------------
        # 1. امتیاز عمومی رویداد
        # --------------------------------------------------------------

        event_score = self._calculate_event_score(text)

        # --------------------------------------------------------------
        # 2. امتیاز اختصاصی رویداد ورزشی
        # --------------------------------------------------------------

        sport_event_score = 0

        sport = getattr(news, "sport", None)

        is_sport = (
            category == "sport"
            or bool(sport)
        )

        if is_sport:
            league = str(
                getattr(news, "league", "") or ""
            )

            sport_text = f"{text} {league}".strip()

            sport_event_score = (
                self._calculate_sport_event_score(
                    sport_text
                )
            )

        # --------------------------------------------------------------
        # 3. امتیاز ذاتی دسته خبر
        # --------------------------------------------------------------

        category_score = CATEGORY_SCORES.get(
            category,
            0,
        )

        category_bonus = min(
            category_score,
            6,
        )

        # --------------------------------------------------------------
        # 4. امتیاز اعتبار منبع
        # --------------------------------------------------------------

        source_score = get_source_score(
            source=news,
            source_id=source_id,
            default=DEFAULT_SOURCE_SCORE,
        )

        source_bonus = 0

        if category in SOURCE_BONUS_CATEGORIES:

            if source_score >= 9:
                source_bonus = 2

            elif source_score >= 8:
                source_bonus = 1

        # --------------------------------------------------------------
        # امتیاز نهایی
        # --------------------------------------------------------------

        score = (
            event_score
            + sport_event_score
            + category_bonus
            + source_bonus
        )

        news.importance_score = score

        news.is_breaking = (
            score >= BREAKING_THRESHOLD
        )

        # --------------------------------------------------------------
        # ذخیره امتیاز منبع
        # --------------------------------------------------------------

        try:
            news.source_score = source_score

        except (
            AttributeError,
            TypeError,
        ):
            pass

        logger.info(
            "Importance Score | "
            "source=%s | "
            "source_id=%s | "
            "total=%s | "
            "event=%s | "
            "sport_event=%s | "
            "category=%s | "
            "category_bonus=%s | "
            "source_score=%s | "
            "source_bonus=%s | "
            "breaking=%s",
            source,
            source_id or "unknown",
            score,
            event_score,
            sport_event_score,
            category,
            category_bonus,
            source_score,
            source_bonus,
            news.is_breaking,
        )

        return news

    # ------------------------------------------------------------------
    # امتیاز عمومی رویداد
    # ------------------------------------------------------------------

    @staticmethod
    def _calculate_event_score(
        text: str,
    ) -> int:

        matches = []

        for keyword, value in KEYWORD_SCORES.items():

            if not keyword:
                continue

            if keyword_in_text(keyword, text):
                matches.append(
                    (keyword, value)
                )

        matches.sort(
            key=lambda item: len(item[0]),
            reverse=True,
        )

        accepted_keywords = []
        total_score = 0

        for keyword, value in matches:

            normalized_keyword = str(
                keyword
            ).casefold()

            overlaps = any(
                normalized_keyword in accepted.casefold()
                or accepted.casefold() in normalized_keyword
                for accepted in accepted_keywords
            )

            if overlaps:
                continue

            accepted_keywords.append(keyword)
            total_score += value

        return total_score

    # ------------------------------------------------------------------
    # امتیاز اختصاصی رویداد ورزشی
    # ------------------------------------------------------------------

    @classmethod
    def _calculate_sport_event_score(
        cls,
        text: str,
    ) -> int:
        """
        در هر گروه فقط بالاترین امتیاز ثبت می‌شود.

        گروه‌ها مستقل‌اند؛ بنابراین مثلاً یک خبر می‌تواند
        هم‌زمان امتیاز رقابت بزرگ، فینال و مدال را دریافت کند.

        وجود نام یک مسابقه به‌تنهایی برای Breaking شدن کافی نیست.
        """

        group_scores = {}

        for group_name, levels in SPORT_EVENT_GROUPS.items():

            best_score = 0

            for value, keywords in levels.items():

                matched = any(
                    keyword_in_text(keyword, text)
                    for keyword in keywords
                )

                if matched:
                    best_score = max(
                        best_score,
                        value,
                    )

            group_scores[group_name] = best_score

        total_score = sum(
            group_scores.values()
        )

        # --------------------------------------------------------------
        # امتیاز تکمیلی برای دستاوردهای مرتبط با ایران
        #
        # این امتیاز فقط در صورت وجود یک رویداد مهم ورزشی
        # و اشاره به ایران یا ورزشکار ایرانی فعال می‌شود.
        # --------------------------------------------------------------

        has_iran_reference = any(
            keyword_in_text(keyword, text)
            for keyword in IRAN_SPORT_KEYWORDS
        )

        has_important_event = total_score > 0

        if has_iran_reference and has_important_event:
            total_score += 4

        return total_score
