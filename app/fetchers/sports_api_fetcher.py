"""
Sports Fetcher (ESPN)

نتیجه‌ی بازی‌های تمام‌شده‌ی لیگ‌های دنبال‌شده را با جزئیات می‌گیرد:
گلزنان، پاس گل، کارت‌ها، ترکیب، آمار و داور.

- هر ~۲۰ دقیقه و فقط در ساعت‌های فعال بازی‌ها لیگ‌ها را چک می‌کنیم؛
- گلزنان و کارت‌ها از خود لیست بازی‌ها می‌آیند، و برای هر بازی
  «تازه‌تمام‌شده» یک درخواست گزارش کامل (ترکیب، آمار، داور) می‌زنیم؛
- نتیجه‌ی بازی‌های پیداشده در حافظه می‌ماند و هر چرخه دوباره به
  pipeline داده می‌شود. تکراری‌ها را DuplicateChecker حذف می‌کند و اگر
  ترجمه‌ی AI شکست بخورد، همان بازی چرخه‌ی بعد دوباره امتحان می‌شود.
"""

import copy
import re
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

from app.fetchers.base_fetcher import BaseFetcher
from app.models.raw_news import RawNews
from app.services.sports_api_client import EspnClient, FOLLOWED_LEAGUES, STATS
from app.utils.logger import logger

POLL_INTERVAL_SECONDS = 20 * 60
ACTIVE_HOURS_UTC = set(range(10, 24)) | {0, 1}
CACHE_TTL_SECONDS = 24 * 3600

# بازی‌ای که بیشتر از این از شروعش گذشته باشد دیگر خبر نیست
MAX_MATCH_AGE_SECONDS = 36 * 3600
TEHRAN_TZ = timezone(timedelta(hours=3, minutes=30))

# اگر True شود، بازیکنان ذخیره هم در پست می‌آیند (پست خیلی بلند می‌شود)
INCLUDE_SUBSTITUTES = False

# ترکیب اصلی در یک پست جدا «قبل از بازی» می‌آید؛ پس در پست نتیجه تکرار
# نمی‌شود. (اگر True شود، پست نتیجه ترکیب را هم دارد.)
INCLUDE_LINEUP_IN_RESULT = False

# لیگ‌هایی که اصلاً دنبال نمی‌شوند. (فعلاً خالی است: لیگ‌های بزرگ اروپا،
# قهرمانان، اروپا، کنفرانس و عربستان همه دنبال می‌شوند. برای کنارگذاشتن یکی،
# slug آن را اینجا بنویس، مثلاً {"uefa.europa.conf"}.)
SKIP_LEAGUE_SLUGS = set()

# تیم‌های پرطرفدار هر لیگ. فقط بازی‌هایی منتشر می‌شود (ترکیب، نتیجه و ویدئوی
# خلاصه) که «دست‌کم یکی از دو تیم» در این فهرست باشد؛ چه در لیگ خودشان،
# چه در لیگ قهرمانان، لیگ اروپا یا کنفرانس. برای کم یا زیادکردن یک تیم
# فقط همین فهرست را عوض کن.
#
# هر اسم با «کلمه‌ی کامل» و بدون حساسیت به حروف بزرگ/کوچک و علامت‌های
# لاتین (é، ó ...) در اسم ESPN جست‌وجو می‌شود؛ مثلاً "lille" در "Lille OSC"
# پیدا می‌شود ولی "sporting cp" در "Sporting Braga" نه.
POPULAR_TEAMS_BY_LEAGUE = {
    "انگلیس": (
        "manchester united", "chelsea", "arsenal", "liverpool",
        "manchester city", "tottenham",
    ),
    "ایتالیا": (
        "ac milan", "inter milan", "internazionale", "roma", "juventus",
        "napoli", "lazio",
    ),
    "فرانسه": ("paris saint-germain", "lille", "monaco"),
    "آلمان": ("bayern", "leverkusen", "dortmund", "leipzig"),
    "اسپانیا": (
        "barcelona", "real madrid", "atletico madrid", "valencia",
        "real betis",
    ),
    "پرتغال": ("sporting cp", "sporting lisbon", "porto"),
}

POPULAR_TEAMS = tuple(
    name for names in POPULAR_TEAMS_BY_LEAGUE.values() for name in names
)

# ویدئوی خلاصه‌ی ESPN بلندتر از این (ثانیه) به پست اضافه نمی‌شود. باید با
# video_watermark.MAX_DURATION_SECONDS (فعلاً ۱۸۰) هم‌سقف باشد؛ وگرنه ربات
# فایل را دانلود می‌کند و بعد رد می‌کند. با بالا بردن آن (و فشرده‌سازی
# برای سقف ۴۹ مگابایت تلگرام) این هم بالا برود.
HIGHLIGHT_MAX_SECONDS = 180

# پست «نتیجه» فقط تا این‌قدر بعد از شروع بازی منتشر می‌شود (بازی حدود ۲
# ساعت طول می‌کشد؛ نتیجه‌ی بیش از ~۷ ساعت بعد از پایان دیگر خبر نیست). بازی‌های
# قدیمی‌تر فقط برای حافظه‌ی ۳۶ ساعته نگه داشته می‌شوند و پست نمی‌شوند. با این
# سقف، بعد از ری‌استارت یا وقفه، انبوه نتیجه‌های قدیمی یک‌جا منتشر نمی‌شود.
RESULT_MAX_AGE_SECONDS = 9 * 3600

# ESPN ترکیب اصلی را حدود یک ساعت قبل از شروع در گزارش بازی می‌گذارد.
# بازی‌ای را بررسی می‌کنیم که کمتر از این مدت تا شروعش مانده...
LINEUP_WINDOW_SECONDS = 95 * 60
# ... یا حداکثر این‌قدر از شروعش گذشته (پست ترکیب بعد از آن بی‌ارزش است)
LINEUP_LATE_SECONDS = 10 * 60
# هر تیم حداقل این‌قدر بازیکن اصلی داشته باشد تا «ترکیب اعلام‌شده» حساب شود
MIN_STARTERS = 9
# پست ترکیب بعد از این مدت از شروع بازی دیگر ارسال نمی‌شود
LINEUP_EXPIRY_AFTER_KICKOFF_SECONDS = 2 * 3600

# (اسم آمار در ESPN, برچسب فارسی)
STAT_LABELS = [
    ("possessionPct", "مالکیت توپ"),
    ("totalShots", "شوت"),
    ("shotsOnTarget", "شوت در چارچوب"),
    ("wonCorners", "کرنر"),
    ("foulsCommitted", "خطا"),
]

_ASSIST_RE = re.compile(r"Assisted by ([^.]+?)(?: with | following | after |\.|$)")

# حافظه‌ی مشترک بین چرخه‌ها (هر چرخه یک نمونه‌ی جدید fetcher ساخته می‌شود)
_cache: Dict[str, dict] = {}
_last_poll_at: Optional[float] = None
_shape_logged = False
_last_poll_summary: Optional[str] = None


def _to_int(value) -> Optional[int]:
    if isinstance(value, dict):
        value = value.get("displayValue", value.get("value"))
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _name_of(athlete: Optional[dict]) -> Optional[str]:
    athlete = athlete or {}
    return athlete.get("displayName") or athlete.get("fullName") or athlete.get("shortName")


# پست‌هایی که ESPN تاکنون برای بازیکنان داده (فقط برای لاگ؛ تا اگر کدی
# ناشناخته بود ببینیم و در match_post.position_group اضافه کنیم)
_seen_positions: set = set()
_videos_logged = False


def _video_urls(obj, found=None, depth=0):
    """آدرس‌های mp4 و m3u8 داخل یک dict تودرتو؛ mp4 و کیفیت HD اول."""

    found = [] if found is None else found

    if depth > 6:
        return found

    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(value, str) and value.startswith("http"):
                path = value.split("?")[0].lower()

                if path.endswith((".mp4", ".m3u8")) and value not in found:
                    found.append(value)

            elif isinstance(value, (dict, list)):
                _video_urls(value, found, depth + 1)

    elif isinstance(obj, list):
        for item in obj[:20]:
            _video_urls(item, found, depth + 1)

    if depth == 0:
        found.sort(
            key=lambda u: (
                u.split("?")[0].lower().endswith(".m3u8"),
                "hd" not in u.lower(),
            )
        )

    return found


def _plain(text: str) -> str:
    """حروف کوچک، بدون علامت‌های لاتین (Atlético ← atletico)."""

    text = unicodedata.normalize("NFKD", str(text or "").lower())
    return "".join(c for c in text if not unicodedata.combining(c))


_POPULAR_RES = [
    re.compile(r"\b" + re.escape(_plain(name)) + r"\b") for name in POPULAR_TEAMS
]


def _is_popular_team(name: str) -> bool:
    plain = _plain(name)
    return any(pattern.search(plain) for pattern in _POPULAR_RES)


def _is_popular_match(data: dict) -> bool:
    """بازی‌ای که دست‌کم یکی از دو تیمش پرطرفدار است."""

    return _is_popular_team(data.get("home", "")) or _is_popular_team(
        data.get("away", "")
    )


class SportsApiFetcher(BaseFetcher):

    def __init__(self, source):
        super().__init__(source)
        self.client = EspnClient()

    async def fetch(self) -> List[RawNews]:

        await self._maybe_poll()
        self._prune()

        logger.info(
            f"EspnFetcher: cached={len(_cache)} | last poll: "
            f"{_last_poll_summary or 'not run yet (outside 10:00-01:59 UTC, or waiting)'}"
            + (
                f" | positions seen: {sorted(_seen_positions)}"
                if _seen_positions
                else ""
            )
        )

        now = time.time()

        return [
            self._make_news(data)
            for data in _cache.values()
            if data.get("kind") == "lineup"
            or now - data.get("kickoff_ts", data["found_at"])
            <= RESULT_MAX_AGE_SECONDS
        ]

    # ------------------------------------------------------------------
    # دریافت
    # ------------------------------------------------------------------

    async def _maybe_poll(self) -> None:
        global _last_poll_at, _last_poll_summary

        now = datetime.now(timezone.utc)

        if now.hour not in ACTIVE_HOURS_UTC:
            return

        if (
            _last_poll_at is not None
            and time.monotonic() - _last_poll_at < POLL_INTERVAL_SECONDS
        ):
            return

        _last_poll_at = time.monotonic()

        # فقط بازی‌های «تمام‌شده» را می‌خواهیم. در ساعت‌های میان‌هفته‌ی
        # روز امروز هنوز بازی‌ای تمام نشده، و بعد از هر ری‌استارت ربات
        # حافظه خالی است؛ پس همیشه دیروز را هم می‌گیریم (سن بازی با
        # MAX_MATCH_AGE_SECONDS محدود می‌شود).
        dates = [
            now.strftime("%Y%m%d"),
            (now - timedelta(days=1)).strftime("%Y%m%d"),
        ]

        before = dict(STATS)
        total_events = total_finished = new_matches = new_lineups = skipped = 0

        for slug, league_name in FOLLOWED_LEAGUES.items():

            if slug in SKIP_LEAGUE_SLUGS:
                continue

            for date in dates:

                events = await self.client.get_scoreboard(slug, date)

                total_events += len(events)
                finished = 0

                for event in events:

                    data = self._extract(event, league_name)

                    if not data:
                        # بازی هنوز تمام نشده: شاید ترکیب اصلی اعلام شده
                        if await self._maybe_lineup(slug, league_name, event):
                            new_lineups += 1
                        continue

                    finished += 1

                    # فقط بازی تیم‌های پرطرفدار؛ بقیه حتی summary نمی‌گیرند
                    # (درخواست کمتر، سرعت بیشتر)
                    if not _is_popular_match(data):
                        skipped += 1
                        continue

                    age = time.time() - data.get("kickoff_ts", data["found_at"])

                    if age > MAX_MATCH_AGE_SECONDS:
                        continue

                    if data["key"] in _cache:
                        continue

                    summary = await self.client.get_summary(slug, data["event_id"])

                    if summary:
                        self._log_shape_once(summary)
                        self._apply_summary(data, summary)

                    _cache[data["key"]] = data
                    new_matches += 1

                total_finished += finished

                logger.info(
                    f"EspnFetcher: {league_name} {date} -> {len(events)} بازی، "
                    f"{finished} تمام‌شده"
                )

        requests = {
            key: value - before.get(key, 0)
            for key, value in STATS.items()
            if value - before.get(key, 0)
        }

        _last_poll_summary = (
            f"events={total_events}, finished={total_finished}, "
            f"new={new_matches}, lineups={new_lineups}, "
            f"not_popular={skipped}, requests={requests}"
        )

        logger.info(f"EspnFetcher: poll done | {_last_poll_summary} | cached={len(_cache)}")

    async def _maybe_lineup(self, slug: str, league_name: str, event: dict) -> bool:
        """
        اگر بازی نزدیک است و ترکیب اصلی دو تیم اعلام شده، یک «پست ترکیب»
        می‌سازد. True یعنی پست جدید ساخته شد.
        """

        base = self._extract_upcoming(event, league_name)

        if not base or not _is_popular_match(base):
            return False

        key = f"lineup:{league_name}:{base['event_id']}"

        if key in _cache or f"{league_name}:{base['event_id']}" in _cache:
            return False

        until_kickoff = base["kickoff_ts"] - time.time()

        if not (-LINEUP_LATE_SECONDS <= until_kickoff <= LINEUP_WINDOW_SECONDS):
            return False

        summary = await self.client.get_summary(slug, base["event_id"])

        if not summary:
            return False

        self._log_shape_once(summary)

        for part in (self._apply_info, self._apply_rosters):
            try:
                part(base, summary)
            except Exception as e:
                logger.warning(f"EspnFetcher: بخش {part.__name__} ناموفق -> {e}")

        lineup = base.get("lineup") or {}

        ready = all(
            len((lineup.get(side) or {}).get("starting") or []) >= MIN_STARTERS
            for side in ("home", "away")
        )

        if not ready:
            return False

        base["key"] = key
        base["kind"] = "lineup"
        _cache[key] = base

        logger.info(
            f"EspnFetcher: ترکیب اصلی اعلام شد -> {base['home']} - {base['away']}"
        )

        return True

    @staticmethod
    def _extract_upcoming(event: dict, league_name: str) -> Optional[dict]:
        """بازی‌ای که هنوز شروع نشده (یا تازه شروع شده)."""

        competitions = event.get("competitions") or []
        comp = competitions[0] if competitions else {}

        status = (comp.get("status") or event.get("status") or {}).get("type") or {}

        if status.get("completed") or status.get("state") not in ("pre", "in"):
            return None

        competitors = comp.get("competitors") or []
        home = next((c for c in competitors if c.get("homeAway") == "home"), None)
        away = next((c for c in competitors if c.get("homeAway") == "away"), None)

        if not home or not away:
            return None

        home_name = (home.get("team") or {}).get("displayName")
        away_name = (away.get("team") or {}).get("displayName")

        if not home_name or not away_name:
            return None

        kickoff_ts = match_date = match_time = None
        raw_date = event.get("date") or comp.get("date")

        if raw_date:
            try:
                dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                kickoff_ts = dt.timestamp()
                dt = dt.astimezone(TEHRAN_TZ)
                match_date = dt.strftime("%Y-%m-%d")
                match_time = dt.strftime("%H:%M")
            except ValueError:
                pass

        if kickoff_ts is None:
            return None

        notes = comp.get("notes") or []

        return {
            "event_id": str(event.get("id", "")),
            "found_at": time.time(),
            "kickoff_ts": kickoff_ts,
            "home": home_name,
            "away": away_name,
            "home_id": str((home.get("team") or {}).get("id", "")),
            "away_id": str((away.get("team") or {}).get("id", "")),
            "league": league_name,
            "stage": (notes[0].get("headline") if notes else None) or None,
            "stadium": (comp.get("venue") or {}).get("fullName"),
            "referee": None,
            "match_date": match_date,
            "match_time": match_time,
            "lineup": None,
            "coach": None,
        }

    @staticmethod
    def _prune() -> None:
        now = time.time()
        cutoff = now - MAX_MATCH_AGE_SECONDS

        for key, data in list(_cache.items()):
            kickoff = data.get("kickoff_ts", data["found_at"])

            if kickoff < cutoff:
                del _cache[key]

            elif data.get("kind") == "lineup":
                # پست ترکیب وقتی دیگر ارزش دارد که بازی شروع نشده باشد
                result_key = f"{data['league']}:{data['event_id']}"

                if (
                    result_key in _cache
                    or now > kickoff + LINEUP_EXPIRY_AFTER_KICKOFF_SECONDS
                ):
                    del _cache[key]

    @staticmethod
    def _log_shape_once(summary: dict) -> None:
        """
        اولین بار ساختار واقعی پاسخ را در لاگ می‌نویسیم، تا اگر ESPN
        ساختار را فرق داده باشد، بتوانیم نگاشت را دقیق اصلاح کنیم.
        """
        global _shape_logged
        if _shape_logged:
            return
        _shape_logged = True

        try:
            rosters = summary.get("rosters") or []
            roster_keys = list(rosters[0].keys()) if rosters else []
            first_player = (
                list((rosters[0].get("roster") or [{}])[0].keys()) if rosters else []
            )
            teams = (summary.get("boxscore") or {}).get("teams") or []
            stat_names = [
                s.get("name") for s in (teams[0].get("statistics") or [])
            ][:20] if teams else []
            key_events = summary.get("keyEvents") or []
            sample_event = (key_events[0].get("text") or "")[:120] if key_events else ""

            logger.info(f"ESPN shape: summary keys = {list(summary.keys())}")
            logger.info(f"ESPN shape: roster keys = {roster_keys}, player keys = {first_player}")
            logger.info(f"ESPN shape: stat names = {stat_names}")
            logger.info(
                f"ESPN shape: keyEvents = {len(key_events)}, sample text = {sample_event!r}"
            )
        except Exception as e:
            logger.warning(f"ESPN shape log failed -> {e}")

    # ------------------------------------------------------------------
    # استخراج از لیست بازی‌ها
    # ------------------------------------------------------------------

    @staticmethod
    def _extract(event: dict, league_name: str) -> Optional[dict]:

        competitions = event.get("competitions") or []
        comp = competitions[0] if competitions else {}

        status = (comp.get("status") or event.get("status") or {}).get("type") or {}

        if not (status.get("completed") or status.get("state") == "post"):
            return None

        competitors = comp.get("competitors") or []
        home = next((c for c in competitors if c.get("homeAway") == "home"), None)
        away = next((c for c in competitors if c.get("homeAway") == "away"), None)

        if not home or not away:
            return None

        home_name = (home.get("team") or {}).get("displayName")
        away_name = (away.get("team") or {}).get("displayName")
        home_goals = _to_int(home.get("score"))
        away_goals = _to_int(away.get("score"))

        if not home_name or not away_name:
            return None
        if home_goals is None or away_goals is None:
            return None

        home_id = str((home.get("team") or {}).get("id", ""))
        away_id = str((away.get("team") or {}).get("id", ""))
        team_names = {home_id: home_name, away_id: away_name}

        title = f"{home_name} {home_goals}-{away_goals} {away_name}"
        result = f"{home_name} {home_goals} - {away_goals} {away_name}"

        status_name = (status.get("name") or "").upper()
        if "PEN" in status_name:
            pen_home = _to_int(home.get("shootoutScore"))
            pen_away = _to_int(away.get("shootoutScore"))
            if pen_home is not None and pen_away is not None:
                title += f" ({pen_home}-{pen_away} on penalties)"
                result += f" (پنالتی: {pen_home} - {pen_away})"
        elif "AET" in status_name or "EXTRA" in status_name:
            result += " (پس از وقت اضافه)"

        goals: List[str] = []
        yellow_cards: List[str] = []
        red_cards: List[str] = []

        for detail in comp.get("details") or []:

            if detail.get("shootout"):
                continue

            athletes = detail.get("athletesInvolved") or []
            player = _name_of(athletes[0]) if athletes else None
            player = player or "بازیکن نامشخص"
            minute = (detail.get("clock") or {}).get("displayValue") or ""
            team = team_names.get(str((detail.get("team") or {}).get("id", "")), "")

            if detail.get("scoringPlay"):
                if detail.get("ownGoal"):
                    goals.append(f"{player} ({minute}) (o.g.)")
                else:
                    tag = " (pen.)" if detail.get("penaltyKick") else ""
                    goals.append(f"{player} ({minute}){tag} - {team}")

            elif detail.get("redCard"):
                red_cards.append(f"{player} ({minute}) - {team}")

            elif detail.get("yellowCard"):
                yellow_cards.append(f"{player} ({minute}) - {team}")

        match_date = match_time = None
        kickoff_ts = None
        raw_date = event.get("date") or comp.get("date")
        if raw_date:
            try:
                dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                kickoff_ts = dt.timestamp()
                dt = dt.astimezone(TEHRAN_TZ)
                match_date = dt.strftime("%Y-%m-%d")
                match_time = dt.strftime("%H:%M")
            except ValueError:
                pass

        notes = comp.get("notes") or []
        stage = (notes[0].get("headline") if notes else None) or None

        event_id = str(event.get("id", ""))

        return {
            "key": f"{league_name}:{event_id}",
            "event_id": event_id,
            "found_at": time.time(),
            "kickoff_ts": kickoff_ts or time.time(),
            "home": home_name,
            "away": away_name,
            "home_id": home_id,
            "away_id": away_id,
            "home_goals": home_goals,
            "away_goals": away_goals,
            "title": title,
            "result": result,
            "league": league_name,
            "stage": stage,
            "stadium": (comp.get("venue") or {}).get("fullName"),
            "referee": None,
            "match_date": match_date,
            "match_time": match_time,
            "goals": goals,
            "assists": [],
            "yellow_cards": yellow_cards,
            "red_cards": red_cards,
            "lineup": None,
            "coach": None,
            "stats": [],
        }

    # ------------------------------------------------------------------
    # تکمیل با گزارش کامل بازی
    # ------------------------------------------------------------------

    @classmethod
    def _apply_summary(cls, data: dict, summary: dict) -> None:
        # هر بخش مستقل است؛ اگر یکی ساختار غیرمنتظره داشت، بقیه خراب نشوند
        for part in (
            cls._apply_info,
            cls._apply_rosters,
            cls._apply_stats,
            cls._apply_assists,
            cls._apply_videos,
        ):
            try:
                part(data, summary)
            except Exception as e:
                logger.warning(f"EspnFetcher: بخش {part.__name__} ناموفق -> {e}")

    @staticmethod
    def _apply_info(data: dict, summary: dict) -> None:
        info = summary.get("gameInfo") or {}

        officials = info.get("officials") or []
        for official in officials:
            position = ((official.get("position") or {}).get("displayName") or "").lower()
            if "referee" in position and "assistant" not in position and "var" not in position:
                data["referee"] = official.get("fullName") or official.get("displayName")
                break

        if not data["stadium"]:
            data["stadium"] = (info.get("venue") or {}).get("fullName")

    @staticmethod
    def _apply_rosters(data: dict, summary: dict) -> None:

        lineup: Dict[str, dict] = {}

        for roster in summary.get("rosters") or []:

            side = roster.get("homeAway")
            if side not in ("home", "away"):
                continue

            def place(entry: dict) -> int:
                try:
                    return int(entry.get("formationPlace"))
                except (TypeError, ValueError):
                    return 99

            players = roster.get("roster") or []
            starters = sorted(
                [p for p in players if p.get("starter")], key=place
            )

            def line(entry: dict) -> Optional[str]:
                athlete = entry.get("athlete") or {}
                name = _name_of(athlete)
                if not name:
                    return None
                jersey = entry.get("jersey") or athlete.get("jersey")
                return f"{jersey} {name}" if jersey else name

            def pos_of(entry: dict) -> str:
                position = entry.get("position") or {}
                return str(
                    position.get("abbreviation")
                    or position.get("name")
                    or position.get("displayName")
                    or ""
                ).strip()

            starting, positions = [], []

            for p in starters:
                text = line(p)

                if text:
                    starting.append(text)
                    positions.append(pos_of(p))
                    _seen_positions.add(positions[-1])

            substitutes: List[str] = []
            if INCLUDE_SUBSTITUTES:
                substitutes = [
                    l for l in (
                        line(p) for p in players if not p.get("starter")
                    ) if l
                ]

            team_name = (roster.get("team") or {}).get("displayName") or data[side]

            formation = roster.get("formation")
            if isinstance(formation, dict):
                formation = formation.get("summary") or formation.get("name")
            if formation:
                team_name = f"{team_name} ({formation})"

            if starting:
                lineup[side] = {
                    "name": team_name,
                    "starting": starting,
                    # پست هر بازیکن (G, CD-L, DM, AM-R, CF ...) هم‌ترازِ
                    # starting؛ ترکیب پست را از روی همین می‌چیند، نه از
                    # روی عددهای سیستم (۴-۲-۳-۱) که پست واقعی را نشان نمی‌دهد
                    "positions": positions,
                    "substitutes": substitutes,
                }

        if lineup:
            data["lineup"] = lineup

    @staticmethod
    def _apply_videos(data: dict, summary: dict) -> None:
        """
        ویدئوی «خلاصه‌ی بازی» (highlights) از کلید videos گزارش ESPN.

        ساختار دقیق را از روی لاگ نمی‌دانم؛ پس آدرس mp4/m3u8 را در هر
        عمقی پیدا می‌کنم. فقط ویدئویی که عنوانش «highlight» دارد برمی‌گردد
        (نه پیش‌بازی یا تحلیل)، تا ویدئوی اشتباه به پست نچسبد.
        """

        videos = summary.get("videos") or []

        if not isinstance(videos, list):
            return

        found = []

        for video in videos:
            if not isinstance(video, dict):
                continue

            urls = _video_urls(video)

            if not urls:
                continue

            headline = str(
                video.get("headline")
                or video.get("title")
                or video.get("description")
                or ""
            )

            try:
                duration = int(float(video.get("duration") or 0))
            except (TypeError, ValueError):
                duration = 0

            found.append(
                {"url": urls[0], "headline": headline, "duration": duration}
            )

        global _videos_logged

        if videos and not _videos_logged:
            _videos_logged = True
            first = videos[0] if isinstance(videos[0], dict) else {}
            logger.info(
                f"ESPN videos shape: count={len(videos)} | "
                f"first keys={list(first)[:14]} | "
                f"headlines={[str((v or {}).get('headline', ''))[:50] for v in videos[:4] if isinstance(v, dict)]} | "
                f"durations={[(v or {}).get('duration') for v in videos[:4] if isinstance(v, dict)]} | "
                f"urls found={[u.split('?')[0][-50:] for u in (found[0]['url'],)] if found else 'NONE'}"
            )

        data["videos_found"] = len(videos)

        highlights = [
            v for v in found
            if "highlight" in v["headline"].lower()
            and (not v["duration"] or v["duration"] <= HIGHLIGHT_MAX_SECONDS)
        ]

        if highlights:
            data["highlight_video"] = highlights[0]

    @staticmethod
    def _apply_stats(data: dict, summary: dict) -> None:

        by_side: Dict[str, Dict[str, str]] = {}

        for team in (summary.get("boxscore") or {}).get("teams") or []:

            team_id = str((team.get("team") or {}).get("id", ""))
            side = team.get("homeAway")
            if side not in ("home", "away"):
                side = "home" if team_id == data["home_id"] else (
                    "away" if team_id == data["away_id"] else None
                )
            if not side:
                continue

            by_side[side] = {
                s.get("name"): s.get("displayValue")
                for s in team.get("statistics") or []
            }

        home = by_side.get("home")
        away = by_side.get("away")

        if not home or not away:
            return

        lines = []

        for key, label in STAT_LABELS:

            home_value = home.get(key)
            away_value = away.get(key)

            if home_value in (None, "") and away_value in (None, ""):
                continue

            def fmt(value) -> str:
                if value in (None, ""):
                    return "0"
                value = str(value)
                if key == "possessionPct" and not value.endswith("%"):
                    value += "%"
                return value

            lines.append(f"{label}: {fmt(home_value)} - {fmt(away_value)}")

        data["stats"] = lines

    @staticmethod
    def _apply_assists(data: dict, summary: dict) -> None:
        """
        ESPN پاس‌دهنده را جدا نمی‌دهد؛ در متن رویداد گل می‌آید
        ("... Assisted by X."). از همان متن بیرون می‌کشیم.
        """

        for event in summary.get("keyEvents") or []:

            kind = ((event.get("type") or {}).get("text") or "").lower()
            if "goal" not in kind or "own" in kind:
                continue

            match = _ASSIST_RE.search(event.get("text") or "")
            if not match:
                continue

            minute = (event.get("clock") or {}).get("displayValue") or ""
            team = (event.get("team") or {}).get("displayName") or ""
            data["assists"].append(f"{match.group(1).strip()} ({minute}) - {team}")

    # ------------------------------------------------------------------
    # ساخت RawNews
    # ------------------------------------------------------------------

    def _make_news(self, data: dict) -> RawNews:
        """
        هر بار یک RawNews «تازه» می‌سازیم، چون pipeline عنوان و خلاصه را
        تغییر می‌دهد و نباید نسخه‌ی تغییرکرده دوباره استفاده شود.
        """

        if data.get("kind") == "lineup":
            return self._make_lineup_news(data)

        summary = (
            f"Full-time in the {data['league']}: "
            f"{data['home']} {data['home_goals']}-{data['away_goals']} {data['away']}."
        )
        if data["goals"]:
            summary += " Goals: " + "; ".join(data["goals"]) + "."

        news = RawNews(
            source_id="espn_matches",
            source="ESPN",
            title=data["title"],
            summary=summary,
            language="en",
        )

        # fetcher از رشته‌ی ورزشی مطمئن است؛ SportDetector نباید آن را عوض کند
        news.sport = "football"
        news.sport_name = "فوتبال"
        news.sport_emoji = "⚽"
        news.sport_hashtag = "#فوتبال"
        # تا main.py این را «خبر ورزشی» حساب کند
        news.category = "sport"

        # اسم این فیلدها دقیقاً همان‌هایی است که builder های فوتبال می‌خوانند
        news.result = data["result"]
        news.goals = list(data["goals"])
        news.assists = list(data["assists"])
        news.yellow_cards = list(data["yellow_cards"])
        news.red_cards = list(data["red_cards"])
        # ترکیب در پست جدای «قبل از بازی» آمده؛ اینجا تکرار نمی‌شود
        news.lineup = copy.deepcopy(data["lineup"]) if INCLUDE_LINEUP_IN_RESULT else None
        news.coach = data["coach"]
        news.stats = list(data["stats"])
        news.tournament = data["league"]
        news.league = data["league"]
        news.stage = data["stage"]
        news.stadium = data["stadium"]
        news.referee = data["referee"]
        news.match_date = data["match_date"]
        news.match_time = data["match_time"]

        news.source_category_hint = getattr(self.source, "categories", None)

        # نتیجه‌ی بازی وقت‌دار است: main.py آن را زودتر از بقیه‌ی خبرها
        # (با سقف پشت‌سرهم) منتشر می‌کند. تیتر فارسی همه‌ی نتیجه‌ها شبیه هم
        # است، پس به «همان خبر از منبع دیگر» هم حساب نمی‌شود.
        # ویدئوی خلاصه‌ی بازی فقط برای بازی تیم‌های پرطرفدار
        highlight = data.get("highlight_video")

        if highlight and _is_popular_match(data):
            news.video_url = highlight["url"]
            news.video_content_type = "video/mp4"
            news.video_headline = highlight.get("headline", "")

            logger.info(
                f"EspnFetcher: highlight video attached | "
                f"{data['home']} - {data['away']} | "
                f"{highlight.get('duration', 0)}s | {highlight['url'][:100]}"
            )

        # قالب جمع‌وجور پست (match_post.py) این‌ها را می‌خواند
        news.match_phase = "result"
        news.match_info = {
            "home": data["home"],
            "away": data["away"],
            "home_goals": data["home_goals"],
            "away_goals": data["away_goals"],
        }

        news.timely = True
        news.timely_key = (1, -data["kickoff_ts"])
        news.skip_story_repeat = True

        return news

    def _make_lineup_news(self, data: dict) -> RawNews:
        """پست «ترکیب اصلی» قبل از بازی."""

        lineup = data["lineup"] or {}
        home_line = (lineup.get("home") or {}).get("name") or data["home"]
        away_line = (lineup.get("away") or {}).get("name") or data["away"]

        summary = (
            f"Confirmed starting lineups for {data['home']} vs {data['away']} "
            f"in the {data['league']}"
        )
        if data.get("stadium"):
            summary += f" at {data['stadium']}"
        if data.get("match_time"):
            summary += f". Kick-off {data['match_time']} Tehran time"
        summary += f". Starting XI: {home_line} and {away_line}."

        news = RawNews(
            source_id="espn_matches",
            source="ESPN",
            title=f"{data['home']} vs {data['away']}: confirmed starting lineups",
            summary=summary,
            language="en",
        )

        news.sport = "football"
        news.sport_name = "فوتبال"
        news.sport_emoji = "⚽"
        news.sport_hashtag = "#فوتبال"
        news.category = "sport"

        # پست قبل از بازی: نه نتیجه، نه گل، نه آمار
        news.result = ""
        news.goals = []
        news.assists = []
        news.yellow_cards = []
        news.red_cards = []
        news.lineup = copy.deepcopy(data["lineup"])
        news.coach = data["coach"]
        news.stats = []
        news.tournament = data["league"]
        news.league = data["league"]
        news.stage = data["stage"]
        news.stadium = data["stadium"]
        news.referee = data["referee"]
        news.match_date = data["match_date"]
        news.match_time = data["match_time"]

        news.source_category_hint = getattr(self.source, "categories", None)

        # ترکیب فقط تا شروع بازی ارزش دارد: زودتر از بقیه، و اول از همه‌ی
        # پست‌های وقت‌دار (بازی نزدیک‌تر اول)
        news.match_phase = "lineup"
        news.match_info = {"home": data["home"], "away": data["away"]}

        news.timely = True
        news.timely_key = (0, data["kickoff_ts"])
        news.skip_story_repeat = True

        return news
