""" X (Twitter) Publisher - KhabarF24 
انتشار خودکار متن (حداکثر ۲۸۰ کاراکتر) به همراه تصویر واترمارک‌دار در X. " 
""
وارد کردن asyncio، 
وارد کردن io، 
وارد کردن tweepy
از پیکربندی، تنظیمات را 
از app.models.raw_news وارد کنید، RawNews را 
از app.formatter.formatter وارد کنید، Formatter را 
از app.utils.watermark وارد کنید، build_watermarked_image را 
از app.utils.logger وارد کنید، logger را وارد کنید
X_CHAR_LIMIT = 275
کلاس XPublisher: 
تعریف init (self): 
self.enabled = bool( 
settings.X_ENABLED 
و settings.X_API_KEY 
و settings.X_API_SECRET 
و settings.X_ACCESS_TOKEN 
و settings.X_ACCESS_TOKEN_SECRET 
)
if not self.enabled:
    logger.info("XPublisher غیرفعال است (کلیدهای X تنظیم نشده‌اند).")
    return

کلاینت v2 برای ارسال توییت

self.client = tweepy.Client( 
کلید_مصرف‌کننده=تنظیمات.X_API_KEY، 
راز_مصرف‌کننده=تنظیمات.X_API_SECRET، 
رمز_دسترسی=تنظیمات.X_ACCESS_TOKEN، 
راز_دسترسی=تنظیمات.X_ACCESS_TOKEN_SECRET، 
)

API v1.1 صرفاً برای آپلود تصویر (طبق استاندارد X API)

auth = tweepy.OAuth1UserHandler(settings.X_API_KEY, settings.X_API_SECRET, settings.X_ACCESS_TOKEN, settings.X_ACCESS_TOKEN_SECRET, ) self.api_v1 = tweepy.API(auth) self.formatter = Formatter()
@staticmethod 
def _prepare_tweet_text(text: str) -> str: 
"""کوتاه‌سازی هوشمند متن برای سازگاری با سقف ۲۸۰ کاراکتر ایکس.""" 
lines = [line.strip() for line in text.splitlines() if line.strip()] 
cleaned = [ 
line for 
line.strip()] cleaned = [line for line in lines. line.lower() 
] 
body = "\n\n". join(cleaned) اگر پاک شود else text.strip()
اگر len(body) <= X_CHAR_LIMIT: متن اصلی را برمی‌گرداند
`truncated = body[: X_CHAR_LIMIT - 3].rsplit(" ", 1)[0]` return f"{truncated}..."`
@staticmethod 
def _get_image_url(news: RawNews) -> str: 
image_url = getattr(news, "image_url", None) 
if not image_url and isinstance(getattr(news, "raw_data", None), dict): 
image_url = ( 
news.raw_data.get("image_url") 
or news.raw_data.get("photo_url") 
) 
return str(image_url or "").strip()
def _post_sync(self, tweet_text: str, image_bytes: bytes | None) -> bool: 
media_ids = None 
if image_bytes: 
try: 
media = self.api_v1.media_upload( 
filename="khabarf24.jpg", 
file=io.BytesIO(image_bytes), 
) 
media_ids = [media.media_id] 
except Exception as media_err: 
logger.warning("آپلود رسانه X با شکست مواجه شد، فقط متن ارسال: %s", media_err)
تابع response = self.client.create_tweet(text=tweet_text, media_ids=media_ids,) تابع bool(response و response.data) را برمی‌گرداند.async def publish(self, news: RawNews) -> bool: 
اگر self.enabled نباشد: 
return False
title = getattr(news, "title", "") یا "" try: raw_text = getattr(news, "prebuilt_text", None) if not raw_text: raw_text = await self.formatter.format(news)
tweet_text = self._prepare_tweet_text(str(raw_text or ""))
if not tweet_text:
    return False

image_bytes = None
image_url = self._get_image_url(news)
if image_url:
    try:
        image_bytes = await build_watermarked_image(image_url)
    except Exception as wm_err:
        logger.warning("X watermark build failed: %s", wm_err)

success = await asyncio.to_thread(
    self._post_sync,
    tweet_text,
    image_bytes,
)

if success:
    logger.info("Published to X: %s", title[:70])
return success
