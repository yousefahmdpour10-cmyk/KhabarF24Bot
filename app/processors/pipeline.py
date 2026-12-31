""" 
خط لوله پردازش KhabarF24 
تشخیص دقیق برای پردازش و انتشار اخبار. 
"""
وارد کردن ناهمگام
از app.ai.content_generator، ContentGenerator را وارد کنید 
از app.models.raw_news، RawNews را وارد کنید
از app.processors.language.detector، LanguageDetector را 
از app.processors.sport وارد کنید، SportDetector را 
از app.processors.category وارد کنید، CategoryDetector را 
از app.processors.duplicate وارد کنید، DuplicateChecker را 
از app.processors.duplicate.story_match وارد کنید، is_same_story را 
از app.processors.credibility وارد کنید، CredibilityChecker را 
از app.processors.importance وارد کنید، ImportanceScorer را وارد کنید
از app.publishers.telegram_publisher، TelegramPublisher را 
از app.publishers.x_publisher وارد کنید، XPublisher را 
از app.publishers.instagram_publisher وارد کنید، InstagramPublisher را 
از app.utils.logger وارد کنید، logger را وارد کنید
کلاس NewsPipeline:
تعریف init (self): self.language = LanguageDetector() self.sport = SportDetector() self.category = CategoryDetector() self.duplicate = DuplicateChecker() self.credibility = CredibilityChecker() self.importance = ImportanceScorer() self.content_generator = ContentGenerator() self.publisher = TelegramPublisher() self.x_publisher = XPublisher() self.ig_publisher = InstagramPublisher()
فرآیند تعریف ناهمگام (خود، اخبار: RawNews) -> RawNews: منبع = str(getattr(news, "source", "") یا "Unknown") original_title = str(getattr(news, "title", "") یا "") title_preview = original_title[:100]
logger.info(
    "Pipeline Started | source=%s | title=%s",
    source,
    title_preview,
)

try:
    news = await self.language.process(news)
    news = await self.sport.process(news)
    news = await self.category.process(news)

    sport_name = getattr(news, "sport_name", None)
    category = getattr(news, "category", "unknown")

    logger.info(
        "Classification | source=%s | category=%s | sport=%s",
        source,
        category,
        sport_name or "not detected",
    )

    news = await self.duplicate.process(news)

    if getattr(news, "is_duplicate", False):
        logger.info(
            "Pipeline Stopped: duplicate | source=%s | title=%s",
            source,
            title_preview,
        )
        return news

    news = await self.credibility.process(news)

    credibility_score = getattr(
        news,
        "credibility_score",
        None,
    )

    if not getattr(news, "is_verified", True):
        logger.warning(
            "Pipeline Stopped: low credibility | "
            "source=%s | score=%s | title=%s",
            source,
            credibility_score,
            title_preview,
        )
        return news

    news = await self.importance.process(news)

    logger.info(
        "News passed filters | source=%s | "
        "credibility=%s | importance=%s | category=%s | sport=%s",
        source,
        credibility_score,
        getattr(news, "importance_score", None),
        category,
        sport_name or "not detected",
    )

    news = await self.content_generator.process(news)

خبر بی‌محتوا (مثل «N12»: برای همیشه رد می‌شود تا هر چرخه


دوباره امتحان کنید

اگر getattr(news, "junk_content", False): 
self.duplicate.mark_seen(news)
logger.info("خط لوله متوقف شد: محتوای کافی نیست | ""source=%s | title=%s", source,
 title_preview, ) اخبار را برمی‌گردانداگر getattr(news, "content_generated", False) نباشد:

نوبت جمینی نیست: خطا نیست، دوباره امتحان می‌شود

اگر getattr(news, "ai_paused", False): 
logger.info( 
"خط لوله متوقف شد: Gemini pacing | source=%s", 
source, 
) 
اخبار را برمی‌گرداند
logger.warning( 
"خط لوله متوقف شد: تولید محتوای هوش مصنوعی با شکست مواجه شد | " 
"source=%s | category=%s | sport=%s | title=%s", 
source, 
category, 
sport_name یا "شناسایی نشده", 
str(getattr(news, "title", "") or "")[:100], 
) 
return news

همین خبر قبلاً از منبع دیگری منتشر شده است (تیتر فارسی تقریباً


یکسان)؛ دوباره منتشر نمی شود.


(پست‌های ESPN تیتر فارسیِ قالبی دارند و مستثنی‌اند)

اگر getattr(news, "skip_story_repeat", False) و ( 
self.duplicate.is_story_repeat(news) 
یا is_same_story( 
getattr(news, "title", ""), 
self.duplicate.headlines[-300:], 
) 
) نباشد، 
`news.is_duplicate = True` 
`self.duplicate.mark_seen(news)` خواهد بود.
logger.info("خط لوله متوقف شد: همین داستان قبلاً منتشر شده است | " "source=%s | title=%s",
 source, str(getattr(news, "title", "") or "")[:100], ) اخبار را برمی‌گرداندمنتشر شده = منتظر self.publisher.publish(news) 
news.published = bool(منتشر شده)
اگر منتشر شده باشد: 
self.duplicate.mark_seen(news)
# انتشار هم‌زمان در X و اینستاگرام بدون مسدود کردن چرخه در صورت خطا
await asyncio.gather(
    self.x_publisher.publish(news),
    self.ig_publisher.publish(news),
    return_exceptions=True,
)

logger.info(
    "Pipeline Finished: PUBLISHED | "
    "source=%s | category=%s | sport=%s | title=%s",
    source,
    category,
    sport_name or "not detected",
    str(getattr(news, "title", "") or "")[:100],
)
در غیر این صورت: logger.warning("خط لوله متوقف شد: انتشار تلگرام ناموفق بود | " "source=%s | category=%s | sport=%s | title=%s", source, category, sport_name یا "شناسایی نشده", str(getattr(news, "title", "") or "")[:100], )
اخبار بازگشت
به جز استثنا: 
logger.exception( 
"خط لوله استثنا | منبع=%s | عنوان=%s", 
منبع, 
title_preview, 
) 
raise
