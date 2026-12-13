"""
Match Post

قالب پست بازی (نتیجه بعد از بازی، ترکیب قبل از بازی): پرچم تیم‌ها، رقم‌های
ایموجی در نتیجه و ایموجی هر خط ترکیب (دروازه‌بان، دفاع، میانه، حمله).

اسم‌های فارسی (news.fa_names) و کد کشور تیم‌ها (news.fa_countries) را
Gemini در همان یک درخواستی که تیتر را می‌سازد می‌دهد. اگر چیزی نبود، اسم
انگلیسی ESPN چاپ می‌شود و پرچم (در صورت نبودن کشور) حذف می‌شود.
"""

import re
from typing import Dict, List, Optional, Tuple

# بین «بخش‌های» پست یک خط خالی؛ خط‌های داخل یک بخش چسبیده‌اند.
# (برای خط خالی بین تک‌تک خط‌ها LINE_SEPARATOR را "\n\n" کن؛ پست بلندتر می‌شود.)
BLOCK_SEPARATOR = "\n\n"
LINE_SEPARATOR = "\n"

# پاس‌گل کنار هر گل؟ (پست را شلوغ می‌کرد؛ خاموش است)
SHOW_ASSISTS = False

_PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

# حرف‌های عربی/کردی که Gemini گاهی در ترجمه‌ی اسم‌ها می‌گذارد ← فارسی
_FA_LETTERS = str.maketrans({
    "ي": "ی", "ى": "ی", "ې": "ی", "ێ": "ی",
    "ك": "ک", "ڪ": "ک",
    "ۆ": "و", "ۊ": "و",
    "ە": "ه", "ہ": "ه", "ھ": "ه",
    "ڕ": "ر", "ڵ": "ل",
}) 
LEAGUE_FA = {
    "Premier League": "لیگ برتر انگلیس",
    "La Liga": "لالیگا",
    "Serie A": "سری‌آ",
    "Bundesliga": "بوندسلیگا",
    "Ligue 1": "لیگ ۱ فرانسه",
    "Champions League": "لیگ قهرمانان اروپا",
    "Europa League": "لیگ اروپا",
    "Conference League": "لیگ کنفرانس اروپا",
    "Primeira Liga": "لیگ پرتغال",
}

# لیگ‌های داخلی: همه‌ی تیم‌ها از یک کشورند (اگر Gemini کشور نداد)
LEAGUE_DEFAULT_COUNTRY = {
    "Premier League": "GB",
    "La Liga": "ES",
    "Serie A": "IT",
    "Bundesliga": "DE",
    "Ligue 1": "FR",
    "Primeira Liga": "PT",
}

MONTHS_FA = {
    1: "ژانویه", 2: "فوریه", 3: "مارس", 4: "آوریل", 5: "مه", 6: "ژوئن",
    7: "ژوئیه", 8: "اوت", 9: "سپتامبر", 10: "اکتبر", 11: "نوامبر",
    12: "دسامبر",
}

# برچسب کوتاه‌تر برای آمار (برچسب‌های خود fetcher ← نمایش)
STAT_LABELS = {
    "مالکیت توپ": "مالکیت",
    "شوت در چارچوب": "چارچوب",
}

# «Name (54') (pen.) - Team»  /  «Name (45') (o.g.)»
_EVENT_RE = re.compile(
    r"^(?P<player>.+?) \((?P<minute>[^)]*)\)"
    r"(?P<tag> \((?:pen\.|o\.g\.)\))?"
    r"(?: - (?P<team>.+))?$"
)

# «label: a - b»
_STAT_RE = re.compile(r"^(?P<label>[^:]+): (?P<a>.+?) - (?P<b>.+)$")

_NUMBER_PREFIX_RE = re.compile(r"^\d+\s+")
_RESULT_EXTRA_RE = re.compile(r"\((.+)\)\s*$")


# ----------------------------------------------------------------------
# ابزارهای کوچک
# ----------------------------------------------------------------------

def digits(text) -> str:
    return str(text).translate(_PERSIAN_DIGITS)


def keycap(number) -> str:
    """۲ ← 2️⃣ ،  ۱۰ ← 1️⃣0️⃣"""

    try:
        value = str(int(number))
    except (TypeError, ValueError):
        return str(number)

    return "".join(f"{d}\uFE0F\u20E3" for d in value)


def country_flag(code) -> str:
    """کد دو حرفی کشور ← ایموجی پرچم (مثل IT ← 🇮🇹). نامعتبر ← رشته‌ی خالی."""

    code = str(code or "").strip().upper()

    if not re.fullmatch(r"[A-Z]{2}", code):
        return ""

    return "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in code)


def _minute(minute: str) -> str:
    minute = str(minute or "").strip()

    if minute and not minute.endswith("'"):
        minute += "'"

    return minute


def parse_event(line: str) -> Optional[dict]:
    match = _EVENT_RE.match(str(line or "").strip())

    if not match:
        return None

    tag = (match.group("tag") or "").strip()

    return {
        "player": match.group("player").strip(),
        "minute": _minute(match.group("minute")),
        "team": (match.group("team") or "").strip(),
        "penalty": tag == "(pen.)",
        "own_goal": tag == "(o.g.)",
    }


def parse_stat(line: str) -> Optional[Tuple[str, str, str]]:
    match = _STAT_RE.match(str(line or "").strip())

    if not match:
        return None

    return (
        match.group("label").strip(),
        match.group("a").strip(),
        match.group("b").strip(),
    )


def _strip_number(player: str) -> str:
    return _NUMBER_PREFIX_RE.sub("", str(player or "").strip())


def _formation_of(team_label: str) -> Tuple[str, Optional[str]]:
    """«Fenerbahce (4-3-3)» ← («Fenerbahce»، «4-3-3»)."""

    match = re.match(r"^(.*?)\s*\(([\d\-]+)\)\s*$", str(team_label or "").strip())

    if match:
        return match.group(1).strip(), match.group(2)

    return str(team_label or "").strip(), None


# ----------------------------------------------------------------------
# اسم‌هایی که باید ترجمه شوند (برای پرامپت Gemini)
# ----------------------------------------------------------------------

def collect_names(news) -> List[str]:
    """همه‌ی اسم‌های انگلیسی پست (بدون تکرار، به ترتیب)."""

    names: List[str] = []

    def add(value):
        value = str(value or "").strip()

        if value and value not in names:
            names.append(value)

    info = getattr(news, "match_info", None) or {}
    add(info.get("home"))
    add(info.get("away"))
    add(getattr(news, "stadium", None))
    add(getattr(news, "referee", None))

    for attr in ("goals", "assists", "yellow_cards", "red_cards"):
        for line in getattr(news, attr, None) or []:
            event = parse_event(line)

            if event:
                add(event["player"])
                add(event["team"])

    lineup = getattr(news, "lineup", None) or {}

    for side in ("home", "away"):
        for player in (lineup.get(side) or {}).get("starting") or []:
            add(_strip_number(player))

    return names


# ----------------------------------------------------------------------
# نام، پرچم، تاریخ
# ----------------------------------------------------------------------

def _fa(names: Dict[str, str], value) -> str:
    value = str(value or "").strip()
    return ((names or {}).get(value) or value).translate(_FA_LETTERS)


def _flags(news) -> Dict[str, str]:
    """نام انگلیسی تیم ← پرچم (برای دو تیم بازی)."""

    info = getattr(news, "match_info", None) or {}
    codes = getattr(news, "fa_countries", None) or {}
    default = LEAGUE_DEFAULT_COUNTRY.get(str(getattr(news, "league", "") or ""))

    flags = {}

    for team in (info.get("home"), info.get("away")):
        if team:
            flags[team] = country_flag(codes.get(team) or default)

    return flags


def _with_flag(flag: str, text: str) -> str:
    return f"{flag} {text}".strip()


def _date_fa(match_date: Optional[str]) -> str:
    """«2026-11-05» ← «۵ نوامبر ۲۰۲۶»."""

    match = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(match_date or ""))

    if not match:
        return ""

    year, month, day = (int(g) for g in match.groups())
    name = MONTHS_FA.get(month)

    if not name:
        return ""

    return digits(f"{day} {name} {year}")


def _league_fa(news) -> str:
    league = str(getattr(news, "league", "") or "")
    return LEAGUE_FA.get(league, league)


# ----------------------------------------------------------------------
# رندر
# ----------------------------------------------------------------------

def render(news) -> str:
    """بدنه‌ی پست بازی (بدون سرتیتر، منبع و پاورقی)."""

    if getattr(news, "match_phase", None) == "lineup":
        blocks = _lineup_blocks(news)
    else:
        blocks = _result_blocks(news)

    return BLOCK_SEPARATOR.join(
        LINE_SEPARATOR.join(block) for block in blocks if block
    )


def _stat_value(value: str) -> str:
    value = str(value).strip()

    if value.endswith("%"):
        try:
            return f"{round(float(value[:-1]))}٪"
        except ValueError:
            pass

    return value


# ----------------------------------------------------------------------
# نتیجه
# ----------------------------------------------------------------------

def _result_blocks(news) -> List[List[str]]:
    names = getattr(news, "fa_names", None) or {}
    info = getattr(news, "match_info", None) or {}
    flags = _flags(news)

    home_en, away_en = info.get("home"), info.get("away")
    home, away = _fa(names, home_en), _fa(names, away_en)

    # ---- ۱) تیتر، نتیجه و خلاصه (چسبیده به هم) ----
    score_parts = [
        flags.get(home_en, ""),
        home,
        keycap(info.get("home_goals", "")),
        "─",
        keycap(info.get("away_goals", "")),
        away,
        flags.get(away_en, ""),
    ]

    head = [
        f"🔥 پایان بازی در {_league_fa(news)}",
        " ".join(p for p in score_parts if p),
    ]

    extra = _RESULT_EXTRA_RE.search(str(getattr(news, "result", "") or ""))

    if extra:
        head.append(f"🔸 {extra.group(1)}")

    summary = str(getattr(news, "match_summary", "") or "").strip()

    if summary:
        head.append(f"💥 {summary}")

    blocks = [head]

    # ---- ۲) گل‌ها، زیر اسم هر تیم ----
    assists = [parse_event(a) for a in getattr(news, "assists", None) or []]
    assists = [a for a in assists if a]

    by_team: Dict[str, List[str]] = {}
    own_goals: List[str] = []

    for raw in getattr(news, "goals", None) or []:
        goal = parse_event(raw)

        if not goal:
            continue

        text = f"{goal['minute']} {_fa(names, goal['player'])}"

        if goal["penalty"]:
            text += " (پنالتی)"

        if SHOW_ASSISTS and not goal["own_goal"]:
            assist = next(
                (
                    a for a in assists
                    if a["minute"] == goal["minute"] and a["team"] == goal["team"]
                ),
                None,
            )

            if assist:
                assists.remove(assist)
                text += f" · 🅰️ {_fa(names, assist['player'])}"

        if goal["own_goal"]:
            own_goals.append(f"{text} (گل به خودی)")
        else:
            by_team.setdefault(goal["team"], []).append(text)

    goal_lines: List[str] = []

    for team in [t for t in (home_en, away_en) if t in by_team] + [
        t for t in by_team if t not in (home_en, away_en)
    ]:
        goal_lines.append(f"⚽ {_fa(names, team)}")
        goal_lines += by_team[team]

    if own_goals:
        goal_lines.append("⚽ گل به خودی")
        goal_lines += own_goals

    blocks.append(goal_lines)

    # ---- ۳) آمار ----
    stat_lines = []

    for raw in getattr(news, "stats", None) or []:
        stat = parse_stat(raw)

        if stat:
            label, a, b = stat
            label = STAT_LABELS.get(label, label)
            stat_lines.append(f"{label}: {_stat_value(a)} ─ {_stat_value(b)}")

    if stat_lines:
        blocks.append(["📊 آمار"] + stat_lines)

    # ---- ۴) کارت‌ها: قرمز با اسم و تیم؛ زرد فقط شمارش ----
    card_lines: List[str] = []

    for raw in getattr(news, "red_cards", None) or []:
        card = parse_event(raw)

        if card:
            team = f" ({_fa(names, card['team'])})" if card["team"] else ""
            card_lines.append(
                f"🟥 {_fa(names, card['player'])}{team} {card['minute']}"
            )

    yellow: Dict[str, int] = {}

    for raw in getattr(news, "yellow_cards", None) or []:
        card = parse_event(raw)

        if card:
            yellow[card["team"]] = yellow.get(card["team"], 0) + 1

    if yellow:
        counts = [
            f"{_fa(names, t)} {yellow[t]}"
            for t in [home_en, away_en]
            if t in yellow
        ]

        if counts:
            card_lines.append("🟨 کارت زرد: " + " ─ ".join(counts))

    blocks.append(card_lines)

    # ---- ۵) اطلاعات بازی ----
    place = [f"🏆 {_league_fa(news)}"]

    if getattr(news, "stadium", None):
        place.append(f"🏟️ {_fa(names, news.stadium)}")

    date = _date_fa(getattr(news, "match_date", None))

    if date:
        place.append(f"📅 {date}")

    blocks.append(place)

    return blocks


# ----------------------------------------------------------------------
# ترکیب
# ----------------------------------------------------------------------

def _lineup_blocks(news) -> List[List[str]]:
    names = getattr(news, "fa_names", None) or {}
    info = getattr(news, "match_info", None) or {}
    flags = _flags(news)

    home_en, away_en = info.get("home"), info.get("away")
    home, away = _fa(names, home_en), _fa(names, away_en)

    head = [
        f"🔥 ترکیب اصلی {home} و {away} اعلام شد",
        f"🏆 {_league_fa(news)} · ترکیب اصلی",
        f"{_with_flag(flags.get(home_en, ''), home)} 🆚 "
        f"{_with_flag(flags.get(away_en, ''), away)}",
    ]

    if getattr(news, "match_time", None):
        head.append(f"🕒 {digits(news.match_time)} به وقت تهران")

    if getattr(news, "stadium", None):
        head.append(f"🏟️ {_fa(names, news.stadium)}")

    if getattr(news, "referee", None):
        head.append(f"👨‍⚖️ داور: {_fa(names, news.referee)}")

    blocks = [head]
    lineup = getattr(news, "lineup", None) or {}

    for side, team_en in (("home", home_en), ("away", away_en)):
        team = lineup.get(side) or {}
        starters = [
            _fa(names, _strip_number(p)) for p in team.get("starting") or []
        ]

        if not starters:
            continue

        label_name, formation = _formation_of(team.get("name"))
        title = _fa(names, label_name or team_en)

        header = f"📋 {_with_flag(flags.get(team_en, ''), title)}"

        if formation:
            header += f" · {digits(formation)}"

        blocks.append(
            [header]
            + _lineup_rows(starters, formation, team.get("positions"))
        )

    return blocks


# پست واقعی بازیکن (کد ESPN) ← گروه خط. کدهای ESPN: G، LB/RB، CD-L/CD-R،
# DM، CM-L/CM-R، LM/RM، AM-L/AM/AM-R، LW/RW، CF/CF-L/CF-R، F ...
GROUP_ICONS = (
    ("GK", "🧤"),
    ("DEF", "🛡️"),
    ("MID", "⚙️"),
    ("ATT", "🎯"),
    ("FWD", "⚡"),
)


def position_group(abbreviation) -> Optional[str]:
    """GK / DEF / MID / ATT (هافبک تهاجمی و وینگر) / FWD؛ ناشناخته ← None."""

    code = str(abbreviation or "").strip().upper().replace(" ", "")

    if not code:
        return None

    if code in ("G", "GK", "GKP", "GOALKEEPER") or code.startswith("GK"):
        return "GK"

    if code.startswith(("CD", "CB", "LB", "RB", "LCB", "RCB", "SW", "WB", "LWB", "RWB")) \
            or code in ("D", "DF", "DEF", "DEFENDER"):
        return "DEF"

    if code.startswith(("AM", "CAM", "LW", "RW", "SS")):
        return "ATT"

    if code.startswith(("DM", "CDM", "CM", "LM", "RM")) or code in ("M", "MF", "MID", "MIDFIELDER"):
        return "MID"

    if code.startswith(("CF", "ST", "LF", "RF", "FW")) or code in ("F", "FWD", "STRIKER", "FORWARD"):
        return "FWD"

    return None


def _lineup_rows(
    players: List[str],
    formation: Optional[str],
    positions: Optional[List[str]] = None,
) -> List[str]:
    """
    ترکیب را به خط‌های «🧤 دروازه‌بان / 🛡️ دفاع / ⚙️ هافبک / 🎯 هافبک
    تهاجمی / ⚡ مهاجم» می‌چیند.

    اول از روی «پست واقعی» هر بازیکن (positions، از ESPN). اگر پست نبود یا
    معتبر نبود (دروازه‌بان یا مدافع پیدا نشد)، از روی سیستم بازی (۴-۲-۳-۱).
    """

    if positions and len(positions) == len(players):
        groups = [position_group(p) or "MID" for p in positions]

        if groups.count("GK") == 1 and "DEF" in groups:
            rows = []

            for key, icon in GROUP_ICONS:
                members = [pl for pl, g in zip(players, groups) if g == key]

                if members:
                    rows.append(f"{icon} " + " · ".join(members))

            return rows

    return _formation_rows(players, formation)


def _formation_rows(players: List[str], formation: Optional[str]) -> List[str]:
    """جایگزین وقتی پست واقعی نیست: تقسیم از روی عددهای سیستم."""

    try:
        sizes = [int(x) for x in str(formation or "").split("-") if x]
    except ValueError:
        sizes = []

    if not sizes or 1 + sum(sizes) != len(players):
        return ["⚙️ " + " · ".join(players)]

    rows, index = [], 1

    for size in sizes:
        rows.append(players[index:index + size])
        index += size

    out = [("🧤", players[:1])]

    if len(rows) == 1:
        out.append(("🛡️", rows[0]))
    else:
        defense, attack, middle = rows[0], rows[-1], rows[1:-1]
        out.append(("🛡️", defense))

        if len(middle) == 1:
            middle_icons = ["⚙️"]
        elif len(middle) == 2:
            middle_icons = ["⚙️", "🎯"]
        else:
            middle_icons = ["⚙️"] * (len(middle) - 1) + ["🎯"]

        out += list(zip(middle_icons, middle))
        out.append(("🎯" if len(attack) >= 3 else "⚡", attack))

    return [f"{icon} " + " · ".join(row) for icon, row in out if row]
