"""
Highlights Fetcher

خلاصه‌ی بازی‌های مهم با ویدئو.

هر منبع (source_type="highlights") یک صفحه‌ی فارسی است (صفحه‌ی اول یا فهرست
ویدئو). این کلاس:
1. لینک‌های «خلاصه بازی ...» را پیدا می‌کند،
2. فقط بازی‌هایی را نگه می‌دارد که دست‌کم یک تیمشان پرطرفدار است
   (فهرست app/highlights/teams.py: تیم‌های اروپایی، تیم‌های رونالدو و مسی،
   استقلال، پرسپولیس، سپاهان، تراکتور)،
3. صفحه‌ی خبر را باز می‌کند و ویدئوی مستقیم (mp4 یا m3u8) را با همان
   media_extractor ربات می‌گیرد؛ خبر بدون ویدئو رد می‌شود،
4. پست آماده می‌سازد (بدون Gemini). عنوان داخلی «خلاصه بازی A B» (نام‌های
   استاندارد، به ترتیب الفبا) است تا یک بازی از چند سایت یک‌بار منتشر شود.
"""

import html as html_lib
import re
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple
from urllib.parse import urljoin, urlparse

from app.fetchers.base_fetcher import BaseFetcher
from app.fetchers.media_extractor import extract_page_media
from app.highlights.build import build_post_text
from app.highlights.teams import find_teams, norm
from app.highlights.titles import has_keyword, parse_title
from app.models.raw_news import RawNews
from app.utils.logger import logger

MAX_PAGES_PER_FETCH = 8
MAX_ITEMS_PER_FETCH = 4
MAX_AGE_HOURS = 30

TEHRAN = timezone(timedelta(hours=3, minutes=30))

DISPLAY_NAMES = {
    "mashreghnews": "مشرق‌نیوز",
    "sharghdaily": "شرق",
    "fararu": "فرارو",
    "digikala": "دیجی‌کالا مگ",
    "jahannews": "جهان‌نیوز",
    "parsine": "پارسینه",
    "etemadonline": "اعتماد آنلاین",
    "imna": "ایمنا",
}

_ANCHOR = re.compile(
    r"""<a\b([^>]*?)href=["']([^"']+)["']([^>]*)>(.*?)</a>""", re.S | re.I
)
_TAG = re.compile(r"<[^>]+>")
_TITLE_ATTR = re.compile(r"""title=["']([^"']+)["']""", re.I)
_PUBLISHED = (
    re.compile(r"""property=["']article:published_time["'][^>]*content=["']([^"']+)""", re.I),
    re.compile(r"""content=["']([^"']+)["'][^>]*property=["']article:published_time["']""", re.I),
    re.compile(r'"datePublished"\s*:\s*"([^"]+)"', re.I),
    re.compile(r"""<time[^>]+datetime=["']([^"']+)["']""", re.I),
)


def display_name(url: str, fallback: str) -> str:
    host = urlparse(url).netloc.lower()

    for key, name in DISPLAY_NAMES.items():
        if key in host:
            return name

    return fallback


def find_highlight_links(page: str, base_url: str) -> List[Tuple[str, str]]:
    """[(عنوان، لینک)] خبرهای خلاصه‌ی بازی همین سایت؛ بدون تکرار."""

    host = urlparse(base_url).netloc.lower().removeprefix("www.")
    seen, found = set(), []

    for before, href, after, inner in _ANCHOR.findall(page or ""):
        title = html_lib.unescape(_TAG.sub(" ", inner))
        title = re.sub(r"\s+", " ", title).strip()

        if len(title) < 8:
            match = _TITLE_ATTR.search(before + " " + after)
            title = html_lib.unescape(match.group(1)).strip() if match else title

        if not has_keyword(title):
            continue

        link = urljoin(base_url, html_lib.unescape(href))
        parsed = urlparse(link)

        if parsed.netloc.lower().removeprefix("www.") != host:
            continue

        if "?" in link or "/tag/" in parsed.path or "/category/" in parsed.path or link in seen:
            continue

        seen.add(link)
        found.append((title, link))

    return found


def extract_published(page: str) -> Optional[datetime]:
    for pattern in _PUBLISHED:
        match = pattern.search(page or "")

        if not match:
            continue

        try:
            value = datetime.fromisoformat(match.group(1).strip().replace("Z", "+00:00"))
        except ValueError:
            continue

        return value if value.tzinfo else value.replace(tzinfo=TEHRAN)

    return None


class HighlightsFetcher(BaseFetcher):
    """منبع‌های source_type = highlights."""

    async def fetch(self) -> List[RawNews]:
        url = getattr(self.source, "url", "")

        if not url:
            return []

        page = await self.http.get(url)

        if not page:
            logger.warning("HIGHLIGHTS_FETCH_EMPTY | source=%s", self.source.name)
            return []

        links = find_highlight_links(page, url)
        logger.info("HIGHLIGHTS_LINKS | source=%s | links=%d", self.source.name, len(links))

        items: List[RawNews] = []
        seen_matches = set()
        pages_opened = 0

        for title, link in links:
            if len(items) >= MAX_ITEMS_PER_FETCH or pages_opened >= MAX_PAGES_PER_FETCH:
                break

            info = parse_title(title)

            if not info:
                continue

            teams_a, teams_b = find_teams(info["a"]), find_teams(info["b"])
            known = teams_a + teams_b

            # فقط بازی تیم‌های پرطرفدار
            if not known:
                continue

            name_a = teams_a[0] if teams_a else info["a"]
            name_b = teams_b[0] if teams_b else info["b"]
            key = tuple(sorted((name_a, name_b)))

            if key in seen_matches:
                continue

            seen_matches.add(key)
            pages_opened += 1

            article = await self.http.get(link)

            if not article:
                continue

            video, video_type, image, _ = extract_page_media(article, link)

            if not video:
                logger.info("HIGHLIGHT_NO_VIDEO | source=%s | %s", self.source.name, title[:60])
                continue

            published = extract_published(article)

            if published and datetime.now(timezone.utc) - published > timedelta(hours=MAX_AGE_HOURS):
                logger.info("HIGHLIGHT_TOO_OLD | source=%s | %s | %s", self.source.name, title[:50], published.isoformat())
                continue

            items.append(self._build(info, name_a, name_b, known, key, link, video, video_type, image, published))

        logger.info("HIGHLIGHTS_PARSED | source=%s | posts=%d | pages_opened=%d", self.source.name, len(items), pages_opened)
        return items

    def _build(self, info, name_a, name_b, known, key, link, video, video_type, image, published) -> RawNews:
        source_name = display_name(link, self.source.name)
        priority = int(getattr(self.source, "priority", 70) or 70)

        news = RawNews(
            source_id=self.source.id,
            source=self.source.name,
            # عنوان داخلی یکسان بین سایت‌ها ← مشکل تکرار ندارد
            title=f"خلاصه بازی {key[0]} {key[1]}",
            content="",
            summary="",
            url=link,
            image_url=image or "",
            video_url=video,
            video_content_type=video_type or "video/mp4",
            published_at=published or datetime.now(timezone.utc),
            language="fa",
            country=getattr(self.source, "country", "") or "",
            category="sport",
            related_urls=[],
            raw_data={
                "kind": "highlight",
                "teams": list(key),
                "score": [info["sa"], info["sb"]],
                "video_url": video,
                "post_url": link,
            },
        )

        news.prebuilt_text = build_post_text(
            name_a, name_b, info["sa"], info["sb"], info["competition"], source_name, known,
        )
        news.sport = "football"
        news.source_category_hint = list(getattr(self.source, "categories", []) or ["sport", "football"])
        news.timely = True
        news.timely_key = (2, -priority, 0)
        news.match_phase = "highlight"
        news.skip_story_repeat = True
        return news
