"""
Build

متن آماده‌ی پست «خلاصه بازی» (کپشن ویدئو، کمتر از ۱۰۲۴ نویسه، بدون Gemini).
"""

import re
from typing import List, Optional

DIVIDER = "━━━━━━━━━━━━━━━━"


def _hashtag(name: str) -> str:
    plain = re.sub(r"[\s\u200c]+", "_", name.strip())
    plain = re.sub(r"[^\w_]", "", plain, flags=re.UNICODE)
    return f"#{plain}" if plain else ""


def build_post_text(
    a: str,
    b: str,
    sa: Optional[int],
    sb: Optional[int],
    competition: str,
    source_name: str,
    team_names: List[str],
) -> str:
    try:
        from app.formatter.header import build_header
        from app.formatter.footer import build_footer

        header, footer = build_header("⚽ فوتبال", False), build_footer()
    except Exception:
        header = f"{DIVIDER}\n🔴 KhabarF24 | ⚽ فوتبال\n{DIVIDER}"
        footer = f"{DIVIDER}\n📢 @KhabarF24"

    try:
        from app.formatter.sports.football.match_post import keycap
    except Exception:
        def keycap(value):
            return str(value)

    if sa is not None and sb is not None:
        line = f"🎬 خلاصه بازی {a} {keycap(sa)} ─ {keycap(sb)} {b}"
    else:
        line = f"🎬 خلاصه بازی {a} 🆚 {b}"

    lines = [line]

    if competition:
        lines.append(f"🏆 {competition}")

    tags = ["#فوتبال", "#خلاصه_بازی"] + [_hashtag(n) for n in team_names]
    tags = [t for t in dict.fromkeys(tags) if t]

    return (
        f"{header}\n" + "\n".join(lines)
        + f"\n\n🗞️ منبع: {source_name}\n{footer}\n" + "\n".join(tags)
    )
