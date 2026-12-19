"""
Video Page Check

آزمایش دستی (روی GitHub): یک صفحه (یا چند صفحه) را باز می‌کند و می‌گوید
ویدئویش از سرور GitHub پیدا می‌شود یا نه.

برای هر آدرس:
- کد HTTP (DNS/مسدود/captcha)، عنوان صفحه
- نتیجه‌ی همان media_extractor ربات (ویدئو، نوع، embed، عکس)
- آدرس mp4/m3u8 داخل متن صفحه
- ffprobe روی آدرس‌های پیداشده (مدت و ابعاد)
- اگر صفحه فهرست بود: لینک‌های «خلاصه/ویدیو» و دنبال‌کردن چند تای اول

متغیر محیطی VIDEO_URLS: آدرس‌ها، با فاصله یا خط جدید.
"""

import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.fetchers.media_extractor import extract_page_media  # noqa: E402

# آدرس‌های پیش‌فرض (وقتی فیلد خالی باشد): سایت فوتبال ۳۶۰، دو صفحه‌ی «خلاصه
# بازی» تابناک (بخش سوت)، و بخش «خلاصه بازی» دیجی‌کالا مگ
DEFAULT_URLS = (
    "https://www.digikala.com/mag/video/manchester-city-vs-chelsea-highlight-1405-09-21/ "
    "https://www.digikala.com/mag/video/real-madrid-vs-osasuna-highlight-1405-09-22/ "
    "https://www.digikala.com/mag/video/real-zaragoza-vs-barcelona-highlight-1405-09-24/ "
    "https://www.tabnak.ir/fa/news/1385425/%D8%AE%D9%84%D8%A7%D8%B5%D9%87-%D8%A8%D8%A7%D8%B2%DB%8C-%D9%81%D8%B1%D8%A7%D9%86%D8%B3%D9%87-4-%D8%A7%D9%86%DA%AF%D9%84%DB%8C%D8%B3-6"
)
URLS = [u for u in re.split(r"\s+", os.getenv("VIDEO_URLS", "").strip() or DEFAULT_URLS) if u]
MAX_FOLLOW = 2

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
KEYWORDS = ("خلاصه", "ویدیو", "ویدئو", "video", "highlight")

MEDIA_RE = re.compile(
    r"""https?:(?:\\?/|\\u002[Ff]){2}(?:[^\s"'<>\\]|\\/|\\u002[Ff]|\\u0026)+?\.(?:m3u8|mp4)(?:\?(?:[^\s"'<>\\]|\\/|\\u0026)*)?""",
    re.IGNORECASE,
)
ANCHOR_RE = re.compile(r"""<a\b[^>]*href=["']([^"']+)["'][^>]*>(.*?)</a>""", re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")

FEED_URLS = [
    u
    for u in re.split(
        r"\s+",
        os.getenv(
            "FEED_URLS",
            "https://www.digikala.com/mag/category/video/highlights/feed/ "
            "https://www.digikala.com/mag/feed/",
        ).strip(),
    )
    if u
]

results = []


def fetch(url, timeout=25):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
            "Accept-Language": "fa-IR,fa;q=0.9,en;q=0.8",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return (
                response.status,
                response.geturl(),
                response.read(3_000_000).decode("utf-8", "ignore"),
                "",
            )

    except urllib.error.HTTPError as exc:
        try:
            body = exc.read(1200).decode("utf-8", "ignore")
        except Exception:
            body = ""

        return exc.code, url, body, f"HTTP {exc.code}"

    except Exception as exc:
        return 0, url, "", f"{type(exc).__name__}: {exc}"


def flat(text, limit=140):
    return re.sub(r"\s+", " ", text or "").strip()[:limit]


def clean(url):
    return (
        url.replace("\\/", "/").replace("\\u002F", "/").replace("\\u002f", "/")
        .replace("\\u0026", "&").rstrip("\\),;]}")
    )


def ffprobe(url, referer):
    command = [
        "ffprobe", "-v", "error", "-user_agent", USER_AGENT,
        "-headers", f"Referer: {referer}\r\n",
        "-show_entries", "format=duration:stream=width,height", "-of", "default=nw=1", url,
    ]

    try:
        out = subprocess.run(command, capture_output=True, text=True, timeout=45)
    except FileNotFoundError:
        return None, "ffprobe is not installed"
    except subprocess.TimeoutExpired:
        return None, "ffprobe timed out (45s)"

    info = dict(line.split("=", 1) for line in out.stdout.splitlines() if "=" in line)

    if out.returncode != 0 or "width" not in info:
        return None, (out.stderr.strip().splitlines() or ["no output"])[-1][:140]

    try:
        return float(info.get("duration", "")), f"{info.get('width')}x{info.get('height')}"
    except ValueError:
        return None, f"no duration (live stream?) {info.get('width')}x{info.get('height')}"


def list_links(html, base):
    """لینک‌های هم‌دامنه با کلمه‌ی «خلاصه/ویدیو»، بدون تکرار."""

    host = urlparse(base).netloc
    seen, links = set(), []

    for href, inner in ANCHOR_RE.findall(html or ""):
        title = flat(TAG_RE.sub(" ", inner), 90)
        target = urljoin(base, href)

        if len(title) < 6 or target in seen or urlparse(target).netloc != host:
            continue

        path = urlparse(target).path
        same_page = target.rstrip("/") == base.rstrip("/")

        # لینک‌های خود صفحه، فیلتر و مرتب‌سازی (?sort_by=...) و دسته‌بندی، «ویدئو» نیستند
        if same_page or "?" in target or "/category/" in path or "/tag/" in path:
            continue

        if any(k in (title + " " + target).lower() for k in KEYWORDS):
            seen.add(target)
            links.append((title, target))

    def score(item):
        title, target = item
        path = urlparse(target).path.lower()
        return -(2 * ("/video/" in path or "highlight" in path) + 2 * title.startswith("خلاصه بازی") + ("خلاصه" in title))

    links.sort(key=score)
    return links


def check(url, depth=0):
    pad = "  " * depth
    print(f"\n{pad}{'=' * 56}\n{pad}URL {url}")

    status, final, html, error = fetch(urllib.parse.quote(url, safe=":/?&=%#@+,;~!*'()[]$"))
    blocked = status in (401, 403, 429) or "captcha" in html.lower()[:6000] or "just a moment" in html.lower()[:3000]
    print(f"{pad}[{status or 'ERR'}] {error or 'ok'} | {len(html)} chars" + (f" | redirected to {final}" if final != url else ""))

    row = {"url": url, "status": status, "video": False, "ffprobe_ok": False, "blocked": blocked, "links": 0}
    results.append(row)

    if status != 200:
        if html:
            print(f"{pad}body: {flat(html)}")
        return

    title = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    print(f"{pad}title: {flat(title.group(1), 90) if title else '-'}" + ("   [captcha/blocked page?]" if blocked else ""))

    video, vtype, image, embed = extract_page_media(html, final)
    print(f"{pad}media_extractor -> video={video or '-'}")
    print(f"{pad}                   type={vtype or '-'} | embed={embed or '-'} | image={'yes' if image else 'no'}")
    print(f"{pad}og:video={'og:video' in html} | VideoObject={'VideoObject' in html} | <video> tags={html.lower().count('<video')}")

    candidates = [video] if video else []
    candidates += [clean(m) for m in MEDIA_RE.findall(html) if clean(m) not in candidates]
    print(f"{pad}media URLs found in the page: {len(candidates)}")

    for media in candidates[:3]:
        duration, note = ffprobe(media, f"{urlparse(final).scheme}://{urlparse(final).netloc}/")
        kind = "m3u8" if ".m3u8" in media.lower() else "mp4"
        print(f"{pad}  [{kind}] {media[:130]}")
        print(f"{pad}        ffprobe: {'OK %.0fs %s' % (duration, note) if duration else 'FAILED - ' + note}")

        if duration:
            row["ffprobe_ok"] = True

    row["video"] = bool(candidates)

    # فید RSS معرفی‌شده‌ی خود سایت (برای افزودن به منابع ربات)
    for feed in re.findall(
        r"""<link[^>]+type=["']application/(?:rss|atom)\+xml["'][^>]*>""", html, re.I
    )[:3]:
        href = re.search(r"""href=["']([^"']+)["']""", feed)

        if href:
            print(f"{pad}RSS feed: {urljoin(final, href.group(1))}")

    links = list_links(html, final)
    row["links"] = len(links)

    if depth == 0 and not candidates and links:
        print(f"{pad}no video on this page, but {len(links)} 'highlight/video' links; first ones:")

        for text, target in links[:6]:
            print(f"{pad}   - {text} | {target[:100]}")

        for text, target in links[:MAX_FOLLOW]:
            check(target, depth + 1)


def probe_feeds():
    """آدرس‌های فید (مثلاً دسته‌ی «خلاصه بازی» دیجی‌کالا) واقعاً کار می‌کنند؟"""

    print("\n" + "=" * 60 + "\nتست فیدها\n")

    for url in FEED_URLS:
        status, final, text, error = fetch(urllib.parse.quote(url, safe=":/?&=%#@+,;~!*'()[]$"))
        items = re.findall(r"<item\b.*?</item>", text or "", re.S | re.I)
        titles = []

        for block in items:
            t = re.search(r"<title[^>]*>(.*?)</title>", block, re.S | re.I)
            l = re.search(r"<link[^>]*>(?:<!\[CDATA\[)?\s*(https?://[^<\s\]]+)", block, re.S | re.I)
            titles.append((
                re.sub(r"<!\[CDATA\[|\]\]>", "", t.group(1)).strip() if t else "",
                l.group(1) if l else "",
            ))

        highlights = [x for x in titles if "خلاصه بازی" in x[0]]
        print(f"FEED | {url} | status={status or 'ERR'} | items={len(titles)} | highlight_items={len(highlights)}" + (f" | {error}" if error else ""))

        for title, link in (highlights or titles)[:5]:
            print(f"        {flat(title, 80)} | {link[:100]}")


def scan_highlights():
    """خبرهای «خلاصه بازی» در فیدهای فارسی خودِ ربات: کدام منبع الان دارد؟"""

    try:
        from app.prices import articles
        from config.sources import load_sources

        found = articles.find_highlight_articles(load_sources())
    except Exception as exc:
        print(f"\n(highlight scan skipped: {type(exc).__name__}: {exc})")
        return []

    print("\n" + "=" * 60 + f"\nخبرهای «خلاصه بازی» در فیدهای فارسی تو: {len(found)}\n")

    for source, title, link in found[:30]:
        print(f"HIGHLIGHT | {source} | {title[:80]} | {link[:100]}")

    return found


def check_highlight_articles(found, limit: int = 8):
    """در هر خبر «خلاصه بازی» ویدئو هست؟ مدتش چقدر است؟"""

    print("\n" + "=" * 60 + "\nویدئو داخل خبرهای «خلاصه بازی»\n")

    for source, title, link in found[:limit]:
        status, final, html, error = fetch(urllib.parse.quote(link, safe=":/?&=%#@+,;~!*'()[]$"))
        video = ""
        duration_text = "-"

        if status == 200:
            video = extract_page_media(html, final)[0]

            if video:
                duration, note = ffprobe(video, f"{urlparse(final).scheme}://{urlparse(final).netloc}/")
                duration_text = f"{duration:.0f}s {note}" if duration else f"unreadable ({note[:40]})"

        print(f"HLVIDEO | {source} | {flat(title, 55)} | status={status or 'ERR'} | video={video[:90] or 'none'} | {duration_text}")


def main():
    print(f"Video page check | {len(URLS)} URL(s) from GitHub")

    for url in URLS:
        check(url)

    if os.getenv("SCAN_HIGHLIGHTS", "1") != "0":
        probe_feeds()
        found = scan_highlights()
        check_highlight_articles(found)

    print("\n" + "=" * 60)

    for row in results:
        short = urlparse(row["url"]).netloc + urlparse(row["url"]).path[:40]
        print(
            f"RESULT | {short} | status={row['status'] or 'ERR'} | video_url_found={row['video']} "
            f"| ffprobe_ok={row['ffprobe_ok']} | blocked_or_captcha={row['blocked']} | links={row['links']}"
        )


if __name__ == "__main__":
    main()
