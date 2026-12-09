
"""
Smart Hashtag Engine

ساخت هشتگ‌های دسته‌بندی، رشته ورزشی و رقابت‌ها برای KhabarF24.

قانون مهم:
کلیدهای LEAGUE_TAGS باید با نام رقابت در league_detector.py
پس از lower() یکسان باشند.
"""

# ----------------------------------------------------------------------
# Category hashtags
# ----------------------------------------------------------------------

CATEGORY_TAGS = {
    "world": "#جهان",
    "general": "#جهان",
    "iran": "#ایران",
    "politics": "#سیاسی",
    "economy": "#اقتصاد",
    "technology": "#تکنولوژی",
    "health": "#سلامت",
    "weather": "#هواشناسی",
    "sport": "#ورزش",
    "gaming": "#گیمینگ",
}


# ----------------------------------------------------------------------
# Competition hashtags
# ----------------------------------------------------------------------

LEAGUE_TAGS = {

    # FOOTBALL
    "afc champions league elite": "#لیگ_نخبگان_آسیا",
    "afc champions league two": "#لیگ_قهرمانان_آسیا",
    "afc champions league": "#لیگ_قهرمانان_آسیا",
    "fifa club world cup": "#جام_باشگاههای_جهان",
    "uefa champions league": "#لیگ_قهرمانان",
    "uefa europa league": "#لیگ_اروپا",
    "uefa conference league": "#کنفرانس_لیگ",
    "uefa nations league": "#لیگ_ملتهای_اروپا",
    "uefa european championship": "#یورو",
    "copa america": "#کوپا_آمریکا",
    "afc asian cup": "#جام_ملتهای_آسیا",
    "africa cup of nations": "#جام_ملتهای_آفریقا",
    "concacaf gold cup": "#گلدکاپ",
    "concacaf nations league": "#لیگ_ملتهای_کونکاکاف",
    "fifa world cup": "#جام_جهانی",
    "fifa women's world cup": "#جام_جهانی_زنان",
    "fifa u-20 world cup": "#جام_جهانی_زیر۲۰سال",
    "fifa u-17 world cup": "#جام_جهانی_زیر۱۷سال",
    "premier league": "#پریمیرلیگ",
    "la liga": "#لالیگا",
    "serie a": "#سری_آ",
    "bundesliga": "#بوندسلیگا",
    "ligue 1": "#لیگ_۱",
    "eredivisie": "#اردیویسه",
    "primeira liga": "#لیگ_پرتغال",
    "turkish super lig": "#سوپرلیگ_ترکیه",
    "saudi pro league": "#لیگ_عربستان",
    "persian gulf pro league": "#لیگ_برتر_ایران",
    "fa cup": "#جام_حذفی_انگلیس",
    "efl cup": "#جام_اتحادیه_انگلیس",
    "copa del rey": "#کوپا_دل_ری",
    "coppa italia": "#کوپا_ایتالیا",
    "dfb pokal": "#جام_حذفی_آلمان",
    "copa libertadores": "#لیبرتادورس",
    "copa sudamericana": "#سودامریکانا",
    "afc women's champions league": "#لیگ_قهرمانان_زنان_آسیا",

    # BASKETBALL
    "nba": "#NBA",
    "wnba": "#WNBA",
    "euroleague": "#یورولیگ",
    "eurocup basketball": "#یوروکاپ",
    "basketball champions league": "#لیگ_قهرمانان_بسکتبال",
    "fiba basketball world cup": "#جام_جهانی_بسکتبال",
    "fiba women's basketball world cup": "#جام_جهانی_بسکتبال_زنان",
    "fiba asia cup": "#جام_ملتهای_بسکتبال_آسیا",
    "ncaa basketball": "#بسکتبال_دانشگاهی",

    # VOLLEYBALL
    "volleyball nations league": "#VNL",
    "fivb volleyball world championship": "#قهرمانی_جهان_والیبال",
    "fivb volleyball world cup": "#جام_جهانی_والیبال",
    "cev champions league": "#لیگ_قهرمانان_والیبال",
    "asian volleyball championship": "#قهرمانی_والیبال_آسیا",
    "avc champions league": "#لیگ_قهرمانان_والیبال_آسیا",

    # TENNIS
    "wimbledon": "#ویمبلدون",
    "australian open": "#اوپن_استرالیا",
    "roland garros": "#رولان_گاروس",
    "us open tennis": "#اوپن_آمریکا",
    "atp tour": "#ATP",
    "wta tour": "#WTA",
    "davis cup": "#جام_دیویس",
    "billie jean king cup": "#بیلی_جین_کینگ_کاپ",
    "laver cup": "#لیور_کاپ",

    # CRICKET
    "icc cricket world cup": "#جام_جهانی_کریکت",
    "icc t20 world cup": "#جام_جهانی_T20",
    "icc women's t20 world cup": "#جام_جهانی_کریکت_زنان",
    "icc champions trophy": "#چمپیونز_تروفی",
    "indian premier league": "#IPL",
    "big bash league": "#بیگ_بش",
    "pakistan super league": "#سوپرلیگ_پاکستان",
    "the ashes": "#The_Ashes",

    # HANDBALL
    "ihf men's world championship": "#قهرمانی_جهان_هندبال",
    "ihf women's world championship": "#قهرمانی_جهان_هندبال_زنان",
    "ehf champions league": "#لیگ_قهرمانان_هندبال",
    "ehf european championship": "#قهرمانی_هندبال_اروپا",
    "asian handball championship": "#قهرمانی_هندبال_آسیا",

    # RUGBY
    "rugby world cup": "#جام_جهانی_راگبی",
    "women's rugby world cup": "#جام_جهانی_راگبی_زنان",
    "six nations championship": "#شش_ملت",
    "the rugby championship": "#راگبی_چمپیونشیپ",
    "super rugby": "#سوپر_راگبی",
    "premiership rugby": "#پریمیرشیپ_راگبی",

    # BASEBALL / SOFTBALL
    "mlb": "#MLB",
    "world baseball classic": "#جهانی_بیسبال",
    "npb": "#NPB",
    "women's softball world cup": "#جام_جهانی_سافتبال",

    # HOCKEY
    "nhl": "#NHL",
    "iihf world championship": "#قهرمانی_جهان_هاکی_روی_یخ",
    "iihf world junior championship": "#قهرمانی_جوانان_هاکی",
    "stanley cup": "#جام_استنلی",
    "fih hockey world cup": "#جام_جهانی_هاکی",
    "fih pro league": "#لیگ_حرفه‌ای_هاکی",

    # COMBAT SPORTS
    "world wrestling championships": "#قهرمانی_جهان_کشتی",
    "asian wrestling championships": "#قهرمانی_کشتی_آسیا",
    "world boxing championships": "#قهرمانی_جهان_بوکس",
    "world taekwondo championships": "#قهرمانی_جهان_تکواندو",
    "world karate championships": "#قهرمانی_جهان_کاراته",
    "world judo championships": "#قهرمانی_جهان_جودو",
    "world fencing championships": "#قهرمانی_جهان_شمشیربازی",
    "ufc": "#UFC",
    "one championship": "#ONE_Championship",
    "bellator": "#Bellator",
    "world muaythai championships": "#قهرمانی_جهان_موی_تای",
    "world wushu championships": "#قهرمانی_جهان_ووشو",

    # STRENGTH SPORTS
    "iwf world championships": "#قهرمانی_جهان_وزنه‌برداری",
    "asian weightlifting championships": "#وزنه‌برداری_آسیا",
    "world powerlifting championships": "#قهرمانی_جهان_پاورلیفتینگ",
    "world strongman championship": "#قویترین_مردان_جهان",

    # ATHLETICS / MARATHON
    "world athletics championships": "#قهرمانی_جهان_دوومیدانی",
    "world athletics indoor championships": "#دوومیدانی_داخل_سالن",
    "diamond league": "#لیگ_الماس",
    "world cross country championships": "#قهرمانی_جهان_صحرانوردی",
    "world marathon majors": "#ماراتن_جهانی",
    "boston marathon": "#ماراتن_بوستون",
    "london marathon": "#ماراتن_لندن",
    "new york city marathon": "#ماراتن_نیویورک",

    # AQUATICS
    "world aquatics championships": "#قهرمانی_جهان_ورزشهای_آبی",
    "world aquatics swimming world cup": "#جام_جهانی_شنا",
    "european aquatics championships": "#قهرمانی_ورزشهای_آبی_اروپا",
    "world open water swimming championships": "#شنای_آبهای_آزاد",

    # CYCLING
    "tour de france": "#تور_دو_فرانس",
    "giro d'italia": "#جیرودایتالیا",
    "vuelta a españa": "#ووئلتا_اسپانیا",
    "uci road world championships": "#قهرمانی_جهان_دوچرخه‌سواری",
    "uci mountain bike world championships": "#قهرمانی_جهان_دوچرخه_کوهستان",
    "uci bmx world championships": "#قهرمانی_جهان_BMX",
    "paris-roubaix": "#پاریس_روبه",
    "vuelta a españa femenina": "#ووئلتا_زنان",

    # MOTORSPORT
    "formula 1": "#فرمول_یک",
    "formula 2": "#فرمول_۲",
    "formula 3": "#فرمول_۳",
    "motogp": "#MotoGP",
    "moto2": "#Moto2",
    "moto3": "#Moto3",
    "world superbike championship": "#WorldSBK",
    "world rally championship": "#رالی_قهرمانی_جهان",
    "world endurance championship": "#مسابقات_استقامت",
    "24 hours of le mans": "#لومان_۲۴_ساعته",
    "nascar cup series": "#NASCAR",
    "indycar series": "#IndyCar",
    "dakar rally": "#رالی_داکار",
    "world motocross championship": "#قهرمانی_جهان_موتوکراس",

    # WINTER SPORTS
    "winter olympics": "#المپیک_زمستانی",
    "winter paralympics": "#پارالمپیک_زمستانی",
    "fis alpine ski world cup": "#جام_جهانی_اسکی_آلپاین",
    "fis nordic world ski championships": "#قهرمانی_اسکی_نوردیک",
    "biathlon world championships": "#قهرمانی_جهان_بیاتلون",
    "world figure skating championships": "#قهرمانی_جهان_اسکیت_نمایشی",
    "world curling championships": "#قهرمانی_جهان_کرلینگ",
    "iihf women's world championship": "#قهرمانی_جهان_هاکی_زنان",

    # GYMNASTICS
    "world artistic gymnastics championships": "#قهرمانی_جهان_ژیمناستیک",
    "world rhythmic gymnastics championships": "#قهرمانی_ژیمناستیک_ریتمیک",
    "world trampoline championships": "#قهرمانی_جهان_ترامپولین",

    # CHESS
    "world chess championship": "#قهرمانی_شطرنج_جهان",
    "women's world chess championship": "#قهرمانی_شطرنج_زنان",
    "world rapid chess championship": "#قهرمانی_شطرنج_سریع",
    "world blitz chess championship": "#قهرمانی_شطرنج_برق‌آسا",
    "chess olympiad": "#المپیاد_شطرنج",
    "candidates tournament": "#رقابتهای_کاندیداهای_شطرنج",

    # GOLF
    "the masters": "#مسترز_گلف",
    "pga championship": "#قهرمانی_PGA",
    "the open championship": "#اوپن_گلف",
    "us open golf": "#اوپن_آمریکا_گلف",
    "ryder cup": "#جام_رایدر",
    "pga tour": "#PGATour",
    "liv golf": "#LIVGolf",

    # OTHER SPORTS
    "world archery championships": "#قهرمانی_جهان_تیراندازی_با_کمان",
    "issf world championships": "#قهرمانی_جهان_تیراندازی",
    "world rowing championships": "#قهرمانی_جهان_روئینگ",
    "world canoe championships": "#قهرمانی_جهان_قایقرانی",
    "world sailing championships": "#قهرمانی_جهان_قایقرانی_بادبانی",
    "world triathlon championship series": "#سری_قهرمانی_سه‌گانه",
    "world triathlon championships": "#قهرمانی_جهان_سه‌گانه",
    "world climbing championships": "#قهرمانی_جهان_سنگنوردی",
    "world surfing games": "#بازیهای_جهانی_موج‌سواری",
    "world skateboarding championships": "#قهرمانی_جهان_اسکیت",
    "world billiards championship": "#قهرمانی_جهان_بیلیارد",
    "world darts championship": "#قهرمانی_جهان_دارت",
    "world bowling championships": "#قهرمانی_جهان_بولینگ",
    "world equestrian games": "#بازیهای_جهانی_سوارکاری",
    "fei world championships": "#قهرمانی_جهان_سوارکاری",
    "world karate games": "#بازیهای_جهانی_کاراته",
    "world para athletics championships": "#قهرمانی_جهان_پارادوومیدانی",
    "world para swimming championships": "#قهرمانی_جهان_پاراشنا",
    "bwf world championships": "#قهرمانی_جهان_بدمینتون",
    "bwf world tour finals": "#فینال_تور_جهانی_بدمینتون",
    "world table tennis championships": "#قهرمانی_جهان_تنیس_روی_میز",
    "ittf world cup": "#جام_جهانی_تنیس_روی_میز",
    "world padel championships": "#قهرمانی_جهان_پدل",
    "world esports championship": "#قهرمانی_جهان_ورزشهای_الکترونیک",
    "the international": "#TheInternational",
    "league of legends world championship": "#LoLWorlds",
    "valorant champions": "#ValorantChampions",

    # GENERIC
    "world cup": "#جام_جهانی",
    "world championship": "#قهرمانی_جهان",
}


# ----------------------------------------------------------------------
# Other hashtag constants
# ----------------------------------------------------------------------

TRANSFER_TAG = "#نقل_و_انتقالات"
INTERVIEW_TAG = "#مصاحبه"
BREAKING_TAG = "#خبرفوری"


# ----------------------------------------------------------------------
# Hashtag Builder
# ----------------------------------------------------------------------

class HashtagBuilder:
    """
    ساخت هشتگ نهایی خبر.

    ترتیب:
    1. هشتگ دسته‌بندی یا رشته ورزشی
    2. هشتگ مسابقه
    3. هشتگ خبر فوری

    هر هشتگ در یک خط مستقل منتشر می‌شود.
    """

    def build(self, news):
        hashtags = []

        category = (
            getattr(news, "category", None) or ""
        ).strip().lower()

        sport_hashtag = getattr(
            news,
            "sport_hashtag",
            None,
        )

        # ----------------------------------------------------------
        # Category / Sport
        # ----------------------------------------------------------

        if category == "sport" and sport_hashtag:
            hashtags.append(sport_hashtag)

        elif category:
            category_tag = CATEGORY_TAGS.get(category)

            if category_tag:
                hashtags.append(category_tag)

        # ----------------------------------------------------------
        # Competition
        # ----------------------------------------------------------

        league = getattr(news, "league", None)

        if league:
            league_key = str(league).strip().lower()

            league_tag = LEAGUE_TAGS.get(league_key)

            if league_tag:
                hashtags.append(league_tag)

        # ----------------------------------------------------------
        # Breaking
        # ----------------------------------------------------------

        if getattr(news, "is_breaking", False):
            hashtags.append(BREAKING_TAG)

        # ----------------------------------------------------------
        # Remove duplicates and invalid values
        # ----------------------------------------------------------

        unique_hashtags = []
        seen = set()

        for tag in hashtags:

            if not isinstance(tag, str):
                continue

            tag = tag.strip()

            if not tag or not tag.startswith("#"):
                continue

            if tag in seen:
                continue

            seen.add(tag)
            unique_hashtags.append(tag)

        return "\n".join(unique_hashtags)
