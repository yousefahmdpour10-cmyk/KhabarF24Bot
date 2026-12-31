"""
Instagram Publisher - KhabarF24
انتشار خودکار پست تصویری و ریلز از طریق Instagram Graph API.
"""
import asyncio
import aiohttp
from config import settings
from app.models.raw_news import RawNews
from app.formatter.formatter import Formatter
from app.utils.logger import logger
GRAPH_API_VERSION = "v21.0"
BASE_GRAPH_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}"
IG_CAPTION_LIMIT = 2200
class InstagramPublisher:
def init(self):
self.enabled = bool(
settings.IG_ENABLED
and settings.IG_ACCESS_TOKEN
and settings.IG_ACCOUNT_ID
)
if not self.enabled:
    logger.info("InstagramPublisher غیرفعال است (کلیدهای اینستاگرام تنظیم نشده‌اند).")
    return

self.account_id = settings.IG_ACCOUNT_ID
self.token = settings.IG_ACCESS_TOKEN
self.formatter = Formatter()
@staticmethod
def _get_media_urls(news: RawNews) -> tuple[str, str]:
video_url = getattr(news, "video_url", None)
if isinstance(getattr(news, "raw_data", None), dict):
    if not video_url:
        video_url = news.raw_data.get("video_url")
    if not image_url:
        image_url = (
            news.raw_data.get("image_url")
            or news.raw_data.get("photo_url")
        )

return str(video_url or "").strip(), str(image_url or "").strip()
@staticmethod
def _prepare_caption(text: str) -> str:
caption = text.strip()
if "#خبر" not 
async def _wait_for_container(
self,
session: aiohttp.ClientSession,
container_id: str,
) -> bool:
"""بررسی 
async def publish(self, news: RawNews) -> bool:
if not self.enabled:
return False
title = getattr(news, "title", "") or ""
video_url, image_url = self._get_media_urls(news)

اینستاگرام بدون عکس یا ویدئو امکان پست ندارد

if not video_url and not image_url:
logger.info("IG skipped (no image/video): %s", title[:70])
return False
try:
raw_text = getattr(news, "prebuilt_text", None)
if not raw_text:
raw_text = await self.formatter.format(news)
caption = self._prepare_caption(str(raw_text or ""))
if not caption:
return False
timeout = aiohttp.ClientTimeout(total=60)
async with aiohttp.ClientSession(timeout=timeout) as session:
media_endpoint = f"{BASE_GRAPH_URL}/{self.account_id}/media"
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

async with session.post(media_endpoint, data=payload) as create_resp:
    create_data = await create_resp.json()

if "id" not in create_data:
    logger.warning("IG container creation failed: %s", create_data)
    return False

container_id = create_data["id"]

if video_url:
    ready = await self._wait_for_container(session, container_id)
    if not ready:
        return False

publish_endpoint = f"{BASE_GRAPH_URL}/{self.account_id}/media_publish"
async with session.post(
    publish_endpoint,
    data={
        "creation_id": container_id,
        "access_token": self.token,
    },
) as pub_resp:
    pub_data = await pub_resp.json()

if "id" in pub_data:
    logger.info("Published to Instagram: %s", title[:70])
    return True

logger.warning("IG media_publish failed: %s", pub_data)
return False
except Exception as exc:
logger.warning("Instagram publish error for '%s': %s", title[:70], exc)
return False
