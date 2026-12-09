
"""
Sport Keywords
Comprehensive multilingual sports detection dictionary for KhabarF24.

ساختار هر رشته:
- name: نام فارسی
- emoji: ایموجی
- hashtag: هشتگ
- strong_keywords: نشانه‌های قوی و اختصاصی رشته
- keywords: اصطلاحات تخصصی، مسابقات و واژگان مرتبط

نکته:
این فایل فقط رشته ورزشی را تشخیص می‌دهد.
اهمیت مسابقه و ارزش خبری باید در ImportanceScorer تعیین شود.
"""

SPORTS = {

    # ----------------------------------------------------------
    # ورزش‌های اصلی و تیمی
    # ----------------------------------------------------------

    "football": {
        "name": "فوتبال",
        "emoji": "⚽",
        "hashtag": "#فوتبال",
        "strong_keywords": [
            "football", "soccer", "fifa", "uefa",
            "premier league", "la liga", "serie a",
            "bundesliga", "ligue 1", "champions league",
            "europa league", "conference league",
            "world cup", "afc asian cup",
            "فوتبال", "جام جهانی فوتبال", "یوفا", "فیفا",
            "لیگ قهرمانان اروپا", "لیگ اروپا",
            "لالیگا", "بوندسلیگا", "سری آ",
            "پریمیرلیگ", "لیگ برتر فوتبال",
            "لیگ برتر خلیج فارس",
            "real madrid", "fc barcelona",
            "manchester united", "man utd",
            "manchester city", "man city",
            "liverpool fc", "arsenal fc", "chelsea fc",
            "tottenham hotspur", "bayern munich",
            "juventus", "inter milan", "ac milan",
            "paris saint-germain", "psg",
            "atletico madrid", "borussia dortmund",
            "پرسپولیس", "استقلال تهران", "سپاهان",
            "تراکتور", "ذوب آهن", "گل گهر",
        ],
        "keywords": [
            "footballer", "footballers", "soccer player",
            "penalty", "penalty shootout", "offside",
            "winger", "midfielder", "striker", "defender",
            "goalkeeper", "centre-back", "full-back",
            "national football team", "call-up",
            "fa cup", "carabao cup", "copa del rey",
            "eredivisie", "primeira liga", "ligue 1",
            "afc champions league", "club world cup",
            "transfer news", "transfer window",
            "release clause", "here we go", "done deal",
            "goal", "goals", "assist", "clean sheet",
            "lineup", "line-up", "starting xi",
            "substitute", "red card", "yellow card",
            "match report", "final score", "fixture",
            "kick-off", "kickoff", "football association",
            "فوتبالی", "فوتبالیست", "فوتبالیست‌ها",
            "پنالتی", "آفساید", "ضربه آزاد",
            "جام حذفی", "سوپرجام فوتبال",
            "لیگ ملت‌های اروپا", "لیگ کنفرانس",
            "هافبک", "مهاجم", "مدافع",
            "دروازه بان", "دروازه‌بان",
            "گلزن", "گلزنی", "پاس گل",
            "فدراسیون فوتبال", "تیم ملی فوتبال",
            "رئال مادرید", "بارسلونا", "اتلتیکو مادرید",
            "منچسترسیتی", "منچستریونایتد",
            "لیورپول", "آرسنال", "چلسی", "تاتنهام",
            "بایرن مونیخ", "دورتموند", "پاری سن ژرمن",
            "پاری‌سن‌ژرمن", "یوونتوس", "اینتر میلان",
            "آث میلان", "میلان",
            "پرسپولیس", "استقلال", "سپاهان",
            "تراکتور", "ذوب‌آهن", "ذوب آهن",
            "گل‌گهر", "گل گهر", "فولاد خوزستان",
            "نساجی مازندران", "فجر سپاسی",
            "مس رفسنجان", "ملوان بندرانزلی",
            "نقل و انتقالات فوتبال",
            "ترکیب اصلی", "ترکیب تیم", "داور فوتبال",
            "سرمربی فوتبال", "کارت قرمز", "کارت زرد",
            "گل به خودی", "ضربات پنالتی",
            "جام ملت‌های آسیا", "جام ملتهای آسیا",
            "لیگ برتر انگلیس", "لیگ برتر اسپانیا",
        ],
    },

    "basketball": {
        "name": "بسکتبال",
        "emoji": "🏀",
        "hashtag": "#بسکتبال",
        "strong_keywords": [
            "basketball", "nba", "fiba", "euroleague",
            "wnba", "بسکتبال", "ان بی ای", "ان‌بی‌ای",
            "لیگ برتر بسکتبال",
        ],
        "keywords": [
            "basketball player", "slam dunk",
            "three-pointer", "three pointer",
            "rebound", "dunk", "free throw",
            "layup", "alley-oop", "shot clock",
            "point guard", "shooting guard",
            "power forward", "center position",
            "basketball championship",
            "ncaa basketball", "eurocup basketball",
            "بسکتبالیست", "لیگ ملی بسکتبال",
            "پرش سه امتیازی", "پرتاب آزاد",
            "ریباند", "دانک", "شوت سه امتیازی",
            "تیم ملی بسکتبال", "فدراسیون بسکتبال",
            "قهرمانی بسکتبال", "جام جهانی بسکتبال",
        ],
    },

    "volleyball": {
        "name": "والیبال",
        "emoji": "🏐",
        "hashtag": "#والیبال",
        "strong_keywords": [
            "volleyball", "fivb", "volleyball nations league",
            "vnl volleyball", "volleyball world",
            "والیبال", "والیبالیست",
            "لیگ ملت های والیبال", "لیگ ملت‌های والیبال",
            "لیگ برتر والیبال",
        ],
        "keywords": [
            "beach volleyball", "indoor volleyball",
            "setter", "spiker", "outside hitter",
            "opposite hitter", "middle blocker",
            "libero", "volleyball serve",
            "volleyball block", "volleyball set",
            "volleyball championship",
            "volleyball world championship",
            "cavb", "cev volleyball", "nor­ceca",
            "والیبال ساحلی", "دفاع روی تور",
            "دریافت کننده قدرتی", "پاسور والیبال",
            "سرعتی زن", "قطر پاسور",
            "تیم ملی والیبال", "فدراسیون والیبال",
            "قهرمانی جهان والیبال",
            "جام ملت های والیبال", "والیبال قهرمانی آسیا",
        ],
    },

    "handball": {
        "name": "هندبال",
        "emoji": "🤾",
        "hashtag": "#هندبال",
        "strong_keywords": [
            "handball", "ihf", "ehf handball",
            "هندبال", "هندبالیست",
            "لیگ برتر هندبال",
        ],
        "keywords": [
            "beach handball", "indoor handball",
            "seven-meter throw", "7-meter throw",
            "handball goalkeeper", "handball world championship",
            "ehf champions league", "handball euro",
            "هندبال ساحلی", "پرتاب هفت متر",
            "هفت متر هندبال", "دروازه بان هندبال",
            "تیم ملی هندبال", "فدراسیون هندبال",
            "قهرمانی جهان هندبال", "جام ملت های هندبال",
        ],
    },

    "futsal": {
        "name": "فوتسال",
        "emoji": "🥅",
        "hashtag": "#فوتسال",
        "strong_keywords": [
            "futsal", "fifa futsal",
            "futsal world cup", "afc futsal",
            "فوتسال", "فوتسالیست",
            "جام جهانی فوتسال",
        ],
        "keywords": [
            "futsal goalkeeper", "futsal league",
            "futsal championship", "futsal national team",
            "futsal asian cup", "futsal champions league",
            "فوتسال آسیا", "لیگ برتر فوتسال",
            "تیم ملی فوتسال", "فدراسیون فوتسال",
            "قهرمانی فوتسال", "دروازه بان فوتسال",
        ],
    },

    "rugby": {
        "name": "راگبی",
        "emoji": "🏉",
        "hashtag": "#راگبی",
        "strong_keywords": [
            "rugby", "world rugby", "six nations rugby",
            "راگبی", "جام جهانی راگبی",
        ],
        "keywords": [
            "rugby union", "rugby league",
            "rugby sevens", "six nations",
            "super rugby", "scrum", "lineout",
            "rugby try", "conversion kick",
            "rugby championship",
            "راگبی هفت نفره", "راگبی پانزده نفره",
            "تیم ملی راگبی", "فدراسیون راگبی",
        ],
    },

    "american_football": {
        "name": "فوتبال آمریکایی",
        "emoji": "🏈",
        "hashtag": "#فوتبال_آمریکایی",
        "strong_keywords": [
            "nfl", "super bowl", "american football",
            "college football", "فوتبال آمریکایی",
            "سوپربول",
        ],
        "keywords": [
            "quarterback", "touchdown", "field goal",
            "linebacker", "wide receiver",
            "running back", "offensive line",
            "defensive line", "nfl draft",
            "american football championship",
            "فوتبال کالج", "لیگ ملی فوتبال آمریکا",
        ],
    },

    "baseball": {
        "name": "بیسبال",
        "emoji": "⚾",
        "hashtag": "#بیسبال",
        "strong_keywords": [
            "baseball", "mlb", "world baseball classic",
            "بیسبال",
        ],
        "keywords": [
            "pitcher", "pitching", "catcher",
            "slugger", "home run", "homer",
            "inning", "innings", "batting",
            "batter", "strikeout", "bullpen",
            "shortstop", "outfielder",
            "baseball world series", "minor league baseball",
            "تیم ملی بیسبال", "فدراسیون بیسبال",
        ],
    },

    "softball": {
        "name": "سافتبال",
        "emoji": "🥎",
        "hashtag": "#سافتبال",
        "strong_keywords": [
            "softball", "wbsc softball", "سافتبال",
        ],
        "keywords": [
            "fastpitch softball", "slowpitch softball",
            "softball world cup", "softball pitcher",
            "سافت بال", "جام جهانی سافتبال",
            "تیم ملی سافتبال",
        ],
    },

    "hockey": {
        "name": "هاکی",
        "emoji": "🏑",
        "hashtag": "#هاکی",
        "strong_keywords": [
            "field hockey", "fih hockey",
            "international hockey federation",
            "هاکی", "هاکی روی چمن",
        ],
        "keywords": [
            "field hockey world cup",
            "hockey champions trophy",
            "hockey pro league",
            "hockey goalkeeper",
            "hockey penalty corner",
            "هاکی سالنی", "هاکی روی چمن",
            "تیم ملی هاکی", "فدراسیون هاکی",
        ],
    },

    "ice_hockey": {
        "name": "هاکی روی یخ",
        "emoji": "🏒",
        "hashtag": "#هاکی_روی_یخ",
        "strong_keywords": [
            "ice hockey", "nhl", "iihf",
            "ice hockey world championship",
            "هاکی روی یخ",
        ],
        "keywords": [
            "stanley cup", "puck", "ice rink",
            "power play", "faceoff", "goaltender",
            "ice hockey league", "hockey playoffs",
            "لیگ ملی هاکی", "جام استنلی",
            "تیم ملی هاکی روی یخ",
        ],
    },

    # ----------------------------------------------------------
    # ورزش‌های راکتی و انفرادی
    # ----------------------------------------------------------

    "tennis": {
        "name": "تنیس",
        "emoji": "🎾",
        "hashtag": "#تنیس",
        "strong_keywords": [
            "tennis", "atp tour", "wta tour",
            "grand slam tennis", "wimbledon",
            "roland garros", "us open tennis",
            "australian open tennis",
            "تنیس", "تنیسور",
        ],
        "keywords": [
            "atp", "wta", "davis cup", "billie jean king cup",
            "tennis masters", "tennis world ranking",
            "break point", "match point",
            "tennis final", "tennis tournament",
            "tennis court", "tennis player",
            "گرند اسلم", "گرنداسلم",
            "جام دیویس", "جام بیلی جین کینگ",
            "رولان گاروس", "ویمبلدون",
            "اوپن استرالیا", "اوپن آمریکا",
            "تنیس آزاد", "رنکینگ تنیس",
            "تنیسور ایرانی", "فدراسیون تنیس",
        ],
    },

    "table_tennis": {
        "name": "تنیس روی میز",
        "emoji": "🏓",
        "hashtag": "#تنیس_روی_میز",
        "strong_keywords": [
            "table tennis", "ping pong",
            "ittf", "world table tennis",
            "تنیس روی میز", "پینگ پنگ", "پینگ‌پنگ",
        ],
        "keywords": [
            "table tennis world championships",
            "table tennis world cup",
            "table tennis player", "table tennis racket",
            "table tennis doubles",
            "پینگ پنگ باز", "پینگ‌پنگ‌باز",
            "تیم ملی تنیس روی میز",
            "فدراسیون تنیس روی میز",
            "قهرمانی تنیس روی میز",
        ],
    },

    "badminton": {
        "name": "بدمینتون",
        "emoji": "🏸",
        "hashtag": "#بدمینتون",
        "strong_keywords": [
            "badminton", "bwf", "badminton world federation",
            "بدمینتون", "بدمینتون باز", "بدمینتون‌باز",
        ],
        "keywords": [
            "shuttlecock", "badminton racket",
            "badminton world tour", "thomas cup",
            "uber cup", "sudirman cup",
            "badminton singles", "badminton doubles",
            "فدراسیون بدمینتون", "تیم ملی بدمینتون",
            "جام توماس", "جام اوبر",
        ],
    },

    "squash": {
        "name": "اسکواش",
        "emoji": "🎾",
        "hashtag": "#اسکواش",
        "strong_keywords": [
            "squash", "world squash",
            "psa squash", "اسکواش",
        ],
        "keywords": [
            "professional squash association",
            "squash world championship",
            "squash player", "squash court",
            "psa world tour", "squash ranking",
            "فدراسیون اسکواش", "تیم ملی اسکواش",
        ],
    },

    "padel": {
        "name": "پدل",
        "emoji": "🎾",
        "hashtag": "#پدل",
        "strong_keywords": [
            "padel", "premier padel", "fip padel",
            "پدل", "ورزش پدل",
        ],
        "keywords": [
            "padel tennis", "padel world championship",
            "padel tour", "international padel federation",
            "بازیکن پدل", "مسابقات پدل",
        ],
    },

    "badminton": {
        "name": "بدمینتون",
        "emoji": "🏸",
        "hashtag": "#بدمینتون",
        "strong_keywords": [
            "badminton", "bwf", "بدمینتون",
        ],
        "keywords": [
            "shuttlecock", "thomas cup", "uber cup",
            "sudirman cup", "بدمینتون باز",
        ],
    },

    # ----------------------------------------------------------
    # ورزش‌های رزمی و مبارزه‌ای
    # ----------------------------------------------------------

    "wrestling": {
        "name": "کشتی",
        "emoji": "🤼",
        "hashtag": "#کشتی",
        "strong_keywords": [
            "wrestling", "uww", "united world wrestling",
            "freestyle wrestling", "greco-roman wrestling",
            "کشتی آزاد", "کشتی فرنگی",
            "کشتی گیر", "کشتی‌گیر",
            "فدراسیون کشتی", "تیم ملی کشتی",
        ],
        "keywords": [
            "world wrestling championships",
            "wrestling world cup", "wrestling olympics",
            "freestyle wrestler", "greco roman",
            "کشتی پهلوانی", "کشتی ساحلی",
            "کشتی با چوخه", "کشتی‌گیران",
            "قهرمانی کشتی جهان", "جام جهانی کشتی",
            "اتحادیه جهانی کشتی",
        ],
    },

    "boxing": {
        "name": "بوکس",
        "emoji": "🥊",
        "hashtag": "#بوکس",
        "strong_keywords": [
            "boxing", "world boxing", "iba boxing",
            "boxer", "بوکس", "بوکسور",
        ],
        "keywords": [
            "knockout", "knock out", "tko",
            "heavyweight boxing", "lightweight boxing",
            "championship bout", "boxing champion",
            "boxing world championships",
            "boxing olympics", "boxing federation",
            "بوکس حرفه ای", "بوکس حرفه‌ای",
            "بوکس آماتور", "مشت زن", "مشت‌زن",
            "مسابقه بوکس", "قهرمانی بوکس",
            "تیم ملی بوکس", "فدراسیون بوکس",
        ],
    },

    "mma": {
        "name": "هنرهای رزمی ترکیبی",
        "emoji": "🥋",
        "hashtag": "#MMA",
        "strong_keywords": [
            "mma", "ufc", "bellator",
            "mixed martial arts",
            "professional fighters league",
            "یو اف سی", "یو‌اف‌سی",
            "هنرهای رزمی ترکیبی",
        ],
        "keywords": [
            "octagon", "submission", "ground and pound",
            "cage fighting", "ufc championship",
            "ufc fight night", "mma fighter",
            "mma championship", "mma bout",
            "وزن سبک ufc", "مبارزه ترکیبی",
            "فایتر", "مسابقات یو اف سی",
        ],
    },

    "taekwondo": {
        "name": "تکواندو",
        "emoji": "🥋",
        "hashtag": "#تکواندو",
        "strong_keywords": [
            "taekwondo", "world taekwondo",
            "wt taekwondo", "تکواندو", "تکواندوکار",
        ],
        "keywords": [
            "taekwondo world championships",
            "taekwondo grand prix",
            "taekwondo olympics", "taekwondo fighter",
            "kyorugi", "poomsae",
            "تکواندوکاران", "پومسه", "کیوروگی",
            "مبارزه تکواندو", "قهرمانی تکواندو جهان",
            "فدراسیون تکواندو", "تیم ملی تکواندو",
        ],
    },

    "karate": {
        "name": "کاراته",
        "emoji": "🥋",
        "hashtag": "#کاراته",
        "strong_keywords": [
            "karate", "world karate federation",
            "wkf", "کاراته", "کاراته‌کا",
        ],
        "keywords": [
            "karateka", "kumite", "kata",
            "karate world championships",
            "karate one", "karate premier league",
            "کومیته", "کاتا", "کاراته کا",
            "قهرمانی کاراته جهان",
            "فدراسیون کاراته", "تیم ملی کاراته",
        ],
    },

    "judo": {
        "name": "جودو",
        "emoji": "🥋",
        "hashtag": "#جودو",
        "strong_keywords": [
            "judo", "ijf", "international judo federation",
            "جودو", "جودوکار",
        ],
        "keywords": [
            "ippon", "judoka", "waza-ari",
            "judo grand slam", "judo grand prix",
            "judo world championships",
            "جودوکاران", "ایپون", "وازاری",
            "قهرمانی جودو جهان",
            "فدراسیون جودو", "تیم ملی جودو",
        ],
    },

    "fencing": {
        "name": "شمشیربازی",
        "emoji": "🤺",
        "hashtag": "#شمشیربازی",
        "strong_keywords": [
            "fencing", "fie fencing",
            "international fencing federation",
            "شمشیربازی", "شمشیرباز",
        ],
        "keywords": [
            "épée", "epee", "foil fencing",
            "sabre fencing", "saber fencing",
            "fencing world championships",
            "fencing grand prix",
            "fencing world cup",
            "شمشیر اپه", "شمشیر فلوره",
            "شمشیر سابر", "اسلحه سابر",
            "اسلحه اپه", "اسلحه فلوره",
            "فدراسیون شمشیربازی",
            "تیم ملی شمشیربازی",
        ],
    },

    "kickboxing": {
        "name": "کیک‌بوکسینگ",
        "emoji": "🥊",
        "hashtag": "#کیک_بوکسینگ",
        "strong_keywords": [
            "kickboxing", "wako kickboxing",
            "کیک بوکسینگ", "کیک‌بوکسینگ",
        ],
        "keywords": [
            "kickboxing world championships",
            "kickboxing fighter", "kickboxing bout",
            "wako", "کیک بوکسور", "کیک‌بوکسور",
            "فدراسیون کیک بوکسینگ",
        ],
    },

    "muay_thai": {
        "name": "موی‌تای",
        "emoji": "🥊",
        "hashtag": "#موی_تای",
        "strong_keywords": [
            "muay thai", "ifma", "موی تای", "موی‌تای",
        ],
        "keywords": [
            "thai boxing", "muaythai world championships",
            "muay thai fighter", "موی تای کار",
            "ورزش موی تای", "قهرمانی موی تای",
        ],
    },

    "wushu": {
        "name": "ووشو",
        "emoji": "🥋",
        "hashtag": "#ووشو",
        "strong_keywords": [
            "wushu", "iwuf", "international wushu federation",
            "ووشو", "ووشوکار",
        ],
        "keywords": [
            "sanda", "taolu", "wushu world championships",
            "wushu kung fu", "ساندا", "تالو",
            "تیم ملی ووشو", "فدراسیون ووشو",
        ],
    },

    "ju_jitsu": {
        "name": "جوجیتسو",
        "emoji": "🥋",
        "hashtag": "#جوجیتسو",
        "strong_keywords": [
            "ju-jitsu", "jiu-jitsu", "jujitsu",
            "jjif", "جوجیتسو", "جیو جیتسو",
        ],
        "keywords": [
            "brazilian jiu-jitsu", "bjj",
            "ju-jitsu world championship",
            "jiu jitsu fighter", "جوجیتسو برزیلی",
            "جیو جیتسو برزیلی", "فدراسیون جوجیتسو",
        ],
    },

    "sambo": {
        "name": "سامبو",
        "emoji": "🥋",
        "hashtag": "#سامبو",
        "strong_keywords": [
            "sambo", "fias", "سامبو",
        ],
        "keywords": [
            "combat sambo", "sport sambo",
            "sambo world championships",
            "سامبو رزمی", "سامبو ورزشی",
            "فدراسیون سامبو",
        ],
    },

    "sumo": {
        "name": "سومو",
        "emoji": "🤼",
        "hashtag": "#سومو",
        "strong_keywords": [
            "sumo", "sumo wrestling", "سومو",
        ],
        "keywords": [
            "grand sumo tournament", "rikishi",
            "yokozuna", "ozeki", "سوموکار",
            "مسابقات سومو",
        ],
    },

    # ----------------------------------------------------------
    # قدرتی و آمادگی جسمانی
    # ----------------------------------------------------------

    "weightlifting": {
        "name": "وزنه‌برداری",
        "emoji": "🏋️",
        "hashtag": "#وزنه_برداری",
        "strong_keywords": [
            "weightlifting", "weightlifter",
            "international weightlifting federation",
            "iwf weightlifting",
            "وزنه‌برداری", "وزنه برداری",
            "وزنه‌بردار", "وزنه بردار",
        ],
        "keywords": [
            "snatch", "clean and jerk",
            "weightlifting world championships",
            "weightlifting world cup",
            "weightlifting olympics",
            "weightlifting record",
            "وزنه بردار فوق سنگین",
            "یک ضرب", "دو ضرب",
            "رکورد وزنه برداری",
            "قهرمانی وزنه برداری جهان",
            "فدراسیون وزنه برداری",
            "تیم ملی وزنه برداری",
        ],
    },

    "powerlifting": {
        "name": "پاورلیفتینگ",
        "emoji": "🏋️",
        "hashtag": "#پاورلیفتینگ",
        "strong_keywords": [
            "powerlifting", "ipf powerlifting",
            "پاورلیفتینگ", "پاور لیفتینگ",
        ],
        "keywords": [
            "squat", "bench press", "deadlift",
            "powerlifting world championships",
            "powerlifter", "raw powerlifting",
            "پاورلیفتر", "اسکوات", "ددلیفت",
            "پرس سینه", "قهرمانی پاورلیفتینگ",
        ],
    },

    "bodybuilding": {
        "name": "بدنسازی",
        "emoji": "💪",
        "hashtag": "#بدنسازی",
        "strong_keywords": [
            "bodybuilding", "ifbb",
            "mr olympia", "مستر المپیا",
            "بدنسازی", "پرورش اندام",
        ],
        "keywords": [
            "bodybuilder", "classic physique",
            "men's physique", "bikini fitness",
            "arnold classic", "bodybuilding championship",
            "فیزیک کلاسیک", "فیزیک مردان",
            "پرورش اندام", "بدنساز",
            "قهرمانی پرورش اندام",
        ],
    },

    "armwrestling": {
        "name": "مچ‌اندازی",
        "emoji": "💪",
        "hashtag": "#مچ_اندازی",
        "strong_keywords": [
            "armwrestling", "arm wrestling",
            "world armwrestling federation",
            "مچ اندازی", "مچ‌اندازی",
        ],
        "keywords": [
            "armwrestler", "arm wrestling championship",
            "waf armwrestling", "مچ انداز",
            "مچ‌انداز", "قهرمانی مچ اندازی",
        ],
    },

    # ----------------------------------------------------------
    # دوومیدانی و ورزش‌های استقامتی
    # ----------------------------------------------------------

    "athletics": {
        "name": "دوومیدانی",
        "emoji": "🏃",
        "hashtag": "#دوومیدانی",
        "strong_keywords": [
            "athletics", "track and field",
            "world athletics", "دوومیدانی",
            "دو و میدانی", "دوومیدانی کار",
        ],
        "keywords": [
            "sprint", "sprinter", "hurdles",
            "long jump", "high jump", "triple jump",
            "pole vault", "shot put", "discus throw",
            "hammer throw", "javelin throw",
            "decathlon", "heptathlon",
            "race walking", "world athletics championships",
            "diamond league athletics",
            "دو سرعت", "دو نیمه استقامت",
            "دو استقامت", "پرش طول", "پرش ارتفاع",
            "پرش سه گام", "پرش با نیزه",
            "پرتاب وزنه", "پرتاب دیسک",
            "پرتاب چکش", "پرتاب نیزه",
            "دهگانه", "هفتگانه",
            "پیاده روی سرعت", "پیاده‌روی سرعت",
            "رکورد دوومیدانی", "قهرمانی دوومیدانی جهان",
            "فدراسیون دوومیدانی",
        ],
    },

    "marathon": {
        "name": "ماراتن",
        "emoji": "🏃",
        "hashtag": "#ماراتن",
        "strong_keywords": [
            "marathon", "world marathon majors",
            "ماراتن", "دوی ماراتن",
        ],
        "keywords": [
            "half marathon", "ultramarathon",
            "ultra marathon", "road running",
            "marathon runner", "boston marathon",
            "london marathon", "berlin marathon",
            "tokyo marathon", "new york city marathon",
            "دو نیمه ماراتن", "اولتراماراتن",
            "دوی جاده", "ماراتن شهری",
        ],
    },

    "triathlon": {
        "name": "سه‌گانه",
        "emoji": "🏊",
        "hashtag": "#سه_گانه",
        "strong_keywords": [
            "triathlon", "world triathlon",
            "itu triathlon", "سه گانه", "سه‌گانه",
            "ورزش سه گانه",
        ],
        "keywords": [
            "ironman triathlon", "triathlon world championship",
            "triathlon series", "duathlon",
            "aquathlon", "triathlete",
            "شنا دوچرخه دو", "مسابقات سه گانه",
            "فدراسیون سه گانه", "سه‌گانه المپیک",
        ],
    },

    # ----------------------------------------------------------
    # ورزش‌های آبی
    # ----------------------------------------------------------

    "swimming": {
        "name": "شنا",
        "emoji": "🏊",
        "hashtag": "#شنا",
        "strong_keywords": [
            "swimming", "world aquatics",
            "world swimming championships",
            "شنا", "شناگر", "فدراسیون شنا",
        ],
        "keywords": [
            "freestyle swimming", "butterfly stroke",
            "backstroke", "breaststroke",
            "individual medley", "swimming relay",
            "open water swimming",
            "swimming world cup", "swimmer",
            "شنای آزاد", "شنای پروانه",
            "شنای کرال پشت", "شنای قورباغه",
            "شنای مختلط", "شنای امدادی",
            "شنای آب های آزاد", "شنای آب‌های آزاد",
            "قهرمانی شنا جهان", "تیم ملی شنا",
        ],
    },

    "diving": {
        "name": "شیرجه",
        "emoji": "🤿",
        "hashtag": "#شیرجه",
        "strong_keywords": [
            "diving", "world aquatics diving",
            "شیرجه", "شیرجه رو", "شیرجه‌رو",
        ],
        "keywords": [
            "springboard diving", "platform diving",
            "synchronized diving", "high diving",
            "diving world cup", "diving championships",
            "شیرجه تخته", "شیرجه سکوی بلند",
            "شیرجه هماهنگ", "قهرمانی شیرجه جهان",
        ],
    },

    "water_polo": {
        "name": "واترپلو",
        "emoji": "🤽",
        "hashtag": "#واترپلو",
        "strong_keywords": [
            "water polo", "world aquatics water polo",
            "واترپلو",
        ],
        "keywords": [
            "water polo world cup",
            "water polo championship",
            "water polo goalkeeper",
            "water polo league",
            "واترپلوی زنان", "واترپلوی مردان",
            "تیم ملی واترپلو", "فدراسیون واترپلو",
        ],
    },

    "artistic_swimming": {
        "name": "شنای هنری",
        "emoji": "🏊",
        "hashtag": "#شنای_هنری",
        "strong_keywords": [
            "artistic swimming", "synchronized swimming",
            "شنای هنری", "شنای موزون",
        ],
        "keywords": [
            "artistic swimming world championships",
            "synchronized swimmer",
            "شنای هماهنگ", "شنای موزون قهرمانی",
        ],
    },

    "rowing": {
        "name": "قایقرانی روئینگ",
        "emoji": "🚣",
        "hashtag": "#روئینگ",
        "strong_keywords": [
            "rowing", "world rowing",
            "fisa rowing", "روئینگ",
            "قایقرانی روئینگ",
        ],
        "keywords": [
            "rowing world championships",
            "rowing world cup", "rowing regatta",
            "single sculls", "double sculls",
            "quadruple sculls", "coxless pair",
            "rowing olympics", "rower",
            "قایقرانی پارویی", "قایق تک نفره",
            "قایق دو نفره", "قایق چهار نفره",
            "تیم ملی روئینگ", "فدراسیون قایقرانی",
        ],
    },

    "canoeing": {
        "name": "کانو و کایاک",
        "emoji": "🛶",
        "hashtag": "#کانو_کایاک",
        "strong_keywords": [
            "canoeing", "canoe sprint",
            "canoe slalom", "international canoe federation",
            "icf canoe", "کانو", "کایاک",
        ],
        "keywords": [
            "canoe kayak", "kayaking",
            "canoe world championships",
            "canoe sprint world cup",
            "canoe slalom world cup",
            "canoe polo", "whitewater canoeing",
            "قایقرانی آب های آرام", "قایقرانی آب‌های آرام",
            "اسلالوم", "کانو اسلالوم",
            "تیم ملی کانو", "تیم ملی کایاک",
        ],
    },

    "sailing": {
        "name": "قایقرانی بادبانی",
        "emoji": "⛵",
        "hashtag": "#قایقرانی_بادبانی",
        "strong_keywords": [
            "sailing", "world sailing",
            "sailing world championships",
            "قایقرانی بادبانی",
        ],
        "keywords": [
            "sailboat racing", "yacht racing",
            "olympic sailing", "sailing regatta",
            "windsurfing", "kiteboarding",
            "قایق بادبانی", "بادبانی المپیک",
            "مسابقات قایقرانی بادبانی",
        ],
    },

    "surfing": {
        "name": "موج‌سواری",
        "emoji": "🏄",
        "hashtag": "#موج_سواری",
        "strong_keywords": [
            "surfing", "world surfing league",
            "international surfing association",
            "موج سواری", "موج‌سواری",
        ],
        "keywords": [
            "surf league", "surf world tour",
            "big wave surfing", "surfer",
            "surfboard", "surfing championship",
            "موج سوار", "موج‌سوار",
            "قهرمانی موج سواری",
        ],
    },

    # ----------------------------------------------------------
    # دوچرخه‌سواری و موتوراسپرت
    # ----------------------------------------------------------

    "cycling": {
        "name": "دوچرخه‌سواری",
        "emoji": "🚴",
        "hashtag": "#دوچرخه_سواری",
        "strong_keywords": [
            "cycling", "uci", "union cycliste internationale",
            "tour de france", "giro d'italia",
            "vuelta a espana", "دوچرخه سواری",
            "دوچرخه‌سواری", "دوچرخه سوار",
        ],
        "keywords": [
            "road cycling", "track cycling",
            "mountain bike", "mountain biking",
            "bmx racing", "bmx freestyle",
            "cyclocross", "gravel cycling",
            "peloton", "cycling world championships",
            "uci world tour", "paris-roubaix",
            "tour of flanders", "liège-bastogne-liège",
            "دوچرخه سواری جاده", "دوچرخه‌سواری جاده",
            "دوچرخه سواری پیست", "دوچرخه‌سواری پیست",
            "دوچرخه کوهستان", "بی ام ایکس",
            "مسابقات دوچرخه سواری", "فدراسیون دوچرخه سواری",
            "تور دو فرانس", "جیرو دیتالیا",
            "ووئلتا اسپانیا", "رکابزن",
        ],
    },

    "formula1": {
        "name": "فرمول یک",
        "emoji": "🏎️",
        "hashtag": "#فرمول_یک",
        "strong_keywords": [
            "formula 1", "formula one",
            "fia formula one", "formula one world championship",
            "فرمول یک", "مسابقات فرمول یک",
        ],
        "keywords": [
            "f1 grand prix", "f1 championship",
            "formula 1 grand prix", "formula 1 driver",
            "formula 1 team", "formula 1 qualifying",
            "pole position", "pit stop", "pit lane",
            "drs", "sprint race", "constructors championship",
            "formula one racing", "fia",
            "راننده فرمول یک", "تیم فرمول یک",
            "گرندپری فرمول یک", "جایزه بزرگ فرمول یک",
            "پیست فرمول یک", "تعیین خط فرمول یک",
            "پیت استاپ", "قهرمانی رانندگان",
            "قهرمانی سازندگان", "فراری فرمول یک",
            "ردبول ریسینگ", "مرسدس فرمول یک",
            "مک لارن فرمول یک", "مکلارن فرمول یک",
        ],
    },

    "motogp": {
        "name": "موتوجی‌پی",
        "emoji": "🏍️",
        "hashtag": "#MotoGP",
        "strong_keywords": [
            "motogp", "moto gp",
            "motorcycle grand prix",
            "motogp world championship",
            "موتوجی پی", "موتو جی پی",
        ],
        "keywords": [
            "moto2", "moto3", "motorcycle racing",
            "grand prix motorcycle racing",
            "motogp rider", "motogp team",
            "motogp sprint", "motogp qualifying",
            "rider standings", "motorcycle road racing",
            "مسابقات موتوجی پی", "راننده موتوجی پی",
            "قهرمانی موتوجی پی", "موتورسواری سرعت",
        ],
    },

    "motorsport": {
        "name": "اتومبیل‌رانی",
        "emoji": "🏁",
        "hashtag": "#اتومبیلرانی",
        "strong_keywords": [
            "motorsport", "motor sport",
            "fia world endurance championship",
            "world rally championship", "wrc",
            "nascar", "indycar", "wec racing",
            "اتومبیل رانی", "اتومبیل‌رانی",
            "مسابقات اتومبیلرانی",
        ],
        "keywords": [
            "rally racing", "rally championship",
            "endurance racing", "le mans",
            "24 hours of le mans", "indycar series",
            "nascar cup series", "formula e",
            "electric racing", "drag racing",
            "drifting championship", "karting",
            "rally driver", "racing driver",
            "راننده مسابقه", "رالی", "رالی داکار",
            "مسابقات رالی", "مسابقات نسکار",
            "مسابقات ایندی کار", "فرمول ای",
            "مسابقات استقامت", "کارتینگ",
            "دریفت", "دریفتینگ",
        ],
    },

    # ----------------------------------------------------------
    # ورزش‌های زمستانی
    # ----------------------------------------------------------

    "skiing": {
        "name": "اسکی",
        "emoji": "⛷️",
        "hashtag": "#اسکی",
        "strong_keywords": [
            "skiing", "fis skiing",
            "international ski federation",
            "alpine skiing", "cross-country skiing",
            "اسکی", "اسکی باز", "اسکی‌باز",
        ],
        "keywords": [
            "ski world cup", "ski world championships",
            "downhill skiing", "slalom skiing",
            "giant slalom", "super-g",
            "ski jumping", "freestyle skiing",
            "ski cross", "nordic skiing",
            "اسکی آلپاین", "اسکی صحرانوردی",
            "اسکی پرش", "اسکی آزاد",
            "اسکی مارپیچ", "اسکی سرعت",
            "قهرمانی اسکی جهان", "جام جهانی اسکی",
        ],
    },

    "snowboarding": {
        "name": "اسنوبرد",
        "emoji": "🏂",
        "hashtag": "#اسنوبرد",
        "strong_keywords": [
            "snowboarding", "snowboard",
            "اسنوبرد", "اسنوبورد",
        ],
        "keywords": [
            "snowboard cross", "halfpipe snowboarding",
            "slopestyle snowboarding",
            "big air snowboarding",
            "snowboard world cup",
            "اسنوبرد کراس", "اسنوبرد نیم پایپ",
        ],
    },

    "biathlon": {
        "name": "بیاتلون",
        "emoji": "🎿",
        "hashtag": "#بیاتلون",
        "strong_keywords": [
            "biathlon", "ibu biathlon",
            "international biathlon union",
            "بیاتلون", "اسکی بیاتلون",
        ],
        "keywords": [
            "biathlon world cup", "biathlon world championships",
            "biathlete", "ski and shooting",
            "بیاتلون زمستانی", "قهرمانی بیاتلون جهان",
        ],
    },

    "ice_skating": {
        "name": "اسکیت روی یخ",
        "emoji": "⛸️",
        "hashtag": "#اسکیت_روی_یخ",
        "strong_keywords": [
            "figure skating", "speed skating",
            "short track speed skating",
            "international skating union",
            "اسکیت روی یخ", "اسکیت سرعت",
            "اسکیت نمایشی",
        ],
        "keywords": [
            "ice dance", "figure skater",
            "short track", "long track speed skating",
            "speed skating world cup",
            "figure skating world championships",
            "ice skating championship",
            "اسکیت نمایشی روی یخ", "پاتیناژ",
            "اسکیت سرعت کوتاه", "اسکیت سرعت بلند",
        ],
    },

    "curling": {
        "name": "کرلینگ",
        "emoji": "🥌",
        "hashtag": "#کرلینگ",
        "strong_keywords": [
            "curling", "world curling",
            "world curling federation", "کرلینگ",
        ],
        "keywords": [
            "curling world championships",
            "curling olympics", "curling stone",
            "curling team", "mixed doubles curling",
            "کرلینگ مختلط", "قهرمانی کرلینگ جهان",
        ],
    },

    "bobsleigh": {
        "name": "بابسلد",
        "emoji": "🛷",
        "hashtag": "#بابسلد",
        "strong_keywords": [
            "bobsleigh", "bobsled",
            "ibs f", "بابسلد",
        ],
        "keywords": [
            "bobsleigh world cup",
            "bobsleigh world championships",
            "four-man bobsleigh", "two-man bobsleigh",
            "مسابقات بابسلد", "باب اسلد",
        ],
    },

    "skeleton": {
        "name": "اسکلتون",
        "emoji": "🛷",
        "hashtag": "#اسکلتون",
        "strong_keywords": [
            "skeleton sport", "skeleton racing",
            "اسکلتون",
        ],
        "keywords": [
            "skeleton world cup",
            "skeleton world championships",
            "skeleton athlete", "مسابقات اسکلتون",
        ],
    },

    "luge": {
        "name": "لوژ",
        "emoji": "🛷",
        "hashtag": "#لوژ",
        "strong_keywords": [
            "luge", "international luge federation",
            "fil luge", "لوژ",
        ],
        "keywords": [
            "luge world cup", "luge world championships",
            "single luge", "doubles luge",
            "مسابقات لوژ", "لوژ زمستانی",
        ],
    },

    "ski_mountaineering": {
        "name": "اسکی کوهستان",
        "emoji": "⛷️",
        "hashtag": "#اسکی_کوهستان",
        "strong_keywords": [
            "ski mountaineering", "skimo",
            "ismf", "اسکی کوهستان",
        ],
        "keywords": [
            "ski mountaineering world cup",
            "ski mountaineering world championships",
            "skimo race", "اسکیمو",
            "مسابقات اسکی کوهستان",
        ],
    },

    # ----------------------------------------------------------
    # ژیمناستیک و مهارت‌های حرکتی
    # ----------------------------------------------------------

    "gymnastics": {
        "name": "ژیمناستیک",
        "emoji": "🤸",
        "hashtag": "#ژیمناستیک",
        "strong_keywords": [
            "gymnastics", "world gymnastics",
            "fig gymnastics", "gymnast",
            "ژیمناستیک", "ژیمناست",
        ],
        "keywords": [
            "artistic gymnastics", "rhythmic gymnastics",
            "trampoline gymnastics", "acrobatic gymnastics",
            "aerobic gymnastics", "vault",
            "uneven bars", "balance beam",
            "parallel bars", "pommel horse",
            "rings gymnastics", "floor exercise",
            "ژیمناستیک هنری", "ژیمناستیک ریتمیک",
            "ژیمناستیک ترامپولین", "ژیمناستیک آکروباتیک",
            "دارحلقه", "پارالل", "خرک حلقه",
            "چوب موازنه", "حرکات زمینی",
            "قهرمانی ژیمناستیک جهان",
            "فدراسیون ژیمناستیک",
        ],
    },

    "trampoline": {
        "name": "ترامپولین",
        "emoji": "🤸",
        "hashtag": "#ترامپولین",
        "strong_keywords": [
            "trampoline", "trampoline gymnastics",
            "ترامپولین", "ژیمناستیک ترامپولین",
        ],
        "keywords": [
            "trampoline world championships",
            "double mini trampoline",
            "synchronized trampoline",
            "مسابقات ترامپولین",
        ],
    },

    "sport_climbing": {
        "name": "سنگ‌نوردی",
        "emoji": "🧗",
        "hashtag": "#سنگ_نوردی",
        "strong_keywords": [
            "sport climbing", "world climbing",
            "ifsc climbing", "سنگ نوردی", "سنگ‌نوردی",
        ],
        "keywords": [
            "lead climbing", "speed climbing",
            "bouldering", "climbing world cup",
            "climbing world championships",
            "rock climber", "climbing olympics",
            "سنگ نورد", "سنگ‌نورد",
            "بولدرینگ", "سرطناب", "سرعت سنگ نوردی",
            "قهرمانی سنگ نوردی جهان",
            "فدراسیون سنگ نوردی",
        ],
    },

    # ----------------------------------------------------------
    # دقت، هدف‌گیری و ورزش‌های مهارتی
    # ----------------------------------------------------------

    "archery": {
        "name": "تیراندازی با کمان",
        "emoji": "🏹",
        "hashtag": "#تیراندازی_با_کمان",
        "strong_keywords": [
            "archery", "world archery",
            "archery world cup",
            "تیراندازی با کمان", "کماندار",
        ],
        "keywords": [
            "recurve archery", "compound archery",
            "barebow", "archery target",
            "archery world championships",
            "archery olympics", "archer",
            "تیراندازی ریکرو", "تیراندازی کامپوند",
            "کمان ریکرو", "کمان کامپوند",
            "قهرمانی تیراندازی با کمان جهان",
            "فدراسیون تیراندازی با کمان",
        ],
    },

    "shooting": {
        "name": "تیراندازی",
        "emoji": "🎯",
        "hashtag": "#تیراندازی",
        "strong_keywords": [
            "sport shooting", "issf",
            "international shooting sport federation",
            "shooting world cup", "تیراندازی ورزشی",
            "تیرانداز", "تیراندازی المپیک",
        ],
        "keywords": [
            "rifle shooting", "pistol shooting",
            "shotgun shooting", "skeet shooting",
            "trap shooting", "air rifle",
            "air pistol", "10m air rifle",
            "25m pistol", "50m rifle",
            "shooting world championships",
            "تپانچه بادی", "تفنگ بادی",
            "تفنگ سه وضعیت", "تپانچه ۲۵ متر",
            "تفنگ ۵۰ متر", "تیراندازی اهداف پروازی",
            "تراپ", "اسکیت تیراندازی",
            "فدراسیون تیراندازی",
            "تیم ملی تیراندازی",
        ],
    },

    "golf": {
        "name": "گلف",
        "emoji": "⛳",
        "hashtag": "#گلف",
        "strong_keywords": [
            "golf", "pga tour", "lpga",
            "ryder cup", "گلف",
        ],
        "keywords": [
            "golfer", "birdie", "eagle",
            "putt", "fairway", "golf course",
            "masters tournament golf",
            "the open championship golf",
            "us open golf", "golf major",
            "گلف باز", "گلف‌باز",
            "قهرمانی گلف", "مسابقات گلف",
        ],
    },

    "billiards": {
        "name": "بیلیارد",
        "emoji": "🎱",
        "hashtag": "#بیلیارد",
        "strong_keywords": [
            "billiards", "pool", "snooker",
            "world snooker", "بیلیارد", "اسنوکر",
        ],
        "keywords": [
            "nine-ball", "nine ball",
            "eight-ball", "eight ball",
            "three-cushion billiards",
            "snooker world championship",
            "snooker ranking", "cue sports",
            "pool championship", "billiard player",
            "پاکت بیلیارد", "اسنوکر قهرمانی جهان",
            "قهرمانی بیلیارد", "فدراسیون بولینگ و بیلیارد",
        ],
    },

    "bowling": {
        "name": "بولینگ",
        "emoji": "🎳",
        "hashtag": "#بولینگ",
        "strong_keywords": [
            "bowling", "world bowling",
            "ten-pin bowling", "بولینگ",
        ],
        "keywords": [
            "bowler", "bowling championship",
            "bowling world cup", "pba bowling",
            "ten pin", "bowling tournament",
            "مسابقات بولینگ", "قهرمانی بولینگ",
        ],
    },

    "darts": {
        "name": "دارت",
        "emoji": "🎯",
        "hashtag": "#دارت",
        "strong_keywords": [
            "darts", "pdc darts",
            "professional darts corporation", "دارت",
        ],
        "keywords": [
            "darts world championship",
            "darts premier league", "dart player",
            "دارت حرفه ای", "مسابقات دارت",
        ],
    },

    # ----------------------------------------------------------
    # ورزش‌های فکری و الکترونیکی
    # ----------------------------------------------------------

    "chess": {
        "name": "شطرنج",
        "emoji": "♟️",
        "hashtag": "#شطرنج",
        "strong_keywords": [
            "chess", "fide", "world chess championship",
            "chess olympiad", "شطرنج", "فیده",
        ],
        "keywords": [
            "grandmaster", "international master",
            "checkmate", "chessboard",
            "candidates tournament chess",
            "rapid chess", "blitz chess",
            "classical chess", "chess ranking",
            "chess world cup", "chess tournament",
            "chess champion", "chess player",
            "استاد بزرگ شطرنج", "استاد بین المللی شطرنج",
            "استاد بین‌المللی شطرنج",
            "المپیاد شطرنج", "جام جهانی شطرنج",
            "قهرمانی شطرنج جهان", "مسابقات کاندیداها",
            "شطرنج سریع", "شطرنج برق آسا",
            "شطرنج برق‌آسا", "رنکینگ شطرنج",
            "فدراسیون شطرنج",
        ],
    },

    "bridge": {
        "name": "بریج",
        "emoji": "🃏",
        "hashtag": "#بریج",
        "strong_keywords": [
            "contract bridge", "world bridge federation",
            "bridge championship", "بریج",
        ],
        "keywords": [
            "bridge tournament", "bridge olympiad",
            "bridge player", "بازی بریج",
            "قهرمانی بریج",
        ],
    },

    "esports": {
        "name": "ورزش‌های الکترونیکی",
        "emoji": "🎮",
        "hashtag": "#Esports",
        "strong_keywords": [
            "esports", "e-sports", "esport",
            "esports world cup", "esports world championship",
            "counter-strike", "counter strike",
            "dota 2", "league of legends",
            "valorant esports", "overwatch esports",
            "ورزش الکترونیکی", "ورزش های الکترونیکی",
            "ورزش‌های الکترونیکی",
            "مسابقات ورزش های الکترونیکی",
        ],
        "keywords": [
            "competitive gaming", "esports tournament",
            "esports team", "esports player",
            "esports championship", "major tournament",
            "the international dota", "lcs league of legends",
            "lec league of legends", "vct valorant",
            "cs2 major", "blast premier",
            "esl pro league", "gaming competition",
            "قهرمانی ورزش های الکترونیکی",
            "تیم ورزش الکترونیکی",
            "بازیکن حرفه ای بازی",
            "مسابقات جهانی بازی های رایانه ای",
        ],
    },

    # ----------------------------------------------------------
    # ورزش‌های چندرشته‌ای و خاص
    # ----------------------------------------------------------

    "modern_pentathlon": {
        "name": "پنج‌گانه مدرن",
        "emoji": "🏅",
        "hashtag": "#پنج_گانه_مدرن",
        "strong_keywords": [
            "modern pentathlon", "uipm",
            "پنج گانه مدرن", "پنج‌گانه مدرن",
        ],
        "keywords": [
            "pentathlon world championships",
            "laser run", "modern pentathlete",
            "پنج گانه المپیک", "پنجگانه مدرن",
            "مسابقات پنج گانه مدرن",
        ],
    },

    "equestrian": {
        "name": "سوارکاری",
        "emoji": "🏇",
        "hashtag": "#سوارکاری",
        "strong_keywords": [
            "equestrian", "fei", "horse riding",
            "سوارکاری", "سوارکار",
        ],
        "keywords": [
            "show jumping", "dressage",
            "eventing", "equestrian jumping",
            "horse racing", "equestrian world championships",
            "fei world cup", "horse rider",
            "اسب سواری", "اسب‌سواری",
            "پرش با اسب", "درساژ",
            "سه روزه سوارکاری", "مسابقات سوارکاری",
            "فدراسیون سوارکاری",
        ],
    },

    "polo": {
        "name": "چوگان",
        "emoji": "🐎",
        "hashtag": "#چوگان",
        "strong_keywords": [
            "polo", "international polo federation",
            "چوگان",
        ],
        "keywords": [
            "polo world championship",
            "polo tournament", "polo player",
            "چوگان باز", "چوگان‌باز",
            "مسابقات چوگان", "فدراسیون چوگان",
        ],
    },

    "kabaddi": {
        "name": "کبدی",
        "emoji": "🤼",
        "hashtag": "#کبدی",
        "strong_keywords": [
            "kabaddi", "pro kabaddi league",
            "کبدی", "لیگ حرفه ای کبدی",
        ],
        "keywords": [
            "kabaddi world cup", "kabaddi championship",
            "asian kabaddi championship",
            "kabaddi player", "kabaddi league",
            "کبدی ساحلی", "کبدی سالنی",
            "تیم ملی کبدی", "فدراسیون کبدی",
        ],
    },

    "sepaktakraw": {
        "name": "سپک‌تاکرا",
        "emoji": "🤸",
        "hashtag": "#سپک_تاکرا",
        "strong_keywords": [
            "sepak takraw", "sepaktakraw",
            "سپک تاکرا", "سپک‌تاکرا",
        ],
        "keywords": [
            "sepak takraw world cup",
            "sepak takraw championship",
            "regu sepak takraw",
            "تیم ملی سپک تاکرا",
            "مسابقات سپک تاکرا",
        ],
    },

    "korfball": {
        "name": "کورفبال",
        "emoji": "🏀",
        "hashtag": "#کورفبال",
        "strong_keywords": [
            "korfball", "international korfball federation",
            "کورفبال",
        ],
        "keywords": [
            "korfball world championship",
            "korfball league", "korfball player",
            "مسابقات کورفبال",
        ],
    },

    "netball": {
        "name": "نتبال",
        "emoji": "🏐",
        "hashtag": "#نتبال",
        "strong_keywords": [
            "netball", "world netball",
            "نتبال",
        ],
        "keywords": [
            "netball world cup", "netball championship",
            "netball super league", "netball player",
            "مسابقات نتبال",
        ],
    },

    "lacrosse": {
        "name": "لاکراس",
        "emoji": "🥍",
        "hashtag": "#لاکراس",
        "strong_keywords": [
            "lacrosse", "world lacrosse",
            "لاکراس",
        ],
        "keywords": [
            "lacrosse world championship",
            "lacrosse league", "lacrosse player",
            "box lacrosse", "field lacrosse",
            "مسابقات لاکراس",
        ],
    },

    "floorball": {
        "name": "فلوربال",
        "emoji": "🏑",
        "hashtag": "#فلوربال",
        "strong_keywords": [
            "floorball", "international floorball federation",
            "iff floorball", "فلوربال",
        ],
        "keywords": [
            "floorball world championships",
            "floorball league", "floorball player",
            "مسابقات فلوربال",
        ],
    },

    "dragon_boat": {
        "name": "دراگون‌بوت",
        "emoji": "🚣",
        "hashtag": "#دراگون_بوت",
        "strong_keywords": [
            "dragon boat", "dragon boating",
            "دراگون بوت", "دراگون‌بوت",
        ],
        "keywords": [
            "dragon boat racing",
            "dragon boat world championships",
            "dragon boat festival racing",
            "قایقرانی دراگون بوت",
        ],
    },

    "dance_sport": {
        "name": "ورزش‌های رقص",
        "emoji": "💃",
        "hashtag": "#رقص_ورزشی",
        "strong_keywords": [
            "dance sport", "dancesport",
            "world dance sport federation",
            "رقص ورزشی",
        ],
        "keywords": [
            "breaking sport", "competitive ballroom",
            "latin dance sport", "standard dance",
            "breakdancing competition",
            "مسابقات رقص ورزشی",
        ],
    },

    "sport_aerobics": {
        "name": "ایروبیک ورزشی",
        "emoji": "🤸",
        "hashtag": "#ایروبیک_ورزشی",
        "strong_keywords": [
            "aerobic gymnastics", "sport aerobics",
            "ایروبیک ورزشی",
        ],
        "keywords": [
            "aerobic gymnastics world championships",
            "aerobic sport", "ایروبیک قهرمانی",
        ],
    },

    "orienteering": {
        "name": "جهت‌یابی ورزشی",
        "emoji": "🧭",
        "hashtag": "#جهت_یابی",
        "strong_keywords": [
            "orienteering", "international orienteering federation",
            "جهت یابی ورزشی", "جهت‌یابی ورزشی",
        ],
        "keywords": [
            "orienteering world championships",
            "orienteering world cup",
            "foot orienteering", "ماراتن جهت یابی",
        ],
    },

    "lifesaving": {
        "name": "نجات غریق ورزشی",
        "emoji": "🛟",
        "hashtag": "#نجات_غریق",
        "strong_keywords": [
            "lifesaving sport", "lifesaving world championships",
            "نجات غریق ورزشی", "نجات‌غریق",
        ],
        "keywords": [
            "lifesaving world cup",
            "surf lifesaving", "pool lifesaving",
            "مسابقات نجات غریق",
        ],
    },

    "air_sports": {
        "name": "ورزش‌های هوایی",
        "emoji": "🪂",
        "hashtag": "#ورزش_های_هوایی",
        "strong_keywords": [
            "air sports", "fai air sports",
            "federation aeronautique internationale",
            "ورزش های هوایی", "ورزش‌های هوایی",
        ],
        "keywords": [
            "skydiving", "parachuting",
            "paragliding", "hang gliding",
            "gliding championship", "aerobatic flying",
            "ballooning competition",
            "چتربازی", "پاراشوت", "پاراموتور",
            "پارگلایدر", "پاراپلان",
            "مسابقات ورزش های هوایی",
        ],
    },

    "waterski": {
        "name": "اسکی روی آب",
        "emoji": "🌊",
        "hashtag": "#اسکی_روی_آب",
        "strong_keywords": [
            "waterski", "water skiing",
            "اسکی روی آب",
        ],
        "keywords": [
            "wakeboarding", "wake surfing",
            "waterski world championships",
            "مسابقات اسکی روی آب",
        ],
    },

    "fishing_sport": {
        "name": "ماهیگیری ورزشی",
        "emoji": "🎣",
        "hashtag": "#ماهیگیری_ورزشی",
        "strong_keywords": [
            "sport fishing", "competitive fishing",
            "ماهیگیری ورزشی",
        ],
        "keywords": [
            "fishing championship",
            "sport fishing world championship",
            "bass fishing tournament",
            "مسابقات ماهیگیری",
        ],
    },

    "bodyboard": {
        "name": "بادی‌بورد",
        "emoji": "🏄",
        "hashtag": "#بادی_بورد",
        "strong_keywords": [
            "bodyboarding", "bodyboard",
            "بادی بورد", "بادی‌بورد",
        ],
        "keywords": [
            "bodyboard world championship",
            "bodyboarding competition",
        ],
    },

    "teqball": {
        "name": "تکبال",
        "emoji": "⚽",
        "hashtag": "#تکبال",
        "strong_keywords": [
            "teqball", "fiteq", "تکبال",
        ],
        "keywords": [
            "teqball world championships",
            "teqball tournament", "teqball player",
            "مسابقات تکبال",
        ],
    },

    "boccia": {
        "name": "بوچیا",
        "emoji": "🎯",
        "hashtag": "#بوچیا",
        "strong_keywords": [
            "boccia", "world boccia",
            "بوچیا",
        ],
        "keywords": [
            "boccia world championships",
            "boccia paralympics", "boccia player",
            "مسابقات بوچیا",
        ],
    },

    "para_sports": {
        "name": "ورزش‌های پارالمپیکی",
        "emoji": "♿",
        "hashtag": "#پارالمپیک",
        "strong_keywords": [
            "paralympics", "paralympic games",
            "ipc", "پارالمپیک", "پارالمپیکی",
        ],
        "keywords": [
            "para athletics", "para swimming",
            "para cycling", "para archery",
            "para shooting", "wheelchair basketball",
            "wheelchair rugby", "wheelchair tennis",
            "sitting volleyball", "para taekwondo",
            "para powerlifting", "para badminton",
            "پارادوومیدانی", "پاراشنا",
            "دوچرخه سواری پارالمپیک",
            "بسکتبال با ویلچر", "راگبی با ویلچر",
            "تنیس با ویلچر", "والیبال نشسته",
            "تکواندو پارالمپیک", "پاراوزنه برداری",
            "پارابدمینتون", "ورزشکاران پارالمپیکی",
        ],
    },
}


# --------------------------------------------------------------
# نام‌های جایگزین و اصطلاحات منطقه‌ای
# این بخش برای توسعه بعدی و استفاده در تشخیص‌های پیشرفته است.
# --------------------------------------------------------------

SPORT_ALIASES = {
    "football": ["soccer", "فوتبال", "فوتبال association"],
    "basketball": ["بسکتبال", "nba", "fiba"],
    "volleyball": ["والیبال", "fivb", "vnl"],
    "tennis": ["تنیس", "atp", "wta"],
    "wrestling": ["کشتی", "uww"],
    "weightlifting": ["وزنه برداری", "وزنه‌برداری", "iwf"],
    "athletics": ["دوومیدانی", "دو و میدانی"],
    "cycling": ["دوچرخه سواری", "دوچرخه‌سواری", "uci"],
    "formula1": ["فرمول یک", "formula one", "formula 1"],
    "motogp": ["موتوجی پی", "moto gp", "motogp"],
    "chess": ["شطرنج", "fide"],
    "taekwondo": ["تکواندو", "world taekwondo"],
    "karate": ["کاراته", "wkf"],
    "judo": ["جودو", "ijf"],
    "fencing": ["شمشیربازی", "fie"],
    "archery": ["تیراندازی با کمان", "world archery"],
    "shooting": ["تیراندازی", "issf"],
    "rowing": ["روئینگ", "world rowing"],
    "canoeing": ["کانو", "کایاک", "canoeing"],
    "sport_climbing": ["سنگ نوردی", "سنگ‌نوردی", "ifsc"],
    "triathlon": ["سه گانه", "سه‌گانه", "world triathlon"],
    "curling": ["کرلینگ", "world curling"],
    "kabaddi": ["کبدی", "kabaddi"],
    "wushu": ["ووشو", "iwuf"],
}
