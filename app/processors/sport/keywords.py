
"""
KhabarF24 - Sports Keywords
تشخیص رشته‌های ورزشی فارسی و انگلیسی

ساختار سازگار با SportDetector:
- name
- emoji
- hashtag
- strong_keywords
- keywords

نکته:
واژه‌های کوتاه و چندمعنایی عمداً از strong_keywords حذف شده‌اند.
"""

from typing import Dict, List


def _sport(
    name: str,
    emoji: str,
    hashtag: str,
    strong: List[str],
    keywords: List[str],
) -> dict:
    """ساختار یکسان برای تمام رشته‌های ورزشی."""
    return {
        "name": name,
        "emoji": emoji,
        "hashtag": hashtag,
        "strong_keywords": list(dict.fromkeys(strong)),
        "keywords": list(dict.fromkeys(keywords)),
    }


SPORTS: Dict[str, dict] = {

    # ---------------------------------------------------------
    # ورزش‌های تیمی
    # ---------------------------------------------------------

    "football": _sport(
        "فوتبال", "⚽", "#فوتبال",
        [
            "فوتبال", "football", "soccer",
            "fifa", "uefa", "afc champions league",
            "premier league", "la liga", "serie a",
            "bundesliga", "ligue 1", "world cup",
            "جام جهانی فوتبال", "لیگ قهرمانان اروپا",
            "لیگ برتر انگلیس", "لیگ برتر ایران",
            "جام ملت های آسیا", "جام ملت‌های اروپا",
            "لیگ اروپا", "یوروپا لیگ",
        ],
        [
            "گل فوتبال", "دروازه بان", "دروازه‌بان",
            "مدافع", "هافبک", "مهاجم",
            "پنالتی", "آفساید", "کارت زرد",
            "کارت قرمز", "ضربه آزاد", "ضربه ایستگاهی",
            "ترکیب اصلی", "نیمکت ذخیره",
            "سرمربی فوتبال", "بازیکن فوتبال",
            "انتقال بازیکن", "بازار نقل و انتقالات",
            "football match", "football team",
            "football player", "football manager",
            "football transfer", "soccer match",
            "soccer team", "soccer player",
            "champions league", "europa league",
            "conference league", "fa cup",
            "copa del rey", "copa america",
            "afc asian cup", "persian gulf pro league",
            "لیگ قهرمانان آسیا", "لیگ کنفرانس اروپا",
            "جام حذفی فوتبال", "فوتسال نیست",
        ],
    ),

    "basketball": _sport(
        "بسکتبال", "🏀", "#بسکتبال",
        [
            "بسکتبال", "basketball", "nba",
            "fiba", "euroleague", "wnba",
            "جام جهانی بسکتبال",
        ],
        [
            "دانک", "ریباند", "پرتاب سه امتیازی",
            "پرتاب آزاد", "شوت سه امتیازی",
            "بازیکن بسکتبال", "تیم بسکتبال",
            "لیگ بسکتبال", "مسابقات بسکتبال",
            "basketball player", "basketball team",
            "basketball league", "slam dunk",
            "three pointer", "three-point shot",
            "free throw", "basketball championship",
        ],
    ),

    "volleyball": _sport(
        "والیبال", "🏐", "#والیبال",
        [
            "والیبال", "volleyball", "fivb",
            "volleyball nations league",
            "vnl", "cavb", "cev volleyball",
        ],
        [
            "والیبال ساحلی", "والیبال نشسته",
            "لیگ ملت های والیبال", "لیگ ملت‌های والیبال",
            "والیبال قهرمانی جهان", "تیم ملی والیبال",
            "بازیکن والیبال", "لیگ والیبال",
            "volleyball player", "volleyball team",
            "beach volleyball", "sitting volleyball",
            "volleyball championship", "volleyball nations league",
            "volleyball world championship",
            "setter", "libero", "spiker",
        ],
    ),

    "handball": _sport(
        "هندبال", "🤾", "#هندبال",
        [
            "هندبال", "handball", "ihf",
            "european handball federation",
        ],
        [
            "هندبال ساحلی", "هندبال قهرمانی جهان",
            "تیم ملی هندبال", "لیگ هندبال",
            "بازیکن هندبال", "دروازه بان هندبال",
            "handball player", "handball team",
            "beach handball", "handball championship",
        ],
    ),

    "futsal": _sport(
        "فوتسال", "🥅", "#فوتسال",
        [
            "فوتسال", "futsal", "fifa futsal",
            "afc futsal",
        ],
        [
            "لیگ برتر فوتسال", "جام جهانی فوتسال",
            "تیم ملی فوتسال", "بازیکن فوتسال",
            "دروازه بان فوتسال", "فوتسال زنان",
            "futsal world cup", "futsal league",
            "futsal player", "futsal team",
        ],
    ),

    "rugby": _sport(
        "راگبی", "🏉", "#راگبی",
        [
            "راگبی", "rugby", "world rugby",
            "rugby union", "rugby league",
        ],
        [
            "راگبی هفت نفره", "راگبی ۷ نفره",
            "تیم ملی راگبی", "لیگ راگبی",
            "rugby sevens", "rugby championship",
            "rugby player", "rugby team",
        ],
    ),

    "american_football": _sport(
        "فوتبال آمریکایی", "🏈", "#فوتبال_آمریکایی",
        [
            "فوتبال آمریکایی", "american football",
            "nfl", "super bowl",
        ],
        [
            "تیم فوتبال آمریکایی", "بازیکن فوتبال آمریکایی",
            "لیگ nfl", "فینال سوپربول",
            "quarterback", "touchdown",
            "american football player",
            "american football team",
        ],
    ),

    "baseball": _sport(
        "بیسبال", "⚾", "#بیسبال",
        [
            "بیسبال", "baseball", "mlb",
            "world baseball classic",
        ],
        [
            "بازیکن بیسبال", "تیم بیسبال",
            "لیگ بیسبال", "مسابقات بیسبال",
            "baseball player", "baseball team",
            "baseball league", "home run",
            "pitcher", "batter",
        ],
    ),

    "softball": _sport(
        "سافتبال", "🥎", "#سافتبال",
        [
            "سافتبال", "softball",
            "world baseball softball confederation",
        ],
        [
            "تیم سافتبال", "بازیکن سافتبال",
            "لیگ سافتبال", "softball team",
            "softball player", "softball championship",
        ],
    ),

    "hockey": _sport(
        "هاکی", "🏑", "#هاکی",
        [
            "هاکی", "field hockey",
            "hockey world cup", "fih hockey",
        ],
        [
            "هاکی روی چمن", "هاکی سالنی",
            "تیم ملی هاکی", "لیگ هاکی",
            "بازیکن هاکی", "field hockey team",
            "field hockey player", "indoor hockey",
        ],
    ),

    "ice_hockey": _sport(
        "هاکی روی یخ", "🏒", "#هاکی_روی_یخ",
        [
            "هاکی روی یخ", "ice hockey",
            "nhl", "iihf",
        ],
        [
            "تیم هاکی روی یخ", "بازیکن هاکی روی یخ",
            "لیگ هاکی روی یخ", "قهرمانی هاکی روی یخ",
            "ice hockey team", "ice hockey player",
            "ice hockey league", "stanley cup",
        ],
    ),

    "water_polo": _sport(
        "واترپلو", "🤽", "#واترپلو",
        [
            "واترپلو", "water polo",
        ],
        [
            "تیم واترپلو", "بازیکن واترپلو",
            "لیگ واترپلو", "قهرمانی واترپلو",
            "water polo team", "water polo player",
            "water polo championship",
        ],
    ),

    "netball": _sport(
        "نتبال", "🏐", "#نتبال",
        [
            "نتبال", "netball",
            "world netball",
        ],
        [
            "تیم نتبال", "بازیکن نتبال",
            "لیگ نتبال", "netball team",
            "netball player", "netball championship",
        ],
    ),

    "korfball": _sport(
        "کورفبال", "🏀", "#کورفبال",
        [
            "کورفبال", "korfball",
        ],
        [
            "تیم کورفبال", "لیگ کورفبال",
            "korfball team", "korfball championship",
        ],
    ),

    "lacrosse": _sport(
        "لاکراس", "🥍", "#لاکراس",
        [
            "لاکراس", "lacrosse",
        ],
        [
            "تیم لاکراس", "بازیکن لاکراس",
            "لیگ لاکراس", "lacrosse team",
            "lacrosse player", "lacrosse championship",
        ],
    ),

    "floorball": _sport(
        "فلوربال", "🏑", "#فلوربال",
        [
            "فلوربال", "floorball",
        ],
        [
            "تیم فلوربال", "لیگ فلوربال",
            "floorball team", "floorball championship",
        ],
    ),

    "kabaddi": _sport(
        "کبدی", "🤼", "#کبدی",
        [
            "کبدی", "kabaddi",
            "pro kabaddi league",
        ],
        [
            "کبدی ساحلی", "کبدی سالنی",
            "تیم ملی کبدی", "لیگ کبدی",
            "بازیکن کبدی", "kabaddi team",
            "kabaddi player", "kabaddi world cup",
            "beach kabaddi",
        ],
    ),

    "sepaktakraw": _sport(
        "سپک تاکرا", "🏐", "#سپک_تاکرا",
        [
            "سپک تاکرا", "سپک‌تاکرا",
            "sepak takraw", "sepak takraw",
        ],
        [
            "تیم سپک تاکرا", "لیگ سپک تاکرا",
            "بازیکن سپک تاکرا", "sepak takraw team",
            "sepak takraw championship",
        ],
    ),

    "dragon_boat": _sport(
        "دراگون بوت", "🚣", "#دراگون_بوت",
        [
            "دراگون بوت", "dragon boat",
            "dragon boat racing",
        ],
        [
            "قایقرانی دراگون بوت", "تیم دراگون بوت",
            "مسابقات دراگون بوت", "dragon boat team",
            "dragon boat championship",
        ],
    ),

    "teqball": _sport(
        "تکبال", "⚽", "#تکبال",
        [
            "تکبال", "teqball",
            "international teqball federation",
        ],
        [
            "تیم تکبال", "بازیکن تکبال",
            "مسابقات تکبال", "teqball player",
            "teqball championship",
        ],
    ),

    # ---------------------------------------------------------
    # ورزش‌های راکتی
    # ---------------------------------------------------------

    "tennis": _sport(
        "تنیس", "🎾", "#تنیس",
        [
            "تنیس", "tennis",
            "wimbledon", "roland garros",
            "french open", "us open tennis",
            "australian open tennis",
            "davis cup", "billie jean king cup",
        ],
        [
            "تنیسور", "مسابقات تنیس",
            "تنیس آزاد", "گرند اسلم",
            "تنیس زنان", "تنیس مردان",
            "قهرمانی تنیس", "فینال تنیس",
            "بازیکن تنیس", "تور تنیس",
            "tennis player", "tennis tournament",
            "tennis championship", "grand slam",
            "atp tour", "wta tour",
            "tennis final", "tennis ranking",
            "tennis world",
        ],
    ),

    "table_tennis": _sport(
        "تنیس روی میز", "🏓", "#تنیس_روی_میز",
        [
            "تنیس روی میز", "table tennis",
            "پینگ پنگ", "پینگ‌پنگ",
            "ittf", "world table tennis",
        ],
        [
            "بازیکن تنیس روی میز", "مسابقات پینگ پنگ",
            "تیم ملی تنیس روی میز", "لیگ تنیس روی میز",
            "table tennis player", "table tennis team",
            "ping pong championship",
        ],
    ),

    "badminton": _sport(
        "بدمینتون", "🏸", "#بدمینتون",
        [
            "بدمینتون", "badminton",
            "bwf", "badminton world federation",
        ],
        [
            "بازیکن بدمینتون", "تیم بدمینتون",
            "مسابقات بدمینتون", "لیگ بدمینتون",
            "بدمینتون دونفره", "بدمینتون انفرادی",
            "badminton player", "badminton team",
            "badminton championship", "badminton singles",
            "badminton doubles",
        ],
    ),

    "squash": _sport(
        "اسکواش", "🎾", "#اسکواش",
        [
            "اسکواش", "squash",
            "world squash federation",
        ],
        [
            "بازیکن اسکواش", "مسابقات اسکواش",
            "تیم اسکواش", "لیگ اسکواش",
            "squash player", "squash championship",
            "squash tournament",
        ],
    ),

    "padel": _sport(
        "پدل", "🎾", "#پدل",
        [
            "پدل", "padel",
            "international padel federation",
        ],
        [
            "تنیس پدل", "بازیکن پدل",
            "مسابقات پدل", "لیگ پدل",
            "padel player", "padel tournament",
            "padel championship",
        ],
    ),

    # ---------------------------------------------------------
    # ورزش‌های رزمی
    # ---------------------------------------------------------

    "wrestling": _sport(
        "کشتی", "🤼", "#کشتی",
        [
            "کشتی", "wrestling",
            "united world wrestling",
            "uww", "freestyle wrestling",
            "greco roman wrestling",
        ],
        [
            "کشتی آزاد", "کشتی فرنگی",
            "کشتی پهلوانی", "کشتی زنان",
            "کشتی قهرمانی جهان", "تیم ملی کشتی",
            "کشتی گیر", "کشتی‌گیر",
            "مدال کشتی", "وزن کشتی",
            "wrestler", "wrestling championship",
            "wrestling world championships",
            "freestyle wrestler", "greco roman",
        ],
    ),

    "boxing": _sport(
        "بوکس", "🥊", "#بوکس",
        [
            "بوکس", "boxing",
            "iba boxing", "world boxing",
            "amateur boxing",
        ],
        [
            "بوکسور", "مبارزه بوکس",
            "مسابقات بوکس", "قهرمانی بوکس",
            "بوکس حرفه ای", "بوکس حرفه‌ای",
            "بوکس آماتور", "ناک اوت",
            "ناک‌اوت", "ضربه فنی بوکس",
            "boxing match", "boxing champion",
            "boxing championship", "boxing fight",
            "professional boxing", "knockout",
        ],
    ),

    "mma": _sport(
        "هنرهای رزمی ترکیبی", "🥋", "#MMA",
        [
            "mma", "ufc", "bellator",
            "one championship", "pfl mma",
            "mixed martial arts",
        ],
        [
            "هنرهای رزمی ترکیبی", "مبارزه ترکیبی",
            "فایتر mma", "مبارز mma",
            "مسابقات ufc", "قهرمانی ufc",
            "mma fighter", "mma fight",
            "mixed martial arts fighter",
            "ultimate fighting championship",
        ],
    ),

    "taekwondo": _sport(
        "تکواندو", "🥋", "#تکواندو",
        [
            "تکواندو", "taekwondo",
            "world taekwondo", "wt taekwondo",
        ],
        [
            "تیم ملی تکواندو", "تکواندوکار",
            "مسابقات تکواندو", "قهرمانی تکواندو",
            "تکواندو زنان", "تکواندو مردان",
            "مدال تکواندو", "وزن تکواندو",
            "taekwondo athlete", "taekwondo player",
            "taekwondo championship",
        ],
    ),

    "karate": _sport(
        "کاراته", "🥋", "#کاراته",
        [
            "کاراته", "karate",
            "world karate federation",
            "wkf karate",
        ],
        [
            "کاراته کا", "کاراته‌کا",
            "کاراته کاتا", "کاراته کومیته",
            "مسابقات کاراته", "قهرمانی کاراته",
            "تیم ملی کاراته", "مدال کاراته",
            "karate athlete", "karate championship",
            "karate kata", "karate kumite",
        ],
    ),

    "judo": _sport(
        "جودو", "🥋", "#جودو",
        [
            "جودو", "judo",
            "international judo federation",
            "ijf judo",
        ],
        [
            "جودوکار", "مسابقات جودو",
            "قهرمانی جودو", "تیم ملی جودو",
            "مدال جودو", "وزن جودو",
            "judo athlete", "judo player",
            "judo championship",
        ],
    ),

    "fencing": _sport(
        "شمشیربازی", "🤺", "#شمشیربازی",
        [
            "شمشیربازی", "fencing",
            "international fencing federation",
            "fie fencing",
        ],
        [
            "اسلحه اپه", "اسلحه سابر",
            "اسلحه فلوره", "شمشیرباز",
            "تیم ملی شمشیربازی", "مسابقات شمشیربازی",
            "قهرمانی شمشیربازی", "مدال شمشیربازی",
            "fencer", "fencing championship",
            "foil fencing", "sabre fencing",
            "épée fencing", "epee fencing",
        ],
    ),

    "kickboxing": _sport(
        "کیک‌بوکسینگ", "🥊", "#کیک_بوکسینگ",
        [
            "کیک بوکسینگ", "کیک‌بوکسینگ",
            "kickboxing", "world association of kickboxing organizations",
        ],
        [
            "کیک بوکسور", "مسابقات کیک بوکسینگ",
            "قهرمانی کیک بوکسینگ", "تیم ملی کیک بوکسینگ",
            "kickboxer", "kickboxing championship",
            "kickboxing fight",
        ],
    ),

    "muay_thai": _sport(
        "موی تای", "🥊", "#موی_تای",
        [
            "موی تای", "موی‌تای",
            "muay thai", "ifma",
        ],
        [
            "موی تای کار", "مسابقات موی تای",
            "قهرمانی موی تای", "تیم ملی موی تای",
            "muay thai fighter", "muay thai championship",
        ],
    ),

    "wushu": _sport(
        "ووشو", "🥋", "#ووشو",
        [
            "ووشو", "wushu",
            "international wushu federation",
        ],
        [
            "ساندا", "تالو", "ووشوکار",
            "مسابقات ووشو", "قهرمانی ووشو",
            "تیم ملی ووشو", "مدال ووشو",
            "wushu athlete", "wushu championship",
            "sanda", "taolu",
        ],
    ),

    "ju_jitsu": _sport(
        "جوجیتسو", "🥋", "#جوجیتسو",
        [
            "جوجیتسو", "جوجیتسو برزیلی",
            "ju jitsu", "jiu jitsu",
            "brazilian jiu jitsu", "jjif",
        ],
        [
            "جوجیتسوکار", "مسابقات جوجیتسو",
            "قهرمانی جوجیتسو", "جوجیتسو برزیلی",
            "bjj", "jiu jitsu fighter",
            "ju jitsu championship",
        ],
    ),

    "sambo": _sport(
        "سامبو", "🥋", "#سامبو",
        [
            "سامبو", "sambo",
            "international sambo federation",
        ],
        [
            "سامبوکار", "مسابقات سامبو",
            "قهرمانی سامبو", "تیم ملی سامبو",
            "sambo fighter", "sambo championship",
            "combat sambo", "sport sambo",
        ],
    ),

    "sumo": _sport(
        "سومو", "🤼", "#سومو",
        [
            "سومو", "sumo",
            "japan sumo association",
        ],
        [
            "کشتی سومو", "کشتی گیر سومو",
            "مسابقات سومو", "قهرمانی سومو",
            "sumo wrestler", "sumo tournament",
            "sumo championship",
        ],
    ),

    # ---------------------------------------------------------
    # قدرتی و بدنسازی
    # ---------------------------------------------------------

    "weightlifting": _sport(
        "وزنه‌برداری", "🏋️", "#وزنه_برداری",
        [
            "وزنه برداری", "وزنه‌برداری",
            "weightlifting", "international weightlifting federation",
            "iwf weightlifting",
        ],
        [
            "وزنه بردار", "وزنه‌بردار",
            "یک ضرب", "دو ضرب",
            "حرکت یک ضرب", "حرکت دو ضرب",
            "رکورد وزنه برداری", "رکورد وزنه‌برداری",
            "قهرمانی وزنه برداری", "تیم ملی وزنه برداری",
            "مدال وزنه برداری", "وزن برداری",
            "weightlifter", "weightlifting championship",
            "snatch", "clean and jerk",
        ],
    ),

    "powerlifting": _sport(
        "پاورلیفتینگ", "🏋️", "#پاورلیفتینگ",
        [
            "پاورلیفتینگ", "powerlifting",
            "international powerlifting federation",
        ],
        [
            "پاورلیفت", "اسکوات", "ددلیفت",
            "پرس سینه", "مسابقات پاورلیفتینگ",
            "قهرمانی پاورلیفتینگ", "powerlifter",
            "powerlifting championship",
            "squat", "deadlift", "bench press",
        ],
    ),

    "bodybuilding": _sport(
        "پرورش اندام", "💪", "#پرورش_اندام",
        [
            "پرورش اندام", "بدنسازی قهرمانی",
            "bodybuilding", "ifbb",
        ],
        [
            "بدنساز", "بدنسازی حرفه ای",
            "بدنسازی حرفه‌ای", "فیزیک کلاسیک",
            "فیزیک مردان", "فیزیک زنان",
            "مستر المپیا", "مسترالمپیا",
            "مسابقات پرورش اندام", "قهرمانی پرورش اندام",
            "bodybuilder", "mr olympia",
            "classic physique", "men's physique",
        ],
    ),

    "armwrestling": _sport(
        "مچ‌اندازی", "💪", "#مچ_اندازی",
        [
            "مچ اندازی", "مچ‌اندازی",
            "arm wrestling", "armwrestling",
        ],
        [
            "مچ انداز", "مچ‌انداز",
            "مسابقات مچ اندازی", "قهرمانی مچ اندازی",
            "arm wrestler", "arm wrestling championship",
        ],
    ),

    # ---------------------------------------------------------
    # دوومیدانی و ورزش‌های استقامتی
    # ---------------------------------------------------------

    "athletics": _sport(
        "دوومیدانی", "🏃", "#دوومیدانی",
        [
            "دوومیدانی", "athletics",
            "world athletics",
            "track and field",
        ],
        [
            "دو سرعت", "دو نیمه استقامت",
            "دو استقامت", "پرش طول",
            "پرش ارتفاع", "پرش سه گام",
            "پرش با نیزه", "پرتاب دیسک",
            "پرتاب نیزه", "پرتاب وزنه",
            "دو ۱۰۰ متر", "دو ۲۰۰ متر",
            "دو ۴۰۰ متر", "دو ۸۰۰ متر",
            "دو ۱۵۰۰ متر", "دو ۵۰۰۰ متر",
            "دو ۱۰۰۰۰ متر", "مانع دوومیدانی",
            "مسابقات دوومیدانی", "قهرمانی دوومیدانی",
            "athletics championship", "track and field",
            "long jump", "high jump", "pole vault",
            "triple jump", "discus throw",
            "javelin throw", "shot put",
            "100 metres", "200 metres",
            "400 metres", "hurdles",
        ],
    ),

    "marathon": _sport(
        "ماراتن", "🏃", "#ماراتن",
        [
            "ماراتن", "marathon",
            "world marathon majors",
        ],
        [
            "نیمه ماراتن", "دو ماراتن",
            "مسابقه ماراتن", "ماراتن شهری",
            "دونده ماراتن", "رکورد ماراتن",
            "half marathon", "marathon runner",
            "marathon race", "ultra marathon",
        ],
    ),

    "triathlon": _sport(
        "سه‌گانه", "🏊", "#سه_گانه",
        [
            "سه گانه", "سه‌گانه",
            "triathlon", "world triathlon",
        ],
        [
            "مسابقات سه گانه", "قهرمانی سه گانه",
            "ورزش سه گانه", "دوگانه ورزشی",
            "triathlete", "triathlon championship",
            "ironman triathlon",
        ],
    ),

    # ---------------------------------------------------------
    # ورزش‌های آبی
    # ---------------------------------------------------------

    "swimming": _sport(
        "شنا", "🏊", "#شنا",
        [
            "شنا قهرمانی", "شناگران",
            "swimming", "world aquatics",
            "fina swimming",
        ],
        [
            "مسابقات شنا", "قهرمانی شنا",
            "تیم ملی شنا", "شناگر",
            "شنای آزاد", "شنای کرال",
            "شنای پروانه", "شنای قورباغه",
            "شنای پشت", "شنای مختلط",
            "رکورد شنا", "مدال شنا",
            "swimmer", "swimming championship",
            "freestyle swimming", "butterfly swimming",
            "breaststroke", "backstroke",
            "individual medley",
        ],
    ),

    "diving": _sport(
        "شیرجه", "🤿", "#شیرجه",
        [
            "شیرجه", "diving",
            "world aquatics diving",
        ],
        [
            "شیرجه از تخته", "شیرجه از سکو",
            "مسابقات شیرجه", "قهرمانی شیرجه",
            "شیرجه هماهنگ", "شیرجه دو نفره",
            "diving championship", "springboard diving",
            "platform diving", "synchronized diving",
        ],
    ),

    "artistic_swimming": _sport(
        "شنای هنری", "🏊", "#شنای_هنری",
        [
            "شنای هنری", "artistic swimming",
            "synchronized swimming",
        ],
        [
            "مسابقات شنای هنری", "قهرمانی شنای هنری",
            "تیم شنای هنری", "artistic swimming team",
            "artistic swimming championship",
        ],
    ),

    "rowing": _sport(
        "روئینگ", "🚣", "#روئینگ",
        [
            "روئینگ", "rowing",
            "world rowing",
        ],
        [
            "قایقرانی روئینگ", "تیم روئینگ",
            "مسابقات روئینگ", "قهرمانی روئینگ",
            "قایقران روئینگ", "rowing team",
            "rowing championship", "rower",
        ],
    ),

    "canoeing": _sport(
        "کانو و کایاک", "🛶", "#کانو_کایاک",
        [
            "کانو", "کایاک", "canoeing",
            "kayaking", "canoe sprint",
            "canoe slalom", "icf canoe",
        ],
        [
            "قایقرانی کانو", "قایقرانی کایاک",
            "تیم ملی کانو", "مسابقات کانو",
            "مسابقات کایاک", "کانو اسلالوم",
            "کانو سرعت", "قایقران کانو",
            "canoe sprint", "canoe slalom",
            "kayak sprint", "kayak athlete",
        ],
    ),

    "sailing": _sport(
        "قایقرانی بادبانی", "⛵", "#قایقرانی_بادبانی",
        [
            "قایقرانی بادبانی", "sailing",
            "world sailing",
        ],
        [
            "مسابقات بادبانی", "قهرمانی بادبانی",
            "قایقران بادبانی", "قایق بادبانی",
            "بادبانی المپیک", "sailing championship",
            "sailor", "sailing competition",
        ],
    ),

    "surfing": _sport(
        "موج‌سواری", "🏄", "#موج_سواری",
        [
            "موج سواری", "موج‌سواری",
            "surfing", "world surfing league",
        ],
        [
            "موج سوار", "موج‌سوار",
            "مسابقات موج سواری", "قهرمانی موج سواری",
            "surfboard", "surfer",
            "surfing championship",
        ],
    ),

    "waterski": _sport(
        "اسکی روی آب", "🌊", "#اسکی_روی_آب",
        [
            "اسکی روی آب", "water skiing",
            "waterski", "wakeboarding",
        ],
        [
            "مسابقات اسکی روی آب", "قهرمانی اسکی روی آب",
            "اسکی روی آب کابلی", "اسکی روی آب سرعت",
            "water ski championship", "wakeboard competition",
        ],
    ),

    "lifesaving": _sport(
        "نجات غریق", "🛟", "#نجات_غریق",
        [
            "نجات غریق ورزشی", "sport lifesaving",
            "lifesaving sport",
        ],
        [
            "مسابقات نجات غریق", "قهرمانی نجات غریق",
            "نجات غریق ساحلی", "lifesaving championship",
            "lifesaving competition",
        ],
    ),

    # ---------------------------------------------------------
    # دوچرخه‌سواری و موتوراسپرت
    # ---------------------------------------------------------

    "cycling": _sport(
        "دوچرخه‌سواری", "🚴", "#دوچرخه_سواری",
        [
            "دوچرخه سواری", "دوچرخه‌سواری",
            "cycling", "uci cycling",
            "tour de france", "giro d'italia",
            "vuelta a espana",
        ],
        [
            "دوچرخه سوار", "دوچرخه‌سوار",
            "مسابقات دوچرخه سواری", "قهرمانی دوچرخه سواری",
            "دوچرخه سواری جاده", "دوچرخه سواری پیست",
            "دوچرخه سواری کوهستان", "بی ام ایکس",
            "bmx racing", "mountain biking",
            "track cycling", "road cycling",
            "cycling championship", "cyclist",
            "tour de france", "paris roubaix",
            "uci world championships",
        ],
    ),

    "formula1": _sport(
        "فرمول یک", "🏎️", "#فرمول_یک",
        [
            "فرمول یک", "فرمول۱", "formula one",
            "formula 1", "f1",
            "fia formula one world championship",
        ],
        [
            "گرندپری", "گرند پری",
            "مسابقات فرمول یک", "قهرمانی فرمول یک",
            "راننده فرمول یک", "تیم فرمول یک",
            "پیست فرمول یک", "جایزه بزرگ",
            "مک لارن", "مکلارن",
            "ردبول ریسینگ", "فراری فرمول یک",
            "مرسدس فرمول یک",
            "formula one driver", "formula one team",
            "formula one race", "formula one championship",
            "grand prix", "pit stop", "pole position",
            "formula one qualifying",
        ],
    ),

    "motogp": _sport(
        "موتوجی‌پی", "🏍️", "#موتوجی_پی",
        [
            "موتوجی پی", "موتوجی‌پی",
            "motogp", "moto gp",
            "fim motogp",
        ],
        [
            "موتو جی پی", "مسابقات موتوجی پی",
            "قهرمانی موتوجی پی", "راننده موتوجی پی",
            "موتورسوار موتوجی پی", "موتو۲",
            "موتو۳", "moto2", "moto3",
            "motogp rider", "motogp race",
            "motogp championship",
        ],
    ),

    "motorsport": _sport(
        "اتومبیل‌رانی و موتوراسپرت", "🏁", "#موتوراسپرت",
        [
            "موتوراسپرت", "motorsport",
            "nascar", "world rally championship",
            "wrc", "indycar",
            "world endurance championship",
        ],
        [
            "اتومبیلرانی", "اتومبیل‌رانی",
            "مسابقات اتومبیلرانی", "رالی",
            "مسابقات رالی", "راننده رالی",
            "قهرمانی رالی", "مسابقات ناسکار",
            "مسابقات ایندی کار", "مسابقات استقامت خودرو",
            "rally racing", "rally driver",
            "nascar race", "indycar race",
            "endurance racing", "racing driver",
            "motorsport championship",
        ],
    ),

    # ---------------------------------------------------------
    # ورزش‌های زمستانی
    # ---------------------------------------------------------

    "skiing": _sport(
        "اسکی", "⛷️", "#اسکی",
        [
            "اسکی", "skiing",
            "fIS skiing", "international ski federation",
        ],
        [
            "اسکی آلپاین", "اسکی صحرانوردی",
            "اسکی آزاد", "اسکی پرش",
            "اسکی سرعت", "مسابقات اسکی",
            "قهرمانی اسکی", "اسکی باز",
            "اسکی‌باز", "ski jumper",
            "alpine skiing", "cross country skiing",
            "freestyle skiing", "ski jumping",
            "ski championship",
        ],
    ),

    "snowboarding": _sport(
        "اسنوبرد", "🏂", "#اسنوبرد",
        [
            "اسنوبرد", "snowboarding",
        ],
        [
            "اسنوبردباز", "مسابقات اسنوبرد",
            "قهرمانی اسنوبرد", "اسنوبرد کراس",
            "snowboarder", "snowboard championship",
            "snowboard cross", "halfpipe snowboarding",
        ],
    ),

    "biathlon": _sport(
        "بیاتلون", "🎿", "#بیاتلون",
        [
            "بیاتلون", "biathlon",
            "international biathlon union",
        ],
        [
            "مسابقات بیاتلون", "قهرمانی بیاتلون",
            "تیراندازی و اسکی", "biathlon championship",
            "biathlete",
        ],
    ),

    "ice_skating": _sport(
        "اسکیت روی یخ", "⛸️", "#اسکیت_روی_یخ",
        [
            "اسکیت روی یخ", "ice skating",
            "figure skating", "speed skating",
        ],
        [
            "اسکیت نمایشی", "اسکیت سرعت",
            "اسکیت روی یخ سرعت", "رقص روی یخ",
            "مسابقات اسکیت روی یخ", "قهرمانی اسکیت",
            "figure skater", "speed skater",
            "figure skating championship",
            "short track speed skating",
        ],
    ),

    "curling": _sport(
        "کرلینگ", "🥌", "#کرلینگ",
        [
            "کرلینگ", "curling",
            "world curling federation",
        ],
        [
            "تیم کرلینگ", "مسابقات کرلینگ",
            "قهرمانی کرلینگ", "curling team",
            "curling championship",
        ],
    ),

    "bobsleigh": _sport(
        "بابسلد", "🛷", "#بابسلد",
        [
            "بابسلد", "bobsleigh", "bobsled",
        ],
        [
            "مسابقات بابسلد", "قهرمانی بابسلد",
            "تیم بابسلد", "bobsleigh team",
            "bobsleigh championship",
        ],
    ),

    "skeleton": _sport(
        "اسکلتون", "🛷", "#اسکلتون",
        [
            "اسکلتون", "skeleton sport",
        ],
        [
            "مسابقات اسکلتون", "قهرمانی اسکلتون",
            "skeleton racing", "skeleton athlete",
        ],
    ),

    "luge": _sport(
        "لوژ", "🛷", "#لوژ",
        [
            "لوژ", "luge",
        ],
        [
            "مسابقات لوژ", "قهرمانی لوژ",
            "luge athlete", "luge championship",
        ],
    ),

    "ski_mountaineering": _sport(
        "اسکی کوهستان", "⛷️", "#اسکی_کوهستان",
        [
            "اسکی کوهستان", "ski mountaineering",
            "skimo",
        ],
        [
            "مسابقات اسکی کوهستان", "قهرمانی اسکی کوهستان",
            "ski mountaineering championship",
        ],
    ),

    # ---------------------------------------------------------
    # ژیمناستیک و مهارت‌های بدنی
    # ---------------------------------------------------------

    "gymnastics": _sport(
        "ژیمناستیک", "🤸", "#ژیمناستیک",
        [
            "ژیمناستیک", "gymnastics",
            "international gymnastics federation",
            "fig gymnastics",
        ],
        [
            "ژیمناست", "ژیمناستیک هنری",
            "ژیمناستیک ریتمیک", "ژیمناستیک ترامپولین",
            "ژیمناستیک آکروباتیک", "ژیمناستیک ایروبیک",
            "مسابقات ژیمناستیک", "قهرمانی ژیمناستیک",
            "تیم ملی ژیمناستیک", "مدال ژیمناستیک",
            "gymnast", "artistic gymnastics",
            "rhythmic gymnastics", "trampoline gymnastics",
            "acrobatic gymnastics", "aerobic gymnastics",
            "gymnastics championship",
        ],
    ),

    "trampoline": _sport(
        "ترامپولین", "🤸", "#ترامپولین",
        [
            "ترامپولین", "trampoline",
            "trampoline gymnastics",
        ],
        [
            "مسابقات ترامپولین", "قهرمانی ترامپولین",
            "تیم ترامپولین", "trampoline athlete",
            "trampoline championship",
        ],
    ),

    "sport_climbing": _sport(
        "سنگ‌نوردی", "🧗", "#سنگ_نوردی",
        [
            "سنگ نوردی", "سنگ‌نوردی",
            "sport climbing", "ifsc climbing",
        ],
        [
            "سنگ نورد", "سنگ‌نورد",
            "صعود سرعت", "صعود سرطناب",
            "بولدرینگ", "مسابقات سنگ نوردی",
            "قهرمانی سنگ نوردی", "تیم ملی سنگ نوردی",
            "speed climbing", "lead climbing",
            "bouldering", "climbing championship",
            "sport climber",
        ],
    ),

    "sport_aerobics": _sport(
        "ایروبیک ورزشی", "🤸", "#ایروبیک_ورزشی",
        [
            "ایروبیک ورزشی", "sport aerobics",
            "aerobic gymnastics",
        ],
        [
            "مسابقات ایروبیک ورزشی", "قهرمانی ایروبیک ورزشی",
            "sport aerobics championship",
        ],
    ),

    "dance_sport": _sport(
        "رقص ورزشی", "💃", "#رقص_ورزشی",
        [
            "رقص ورزشی", "dance sport",
            "dancesport",
        ],
        [
            "مسابقات رقص ورزشی", "قهرمانی رقص ورزشی",
            "رقص سالنی ورزشی", "رقص استاندارد",
            "رقص لاتین", "dancesport championship",
            "latin dance sport", "ballroom dance sport",
        ],
    ),

    # ---------------------------------------------------------
    # دقت، هدف‌گیری و ورزش‌های فکری
    # ---------------------------------------------------------

    "archery": _sport(
        "تیراندازی با کمان", "🏹", "#تیراندازی_با_کمان",
        [
            "تیراندازی با کمان", "archery",
            "world archery",
        ],
        [
            "کماندار", "تیم ملی تیراندازی با کمان",
            "مسابقات تیراندازی با کمان",
            "قهرمانی تیراندازی با کمان",
            "کمان ریکرو", "کمان کامپوند",
            "archer", "archery championship",
            "recurve archery", "compound archery",
        ],
    ),

    "shooting": _sport(
        "تیراندازی", "🎯", "#تیراندازی",
        [
            "تیراندازی ورزشی", "sport shooting",
            "shooting sport", "issf shooting",
        ],
        [
            "تیراندازی با تفنگ", "تیراندازی با تپانچه",
            "تیراندازی اهداف پروازی", "تیراندازی تراپ",
            "تیراندازی اسکیت", "تیرانداز ورزشی",
            "مسابقات تیراندازی", "قهرمانی تیراندازی",
            "تیم ملی تیراندازی", "مدال تیراندازی",
            "rifle shooting", "pistol shooting",
            "trap shooting", "skeet shooting",
            "shooting championship", "sport shooter",
        ],
    ),

    "golf": _sport(
        "گلف", "⛳", "#گلف",
        [
            "گلف", "golf",
            "pga tour", "lpga tour",
            "ryder cup",
        ],
        [
            "گلف باز", "گلف‌باز",
            "مسابقات گلف", "قهرمانی گلف",
            "تورنمنت گلف", "زمین گلف",
            "بازیکن گلف", "golf player",
            "golf tournament", "golf championship",
            "masters tournament", "the open championship",
        ],
    ),

    "billiards": _sport(
        "بیلیارد", "🎱", "#بیلیارد",
        [
            "بیلیارد", "billiards",
            "snooker", "world snooker",
            "pool billiards",
        ],
        [
            "اسنوکر", "پاکت بیلیارد",
            "بیلیارد سه بال", "بیلیارد انگلیسی",
            "مسابقات اسنوکر", "قهرمانی اسنوکر",
            "بازیکن اسنوکر", "توپ سیاه اسنوکر",
            "snooker player", "snooker championship",
            "nine ball", "nine-ball",
            "eight ball", "eight-ball",
            "carom billiards", "cue sports",
        ],
    ),

    "bowling": _sport(
        "بولینگ", "🎳", "#بولینگ",
        [
            "بولینگ", "bowling",
            "world bowling",
        ],
        [
            "بازیکن بولینگ", "مسابقات بولینگ",
            "قهرمانی بولینگ", "لیگ بولینگ",
            "bowling player", "bowling championship",
            "ten pin bowling",
        ],
    ),

    "darts": _sport(
        "دارت", "🎯", "#دارت",
        [
            "دارت", "darts",
            "professional darts corporation",
            "pdc darts",
        ],
        [
            "بازیکن دارت", "مسابقات دارت",
            "قهرمانی دارت", "لیگ دارت",
            "darts player", "darts championship",
            "world darts championship",
        ],
    ),

    "chess": _sport(
        "شطرنج", "♟️", "#شطرنج",
        [
            "شطرنج", "chess",
            "fide", "world chess championship",
        ],
        [
            "شطرنج باز", "شطرنج‌باز",
            "استاد بزرگ شطرنج", "گرندمستر",
            "مسابقات شطرنج", "قهرمانی شطرنج",
            "تیم ملی شطرنج", "المپیاد شطرنج",
            "رپید", "بلیتز", "شطرنج سریع",
            "شطرنج برق آسا", "شطرنج برق‌آسا",
            "chess player", "grandmaster",
            "chess championship", "chess olympiad",
            "rapid chess", "blitz chess",
            "classical chess",
        ],
    ),

    "bridge": _sport(
        "بریج", "🃏", "#بریج",
        [
            "بریج ورزشی", "contract bridge",
            "world bridge federation",
        ],
        [
            "مسابقات بریج", "قهرمانی بریج",
            "تیم بریج", "bridge championship",
            "bridge tournament",
        ],
    ),

    # ---------------------------------------------------------
    # ورزش‌های چندرشته‌ای و سوارکاری
    # ---------------------------------------------------------

    "modern_pentathlon": _sport(
        "پنج‌گانه مدرن", "🏅", "#پنج_گانه_مدرن",
        [
            "پنج گانه مدرن", "پنج‌گانه مدرن",
            "modern pentathlon",
            "union internationale de pentathlon moderne",
        ],
        [
            "مسابقات پنج گانه مدرن", "قهرمانی پنج گانه مدرن",
            "modern pentathlon championship",
            "pentathlete",
        ],
    ),

    "equestrian": _sport(
        "سوارکاری", "🏇", "#سوارکاری",
        [
            "سوارکاری", "equestrian",
            "fei equestrian",
            "international equestrian federation",
        ],
        [
            "سوارکار", "مسابقات سوارکاری",
            "قهرمانی سوارکاری", "پرش با اسب",
            "درساژ", "سه روزه سوارکاری",
            "تیم ملی سوارکاری", "اسب سواری ورزشی",
            "equestrian sport", "show jumping",
            "dressage", "eventing",
            "equestrian championship",
        ],
    ),

    "polo": _sport(
        "چوگان", "🐎", "#چوگان",
        [
            "چوگان", "چوگان‌بازی",
            "equestrian polo", "international polo federation",
        ],
        [
            "مسابقات چوگان", "قهرمانی چوگان",
            "تیم چوگان", "بازیکن چوگان",
            "polo tournament", "polo championship",
            "polo player",
        ],
    ),

    # ---------------------------------------------------------
    # ورزش‌های ویژه و نوظهور
    # ---------------------------------------------------------

    "orienteering": _sport(
        "جهت‌یابی ورزشی", "🧭", "#جهت_یابی",
        [
            "جهت یابی ورزشی", "جهت‌یابی ورزشی",
            "orienteering",
        ],
        [
            "مسابقات جهت یابی", "قهرمانی جهت یابی",
            "orienteering championship",
            "orienteering athlete",
        ],
    ),

    "air_sports": _sport(
        "ورزش‌های هوایی", "🪂", "#ورزش_های_هوایی",
        [
            "ورزش های هوایی", "ورزش‌های هوایی",
            "air sports", "air sports federation",
        ],
        [
            "چتربازی ورزشی", "پاراموتور",
            "پارگلایدر", "هنگ گلایدر",
            "مسابقات چتربازی", "مسابقات پاراگلایدر",
            "skydiving competition", "paragliding competition",
            "hang gliding", "paramotoring",
        ],
    ),

    "fishing_sport": _sport(
        "ماهیگیری ورزشی", "🎣", "#ماهیگیری_ورزشی",
        [
            "ماهیگیری ورزشی", "sport fishing",
            "competitive fishing",
        ],
        [
            "مسابقات ماهیگیری", "قهرمانی ماهیگیری",
            "ماهیگیری رقابتی", "sport fishing championship",
            "competitive angling",
        ],
    ),

    "bodyboard": _sport(
        "بادی‌بورد", "🏄", "#بادی_بورد",
        [
            "بادی بورد", "بادی‌بورد",
            "bodyboarding", "bodyboard",
        ],
        [
            "مسابقات بادی بورد", "قهرمانی بادی بورد",
            "bodyboard championship",
            "bodyboarding competition",
        ],
    ),

    "boccia": _sport(
        "بوچیا", "♿", "#بوچیا",
        [
            "بوچیا", "boccia",
            "world boccia",
        ],
        [
            "بوچیای پارالمپیک", "مسابقات بوچیا",
            "قهرمانی بوچیا", "ورزشکار بوچیا",
            "boccia athlete", "boccia championship",
            "paralympic boccia",
        ],
    ),

    # ---------------------------------------------------------
    # ورزش‌های پارالمپیکی
    # ---------------------------------------------------------

    "para_sports": _sport(
        "ورزش‌های پارالمپیکی", "♿", "#پارالمپیک",
        [
            "پارالمپیک", "پارالمپیکی",
            "paralympic", "paralympics",
            "paralympic games",
        ],
        [
            "ورزشکار پارالمپیکی", "ورزشکار معلول",
            "ورزشکاران دارای معلولیت",
            "بازی های پارالمپیک", "بازی‌های پارالمپیک",
            "مسابقات پارالمپیک", "مدال پارالمپیک",
            "رکورد پارالمپیک", "تیم ملی پارالمپیک",
            "پارادوومیدانی", "پارادوچرخه سواری",
            "پارادوچرخه‌سواری", "پاراشنا",
            "پاراتکواندو", "پاراکانو",
            "پاراروئینگ", "پارابدمینتون",
            "بسکتبال با ویلچر", "راگبی با ویلچر",
            "تنیس با ویلچر", "فوتبال نابینایان",
            "گلبال", "والیبال نشسته",
            "para athletics", "para cycling",
            "para swimming", "para taekwondo",
            "para canoe", "para rowing",
            "para badminton", "wheelchair basketball",
            "wheelchair rugby", "wheelchair tennis",
            "blind football", "goalball",
            "sitting volleyball", "paralympic sport",
            "paralympic athlete", "paralympic championship",
        ],
    ),
}


# -------------------------------------------------------------
# نام‌های جایگزین رشته‌ها
#
# این دیکشنری برای هماهنگی detector.py و تشخیص source hints است.
# استفاده از مخفف‌های کوتاه و مبهم به‌عنوان alias مستقل توصیه نمی‌شود.
# -------------------------------------------------------------

SPORT_ALIASES: Dict[str, List[str]] = {
    "football": [
        "soccer", "فوتبال", "فوتبال مردان", "فوتبال زنان",
    ],
    "basketball": [
        "بسکتبال", "basketball", "nba", "fiba",
    ],
    "volleyball": [
        "والیبال", "volleyball", "beach volleyball",
    ],
    "handball": [
        "هندبال", "handball",
    ],
    "futsal": [
        "فوتسال", "futsal",
    ],
    "rugby": [
        "راگبی", "rugby union", "rugby league",
    ],
    "american_football": [
        "فوتبال آمریکایی", "american football",
    ],
    "baseball": [
        "بیسبال", "baseball",
    ],
    "softball": [
        "سافتبال", "softball",
    ],
    "hockey": [
        "هاکی روی چمن", "field hockey",
    ],
    "ice_hockey": [
        "هاکی روی یخ", "ice hockey",
    ],
    "water_polo": [
        "واترپلو", "water polo",
    ],
    "tennis": [
        "تنیس", "tennis",
    ],
    "table_tennis": [
        "تنیس روی میز", "پینگ پنگ", "table tennis",
    ],
    "badminton": [
        "بدمینتون", "badminton",
    ],
    "squash": [
        "اسکواش", "squash",
    ],
    "padel": [
        "پدل", "padel",
    ],
    "wrestling": [
        "کشتی", "wrestling", "freestyle wrestling",
        "greco roman wrestling",
    ],
    "boxing": [
        "بوکس", "boxing",
    ],
    "mma": [
        "هنرهای رزمی ترکیبی", "mixed martial arts", "ufc",
    ],
    "taekwondo": [
        "تکواندو", "taekwondo",
    ],
    "karate": [
        "کاراته", "karate",
    ],
    "judo": [
        "جودو", "judo",
    ],
    "fencing": [
        "شمشیربازی", "fencing",
    ],
    "kickboxing": [
        "کیک بوکسینگ", "کیک‌بوکسینگ", "kickboxing",
    ],
    "muay_thai": [
        "موی تای", "موی‌تای", "muay thai",
    ],
    "wushu": [
        "ووشو", "wushu", "ساندا", "تالو",
    ],
    "ju_jitsu": [
        "جوجیتسو", "jiu jitsu", "ju jitsu",
    ],
    "sambo": [
        "سامبو", "sambo",
    ],
    "sumo": [
        "سومو", "sumo",
    ],
    "weightlifting": [
        "وزنه برداری", "وزنه‌برداری", "weightlifting",
    ],
    "powerlifting": [
        "پاورلیفتینگ", "powerlifting",
    ],
    "bodybuilding": [
        "پرورش اندام", "بدنسازی", "bodybuilding",
    ],
    "armwrestling": [
        "مچ اندازی", "مچ‌اندازی", "arm wrestling",
    ],
    "athletics": [
        "دوومیدانی", "athletics", "track and field",
    ],
    "marathon": [
        "ماراتن", "marathon",
    ],
    "triathlon": [
        "سه گانه", "سه‌گانه", "triathlon",
    ],
    "swimming": [
        "شنا", "swimming",
    ],
    "diving": [
        "شیرجه", "diving",
    ],
    "rowing": [
        "روئینگ", "rowing",
    ],
    "canoeing": [
        "کانو", "کایاک", "canoeing", "kayaking",
    ],
    "sailing": [
        "قایقرانی بادبانی", "sailing",
    ],
    "surfing": [
        "موج سواری", "موج‌سواری", "surfing",
    ],
    "cycling": [
        "دوچرخه سواری", "دوچرخه‌سواری", "cycling",
    ],
    "formula1": [
        "فرمول یک", "فرمول۱", "formula one",
        "formula 1", "f1",
    ],
    "motogp": [
        "موتوجی پی", "موتوجی‌پی", "motogp",
    ],
    "motorsport": [
        "موتوراسپرت", "motorsport", "nascar", "wrc",
    ],
    "skiing": [
        "اسکی", "skiing",
    ],
    "snowboarding": [
        "اسنوبرد", "snowboarding",
    ],
    "biathlon": [
        "بیاتلون", "biathlon",
    ],
    "ice_skating": [
        "اسکیت روی یخ", "ice skating", "figure skating",
    ],
    "curling": [
        "کرلینگ", "curling",
    ],
    "gymnastics": [
        "ژیمناستیک", "gymnastics",
    ],
    "trampoline": [
        "ترامپولین", "trampoline",
    ],
    "sport_climbing": [
        "سنگ نوردی", "سنگ‌نوردی", "sport climbing",
    ],
    "archery": [
        "تیراندازی با کمان", "archery",
    ],
    "shooting": [
        "تیراندازی ورزشی", "sport shooting",
    ],
    "golf": [
        "گلف", "golf",
    ],
    "billiards": [
        "بیلیارد", "billiards", "snooker",
    ],
    "bowling": [
        "بولینگ", "bowling",
    ],
    "darts": [
        "دارت", "darts",
    ],
    "chess": [
        "شطرنج", "chess",
    ],
    "esports": [
        "ورزش الکترونیک", "esports", "e-sports",
    ],
    "modern_pentathlon": [
        "پنج گانه مدرن", "پنج‌گانه مدرن",
        "modern pentathlon",
    ],
    "equestrian": [
        "سوارکاری", "equestrian",
    ],
    "polo": [
        "چوگان", "equestrian polo",
    ],
    "kabaddi": [
        "کبدی", "kabaddi",
    ],
    "sepaktakraw": [
        "سپک تاکرا", "سپک‌تاکرا", "sepak takraw",
    ],
    "teqball": [
        "تکبال", "teqball",
    ],
    "boccia": [
        "بوچیا", "boccia",
    ],
    "para_sports": [
        "پارالمپیک", "paralympic", "paralympics",
    ],
}


# -------------------------------------------------------------
# کنترل سازگاری اولیه ساختار در زمان import
# -------------------------------------------------------------

_REQUIRED_FIELDS = {
    "name",
    "emoji",
    "hashtag",
    "strong_keywords",
    "keywords",
}

for _sport_id, _data in SPORTS.items():
    _missing = _REQUIRED_FIELDS.difference(_data)
    if _missing:
        raise ValueError(
            f"Invalid sport definition '{_sport_id}': "
            f"missing fields {sorted(_missing)}"
        )

    if not isinstance(_data["strong_keywords"], list):
        raise TypeError(
            f"strong_keywords must be a list: {_sport_id}"
        )

    if not isinstance(_data["keywords"], list):
        raise TypeError(
            f"keywords must be a list: {_sport_id}"
        )

    if not _data["name"] or not _data["hashtag"]:
        raise ValueError(
            f"Empty name or hashtag for sport: {_sport_id}"
        )

# بررسی اینکه aliasها به رشته تعریف‌نشده اشاره نکنند.
for _sport_id in SPORT_ALIASES:
    if _sport_id not in SPORTS:
        raise ValueError(
            f"Alias references unknown sport: {_sport_id}"
        )
