""" 
Instagram Publisher - KhabarF24 
انتشار خودکار پست تصویری و ریلز از طریق Instagram Graph API. 
"""
وارد کردن آسینچو 
وارد کردن httpx
از پیکربندی، تنظیمات را 
از app.models.raw_news وارد کنید، RawNews را 
از app.formatter.formatter وارد کنید، قالب‌بندی را 
از app.utils.logger وارد کنید، logger را وارد کنید
GRAPH_API_VERSION = "نسخه ۲۱.۰" 
BASE_GRAPH_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}" 
IG_CAPTION_LIMIT = ۲۲۰۰
کلاس InstagramPublisher: 
def init (self): 
self.enabled = bool( 
settings.IG_ENABLED 
و settings.IG_ACCESS_TOKEN 
و settings.IG_ACCOUNT_ID 
)
if not self.enabled:
    logger.info("InstagramPublisher غیرفعال است (کلیدهای اینستاگرام تنظیم نشده‌اند).")
    return

self.account_id = settings.IG_ACCOUNT_ID
self.token = settings.IG_ACCESS_TOKEN
self.formatter = Formatter()
‎@staticmethod def _get_media_urls(news: RawNews) -> tuple[str, str]: video_url = getattr(news, "video_url", None) image_url = getattr(news, "image_url", None)
if isinstance(getattr(news, "raw_data", None), dict):
    if not video_url:
        video_url = news.raw_data.get("video_url")
    if not image_url:
        image_url = (
            news.raw_data.get("image_url")
            or news.raw_data.get("photo_url")
        )

return str(video_url or "").strip(), str(image_url or "").strip()
async def publish(self, news: RawNews) -> bool: اگر self.enabled نباشد: return False
title = getattr(news, "title", "") or ""
video_url, image_url = self._get_media_urls(news)

اینستاگرام بدون عکس یا ویدئو امکان پست ندارد

اگر video_url و image_url نباشند: 
logger.info("IG skiped (no image/video): %s", title[:70]) 
مقدار False را برمی‌گرداند
امتحان کنید: 
raw_text = getattr(news, "prebuilt_text", None) 
اگر نه raw_text: 
raw_text = await self.formatter.format(news)
اگر عنوان نباشد، مقدار false را برمی‌گرداند. caption = self._prepare_caption(str(raw_text یا ""))
همگام‌سازی غیر همزمان با httpx.AsyncClient(timeout=60.0) به عنوان کلاینت: media_endpoint = f"{BASE_GRAPH_URL}/{self.account_id}/media"
if video_url:
    payload = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "access_token": self.token,
    }
else:
    payload = {
        "image_url": image_url,
        "caption": caption,
        "access_token": self.token,
    }

create_resp = await client.post(media_endpoint, data=payload)
create_data = create_resp.json()

if "id" not in create_data:
    logger.warning("IG container creation failed: %s", create_data)
    return False

container_id = create_data["id"]

if video_url:
    ready = await self._wait_for_container(client, container_id)
    if not ready:
        return False

publish_endpoint = f"{BASE_GRAPH_URL}/{self.account_id}/media_publish"
pub_resp = await client.post(
    publish_endpoint,
    data={
        "creation_id": container_id,
        "access_token": self.token,
    },
)
pub_data = pub_resp.json()

if "id" in pub_data:
    logger.info("Published to Instagram: %s", title[:70])
    return True

logger.warning("IG media_publish failed: %s", pub_data)
return False
به جز استثنا به عنوان مثال: 
logger.warning("خطای انتشار اینستاگرام برای '%s': %s", title[:70], به جز) 
return False
