
"""
League Detector
تشخیص لیگ، جام و رقابت‌های مهم ورزشی برای KhabarF24.

ویژگی‌ها:
- پشتیبانی از رقابت‌های رشته‌های ورزشی مختلف
- اولویت رقابت‌های اختصاصی نسبت به عبارات عمومی
- تشخیص رشته برای رفع ابهام نام مسابقات
- سازگاری با فراخوانی قدیمی detect_league(text)
- سازگاری با خروجی HashtagBuilder
"""

from typing import Optional

from app.utils.text_matching import keyword_in_text


# ----------------------------------------------------------------------
# Competition keywords
# ----------------------------------------------------------------------

LEAGUE_KEYWORDS = {

    # FOOTBALL
    "AFC Champions League Elite": [
        "afc champions league elite", "acl elite", "لیگ نخبگان آسیا",
    ],
    "AFC Champions League Two": [
        "afc champions league two", "acl two", "لیگ قهرمانان آسیا ۲",
    ],
    "AFC Champions League": [
        "afc champions league", "لیگ قهرمانان آسیا",
    ],
    "FIFA Club World Cup": [
        "fifa club world cup", "club world cup",
        "جام باشگاه‌های جهان", "جام باشگاههای جهان",
    ],
    "UEFA Champions League": [
        "uefa champions league", "champions league",
        "لیگ قهرمانان اروپا", "لیگ قهرمانان",
    ],
    "UEFA Europa League": [
        "uefa europa league", "europa league", "لیگ اروپا",
    ],
    "UEFA Conference League": [
        "uefa conference league", "conference league", "کنفرانس لیگ",
    ],
    "UEFA Nations League": [
        "uefa nations league", "nations league",
        "لیگ ملت‌های اروپا", "لیگ ملتها",
    ],
    "UEFA European Championship": [
        "uefa european championship", "euro 2028", "euro 2024",
        "european championship", "جام ملت‌های اروپا",
        "یورو ۲۰۲۸", "یورو ۲۰۲۴",
    ],
    "Copa America": ["copa america", "کوپا آمریکا"],
    "AFC Asian Cup": [
        "afc asian cup", "asian cup",
        "جام ملت‌های آسیا", "جام ملتهای آسیا",
    ],
    "Africa Cup of Nations": [
        "africa cup of nations", "afcon", "جام ملت‌های آفریقا",
    ],
    "CONCACAF Gold Cup": [
        "concacaf gold cup", "gold cup", "جام طلایی کونکاکاف",
    ],
    "CONCACAF Nations League": [
        "concacaf nations league", "لیگ ملت‌های کونکاکاف",
    ],
    "FIFA Women's World Cup": [
        "fifa women's world cup", "fifa womens world cup",
        "women's world cup football", "جام جهانی فوتبال زنان",
    ],
    "FIFA U-20 World Cup": [
        "fifa u-20 world cup", "u20 world cup football",
        "جام جهانی زیر ۲۰ سال",
    ],
    "FIFA U-17 World Cup": [
        "fifa u-17 world cup", "u17 world cup football",
        "جام جهانی زیر ۱۷ سال",
    ],
    "FIFA World Cup": [
        "fifa world cup", "world cup qualification",
        "world cup qualifiers", "انتخابی جام جهانی",
        "مقدماتی جام جهانی",
    ],
    "Premier League": [
        "premier league", "english premier league",
        "لیگ برتر انگلیس", "پریمیرلیگ",
    ],
    "La Liga": ["la liga", "laliga", "لالیگا"],
    "Serie A": ["serie a", "سری آ"],
    "Bundesliga": ["bundesliga", "بوندسلیگا"],
    "Ligue 1": ["ligue 1", "لوشامپیونه"],
    "Eredivisie": ["eredivisie", "اردیویسه"],
    "Primeira Liga": ["primeira liga", "liga portugal", "لیگ پرتغال"],
    "Turkish Super Lig": [
        "turkish super lig", "super lig", "سوپرلیگ ترکیه",
    ],
    "Saudi Pro League": [
        "saudi pro league", "روشن سعودی لیگ", "لیگ حرفه‌ای عربستان",
    ],
    "Persian Gulf Pro League": [
        "persian gulf pro league", "iran pro league",
        "لیگ برتر خلیج فارس", "لیگ برتر ایران",
    ],
    "FA Cup": ["fa cup", "the fa cup", "جام حذفی انگلیس"],
    "EFL Cup": [
        "efl cup", "carabao cup", "جام اتحادیه انگلیس",
    ],
    "Copa del Rey": ["copa del rey", "کوپا دل ری"],
    "Coppa Italia": ["coppa italia", "کوپا ایتالیا"],
    "DFB Pokal": ["dfb pokal", "جام حذفی آلمان"],
    "Copa Libertadores": ["copa libertadores", "کوپا لیبرتادورس"],
    "Copa Sudamericana": ["copa sudamericana", "کوپا سودامریکانا"],
    "AFC Women's Champions League": [
        "afc women's champions league", "afc womens champions league",
        "لیگ قهرمانان زنان آسیا",
    ],

    # BASKETBALL
    "NBA": ["national basketball association", "nba", "ان بی ای"],
    "WNBA": ["wnba", "women's national basketball association"],
    "EuroLeague": ["euroleague", "یورولیگ"],
    "EuroCup Basketball": ["eurocup basketball", "eurocup"],
    "Basketball Champions League": [
        "basketball champions league", "bcl basketball",
    ],
    "FIBA Basketball World Cup": [
        "fiba basketball world cup", "basketball world cup",
        "جام جهانی بسکتبال",
    ],
    "FIBA Women's Basketball World Cup": [
        "fiba women's basketball world cup",
        "women's basketball world cup", "جام جهانی بسکتبال زنان",
    ],
    "FIBA Asia Cup": [
        "fiba asia cup", "basketball asia cup",
        "جام ملت‌های بسکتبال آسیا",
    ],
    "NCAA Basketball": [
        "ncaa basketball", "march madness", "بسکتبال ان سی ای ای",
    ],

    # VOLLEYBALL
    "Volleyball Nations League": [
        "volleyball nations league", "vnl", "لیگ ملت‌های والیبال",
    ],
    "FIVB Volleyball World Championship": [
        "fivb volleyball world championship",
        "volleyball world championship", "قهرمانی جهان والیبال",
    ],
    "FIVB Volleyball World Cup": [
        "fivb volleyball world cup", "volleyball world cup",
        "جام جهانی والیبال",
    ],
    "CEV Champions League": [
        "cev champions league", "cev champions league volleyball",
        "لیگ قهرمانان والیبال اروپا",
    ],
    "Asian Volleyball Championship": [
        "asian volleyball championship", "قهرمانی والیبال آسیا",
    ],
    "AVC Champions League": [
        "avc champions league", "avc club championship",
    ],

    # TENNIS
    "Wimbledon": ["wimbledon", "ویمبلدون"],
    "Australian Open": ["australian open tennis", "اوپن استرالیا"],
    "Roland Garros": [
        "roland garros", "french open tennis", "رولان گاروس",
    ],
    "US Open Tennis": [
        "us open tennis", "tennis us open", "اوپن آمریکا تنیس",
    ],
    "ATP Tour": ["atp tour", "atp finals", "atp masters 1000"],
    "WTA Tour": ["wta tour", "wta finals", "wta 1000"],
    "Davis Cup": ["davis cup", "جام دیویس"],
    "Billie Jean King Cup": ["billie jean king cup", "fed cup"],
    "Laver Cup": ["laver cup", "لیور کاپ"],

    # CRICKET
    "ICC Cricket World Cup": [
        "icc cricket world cup", "cricket world cup", "جام جهانی کریکت",
    ],
    "ICC T20 World Cup": [
        "icc men's t20 world cup", "icc t20 world cup",
        "t20 world cup", "جام جهانی بیست آوره",
    ],
    "ICC Women's T20 World Cup": [
        "icc women's t20 world cup", "women's t20 world cup",
    ],
    "ICC Champions Trophy": [
        "icc champions trophy", "چمپیونز تروفی کریکت",
    ],
    "Indian Premier League": [
        "indian premier league", "ipl cricket", "آی پی ال",
    ],
    "Big Bash League": ["big bash league", "bbl cricket"],
    "Pakistan Super League": [
        "pakistan super league", "psl cricket",
    ],
    "The Ashes": ["the ashes", "ashes series"],

    # HANDBALL
    "IHF Men's World Championship": [
        "ihf men's world championship", "ihf mens world championship",
        "men's handball world championship", "قهرمانی جهان هندبال مردان",
    ],
    "IHF Women's World Championship": [
        "ihf women's world championship",
        "women's handball world championship",
        "قهرمانی جهان هندبال زنان",
    ],
    "EHF Champions League": [
        "ehf champions league", "لیگ قهرمانان هندبال اروپا",
    ],
    "EHF European Championship": [
        "ehf european championship", "قهرمانی هندبال اروپا",
    ],
    "Asian Handball Championship": [
        "asian men's handball championship",
        "asian handball championship", "قهرمانی هندبال آسیا",
    ],

    # RUGBY
    "Rugby World Cup": ["rugby world cup", "جام جهانی راگبی"],
    "Women's Rugby World Cup": [
        "women's rugby world cup", "womens rugby world cup",
    ],
    "Six Nations Championship": ["six nations championship", "six nations"],
    "The Rugby Championship": ["the rugby championship"],
    "Super Rugby": ["super rugby"],
    "Premiership Rugby": ["premiership rugby"],

    # BASEBALL / SOFTBALL
    "MLB": ["major league baseball", "mlb", "لیگ بیسبال آمریکا"],
    "World Baseball Classic": ["world baseball classic", "wbc baseball"],
    "NPB": ["nippon professional baseball", "npb"],
    "Women's Softball World Cup": ["women's softball world cup", "softball world cup"],

    # HOCKEY
    "NHL": ["national hockey league", "nhl"],
    "IIHF World Championship": [
        "iihf world championship", "ice hockey world championship",
        "قهرمانی جهان هاکی روی یخ",
    ],
    "IIHF World Junior Championship": [
        "iihf world junior championship", "world junior hockey championship",
    ],
    "Stanley Cup": ["stanley cup", "جام استنلی"],
    "FIH Hockey World Cup": [
        "fih hockey world cup", "field hockey world cup", "جام جهانی هاکی",
    ],
    "FIH Pro League": ["fih pro league", "hockey pro league"],

    # COMBAT SPORTS
    "World Wrestling Championships": [
        "world wrestling championships", "uww world championships",
        "قهرمانی جهان کشتی",
    ],
    "Asian Wrestling Championships": [
        "asian wrestling championships", "قهرمانی کشتی آسیا",
    ],
    "World Boxing Championships": [
        "world boxing championships", "iba world boxing championships",
        "قهرمانی جهان بوکس",
    ],
    "World Taekwondo Championships": [
        "world taekwondo championships", "قهرمانی جهان تکواندو",
    ],
    "World Karate Championships": [
        "world karate championships", "قهرمانی جهان کاراته",
    ],
    "World Judo Championships": [
        "world judo championships", "قهرمانی جهان جودو",
    ],
    "World Fencing Championships": [
        "world fencing championships", "قهرمانی جهان شمشیربازی",
    ],
    "UFC": ["ultimate fighting championship", "ufc"],
    "ONE Championship": ["one championship", "one fight night"],
    "Bellator": ["bellator mma", "bellator"],
    "World Muaythai Championships": [
        "world muaythai championships", "world muay thai championships",
    ],
    "World Wushu Championships": [
        "world wushu championships", "قهرمانی جهان ووشو",
    ],

    # STRENGTH SPORTS
    "IWF World Championships": [
        "iwf world championships", "world weightlifting championships",
        "قهرمانی جهان وزنه برداری", "قهرمانی جهان وزنه‌برداری",
    ],
    "Asian Weightlifting Championships": [
        "asian weightlifting championships", "قهرمانی وزنه برداری آسیا",
    ],
    "World Powerlifting Championships": [
        "world powerlifting championships", "قهرمانی جهان پاورلیفتینگ",
    ],
    "World Strongman Championship": [
        "world's strongest man", "world strongest man",
        "world strongman championship",
    ],

    # ATHLETICS / MARATHON
    "World Athletics Championships": [
        "world athletics championships", "قهرمانی جهان دوومیدانی",
    ],
    "World Athletics Indoor Championships": [
        "world athletics indoor championships",
        "قهرمانی داخل سالن دوومیدانی",
    ],
    "Diamond League": ["diamond league", "لیگ الماس"],
    "World Cross Country Championships": [
        "world cross country championships",
    ],
    "World Marathon Majors": ["world marathon majors", "marathon majors"],
    "Boston Marathon": ["boston marathon", "ماراتن بوستون"],
    "London Marathon": ["london marathon", "ماراتن لندن"],
    "New York City Marathon": ["new york city marathon", "nyc marathon"],

    # AQUATICS
    "World Aquatics Championships": [
        "world aquatics championships", "world swimming championships",
        "قهرمانی جهان شنا",
    ],
    "World Aquatics Swimming World Cup": [
        "world aquatics swimming world cup", "swimming world cup",
    ],
    "European Aquatics Championships": ["european aquatics championships"],
    "World Open Water Swimming Championships": [
        "world open water swimming championships",
    ],

    # CYCLING
    "Tour de France": ["tour de france", "تور دو فرانس"],
    "Giro d'Italia": ["giro d'italia", "جیرودایتالیا"],
    "Vuelta a España": ["vuelta a espana", "vuelta a españa", "ووئلتا اسپانیا"],
    "UCI Road World Championships": [
        "uci road world championships", "world road cycling championships",
    ],
    "UCI Mountain Bike World Championships": [
        "uci mountain bike world championships", "mountain bike world championships",
    ],
    "UCI BMX World Championships": [
        "uci bmx world championships", "bmx world championships",
    ],
    "Paris-Roubaix": ["paris roubaix", "پاریس روبه"],
    "Vuelta a España Femenina": [
        "vuelta a espana femenina", "vuelta femenina",
    ],

    # MOTORSPORT
    "Formula 1": ["formula 1", "formula one", "f1 grand prix", "فرمول یک"],
    "Formula 2": ["formula 2", "f2 championship"],
    "Formula 3": ["formula 3", "f3 championship"],
    "MotoGP": ["motogp", "موتوجی پی"],
    "Moto2": ["moto2"],
    "Moto3": ["moto3"],
    "World Superbike Championship": [
        "world superbike championship", "worldsbk", "wsbk",
    ],
    "World Rally Championship": [
        "world rally championship", "wrc rally", "مسابقات رالی قهرمانی جهان",
    ],
    "World Endurance Championship": [
        "fia world endurance championship", "wec racing",
    ],
    "24 Hours of Le Mans": [
        "24 hours of le mans", "le mans 24", "لومان ۲۴ ساعته",
    ],
    "NASCAR Cup Series": ["nascar cup series", "nascar"],
    "IndyCar Series": ["indycar series", "indycar"],
    "Dakar Rally": ["dakar rally", "رالی داکار"],
    "World Motocross Championship": [
        "motocross world championship", "mxgp",
    ],

    # WINTER SPORTS
    "Winter Olympics": [
        "winter olympics", "بازی‌های المپیک زمستانی",
    ],
    "Winter Paralympics": ["winter paralympics", "پارالمپیک زمستانی"],
    "FIS Alpine Ski World Cup": [
        "fis alpine ski world cup", "alpine skiing world cup",
    ],
    "FIS Nordic World Ski Championships": [
        "fis nordic world ski championships", "nordic skiing world championships",
    ],
    "Biathlon World Championships": [
        "biathlon world championships", "قهرمانی جهان بیاتلون",
    ],
    "World Figure Skating Championships": [
        "world figure skating championships", "قهرمانی جهان اسکیت نمایشی",
    ],
    "World Curling Championships": [
        "world curling championships", "قهرمانی جهان کرلینگ",
    ],
    "IIHF Women's World Championship": [
        "iihf women's world championship",
        "women's ice hockey world championship",
    ],

    # GYMNASTICS
    "World Artistic Gymnastics Championships": [
        "world artistic gymnastics championships", "قهرمانی جهان ژیمناستیک هنری",
    ],
    "World Rhythmic Gymnastics Championships": [
        "world rhythmic gymnastics championships", "قهرمانی جهان ژیمناستیک ریتمیک",
    ],
    "World Trampoline Championships": [
        "world trampoline championships", "قهرمانی جهان ترامپولین",
    ],

    # CHESS
    "World Chess Championship": [
        "world chess championship", "قهرمانی شطرنج جهان",
    ],
    "Women's World Chess Championship": [
        "women's world chess championship", "قهرمانی شطرنج زنان جهان",
    ],
    "World Rapid Chess Championship": [
        "world rapid chess championship", "قهرمانی شطرنج سریع جهان",
    ],
    "World Blitz Chess Championship": [
        "world blitz chess championship", "قهرمانی شطرنج برق‌آسای جهان",
    ],
    "Chess Olympiad": ["chess olympiad", "المپیاد جهانی شطرنج"],
    "Candidates Tournament": [
        "chess candidates tournament", "candidates tournament chess",
        "رقابت‌های کاندیداهای شطرنج",
    ],

    # GOLF
    "The Masters": ["the masters golf", "masters tournament golf"],
    "PGA Championship": ["pga championship"],
    "The Open Championship": ["the open championship", "british open golf"],
    "US Open Golf": ["us open golf", "united states open golf"],
    "Ryder Cup": ["ryder cup", "جام رایدر"],
    "PGA Tour": ["pga tour"],
    "LIV Golf": ["liv golf"],

    # OTHER SPORTS
    "World Archery Championships": [
        "world archery championships", "قهرمانی جهان تیراندازی با کمان",
    ],
    "ISSF World Championships": [
        "issf world championships", "world shooting championships",
        "قهرمانی جهان تیراندازی",
    ],
    "World Rowing Championships": [
        "world rowing championships", "قهرمانی جهان روئینگ",
    ],
    "World Canoe Championships": [
        "canoe sprint world championships", "world canoe championships",
    ],
    "World Sailing Championships": ["world sailing championships"],
    "World Triathlon Championship Series": [
        "world triathlon championship series", "wtcs",
    ],
    "World Triathlon Championships": ["world triathlon championships"],
    "World Climbing Championships": [
        "world climbing championships", "قهرمانی جهان سنگنوردی",
    ],
    "World Surfing Games": ["world surfing games"],
    "World Skateboarding Championships": ["world skateboarding championships"],
    "World Billiards Championship": ["world billiards championship"],
    "World Darts Championship": ["world darts championship"],
    "World Bowling Championships": ["world bowling championships"],
    "World Equestrian Games": ["world equestrian games"],
    "FEI World Championships": ["fei world championships", "fei world equestrian games"],
    "World Karate Games": ["world karate games"],
    "World Para Athletics Championships": ["world para athletics championships"],
    "World Para Swimming Championships": ["world para swimming championships"],
    "BWF World Championships": [
        "bwf world championships", "badminton world championships",
        "قهرمانی جهان بدمینتون",
    ],
    "BWF World Tour Finals": ["bwf world tour finals", "badminton world tour finals"],
    "World Table Tennis Championships": [
        "world table tennis championships", "قهرمانی جهان تنیس روی میز",
    ],
    "ITTF World Cup": ["ittf world cup", "table tennis world cup"],
    "World Padel Championships": ["world padel championships"],
    "World Esports Championship": [
        "iesf world esports championship", "world esports championship",
    ],
    "The International": ["the international dota", "dota 2 the international"],
    "League of Legends World Championship": [
        "league of legends world championship", "lol worlds",
    ],
    "Valorant Champions": ["valorant champions", "valorant champions tour"],

    # GENERIC - LAST
    "World Cup": ["world cup", "جام جهانی"],
    "World Championship": ["world championship", "world championships", "قهرمانی جهان"],
}


# ----------------------------------------------------------------------
# Sport restrictions
# ----------------------------------------------------------------------

LEAGUE_SPORTS = {
    "AFC Champions League Elite": {"football"},
    "AFC Champions League Two": {"football"},
    "AFC Champions League": {"football"},
    "FIFA Club World Cup": {"football"},
    "UEFA Champions League": {"football"},
    "UEFA Europa League": {"football"},
    "UEFA Conference League": {"football"},
    "UEFA Nations League": {"football"},
    "UEFA European Championship": {"football"},
    "Copa America": {"football"},
    "AFC Asian Cup": {"football"},
    "Africa Cup of Nations": {"football"},
    "CONCACAF Gold Cup": {"football"},
    "CONCACAF Nations League": {"football"},
    "FIFA Women's World Cup": {"football"},
    "FIFA U-20 World Cup": {"football"},
    "FIFA U-17 World Cup": {"football"},
    "FIFA World Cup": {"football"},
    "Premier League": {"football"},
    "La Liga": {"football"},
    "Serie A": {"football"},
    "Bundesliga": {"football"},
    "Ligue 1": {"football"},
    "Eredivisie": {"football"},
    "Primeira Liga": {"football"},
    "Turkish Super Lig": {"football"},
    "Saudi Pro League": {"football"},
    "Persian Gulf Pro League": {"football"},
    "FA Cup": {"football"},
    "EFL Cup": {"football"},
    "Copa del Rey": {"football"},
    "Coppa Italia": {"football"},
    "DFB Pokal": {"football"},
    "Copa Libertadores": {"football"},
    "Copa Sudamericana": {"football"},
    "AFC Women's Champions League": {"football"},

    "NBA": {"basketball"},
    "WNBA": {"basketball"},
    "EuroLeague": {"basketball"},
    "EuroCup Basketball": {"basketball"},
    "Basketball Champions League": {"basketball"},
    "FIBA Basketball World Cup": {"basketball"},
    "FIBA Women's Basketball World Cup": {"basketball"},
    "FIBA Asia Cup": {"basketball"},
    "NCAA Basketball": {"basketball"},

    "Volleyball Nations League": {"volleyball"},
    "FIVB Volleyball World Championship": {"volleyball"},
    "FIVB Volleyball World Cup": {"volleyball"},
    "CEV Champions League": {"volleyball"},
    "Asian Volleyball Championship": {"volleyball"},
    "AVC Champions League": {"volleyball"},

    "Wimbledon": {"tennis"},
    "Australian Open": {"tennis"},
    "Roland Garros": {"tennis"},
    "US Open Tennis": {"tennis"},
    "ATP Tour": {"tennis"},
    "WTA Tour": {"tennis"},
    "Davis Cup": {"tennis"},
    "Billie Jean King Cup": {"tennis"},
    "Laver Cup": {"tennis"},

    "ICC Cricket World Cup": {"cricket"},
    "ICC T20 World Cup": {"cricket"},
    "ICC Women's T20 World Cup": {"cricket"},
    "ICC Champions Trophy": {"cricket"},
    "Indian Premier League": {"cricket"},
    "Big Bash League": {"cricket"},
    "Pakistan Super League": {"cricket"},
    "The Ashes": {"cricket"},

    "IHF Men's World Championship": {"handball"},
    "IHF Women's World Championship": {"handball"},
    "EHF Champions League": {"handball"},
    "EHF European Championship": {"handball"},
    "Asian Handball Championship": {"handball"},

    "Rugby World Cup": {"rugby"},
    "Women's Rugby World Cup": {"rugby"},
    "Six Nations Championship": {"rugby"},
    "The Rugby Championship": {"rugby"},
    "Super Rugby": {"rugby"},
    "Premiership Rugby": {"rugby"},

    "MLB": {"baseball"},
    "World Baseball Classic": {"baseball"},
    "NPB": {"baseball"},
    "Women's Softball World Cup": {"softball"},

    "NHL": {"ice_hockey"},
    "IIHF World Championship": {"ice_hockey"},
    "IIHF World Junior Championship": {"ice_hockey"},
    "Stanley Cup": {"ice_hockey"},
    "FIH Hockey World Cup": {"hockey"},
    "FIH Pro League": {"hockey"},

    "World Wrestling Championships": {"wrestling"},
    "Asian Wrestling Championships": {"wrestling"},
    "World Boxing Championships": {"boxing"},
    "World Taekwondo Championships": {"taekwondo"},
    "World Karate Championships": {"karate"},
    "World Judo Championships": {"judo"},
    "World Fencing Championships": {"fencing"},
    "UFC": {"mma"},
    "ONE Championship": {"mma", "kickboxing", "muay_thai"},
    "Bellator": {"mma"},
    "World Muaythai Championships": {"muay_thai"},
    "World Wushu Championships": {"wushu"},

    "IWF World Championships": {"weightlifting"},
    "Asian Weightlifting Championships": {"weightlifting"},
    "World Powerlifting Championships": {"powerlifting"},
    "World Strongman Championship": {"strongman"},

    "World Athletics Championships": {"athletics"},
    "World Athletics Indoor Championships": {"athletics"},
    "Diamond League": {"athletics"},
    "World Cross Country Championships": {"athletics"},
    "World Marathon Majors": {"marathon"},
    "Boston Marathon": {"marathon"},
    "London Marathon": {"marathon"},
    "New York City Marathon": {"marathon"},

    "World Aquatics Championships": {"swimming", "diving", "water_polo", "artistic_swimming"},
    "World Aquatics Swimming World Cup": {"swimming"},
    "European Aquatics Championships": {"swimming", "diving", "water_polo"},
    "World Open Water Swimming Championships": {"swimming"},

    "Tour de France": {"cycling"},
    "Giro d'Italia": {"cycling"},
    "Vuelta a España": {"cycling"},
    "UCI Road World Championships": {"cycling"},
    "UCI Mountain Bike World Championships": {"mountain_biking"},
    "UCI BMX World Championships": {"bmx"},
    "Paris-Roubaix": {"cycling"},
    "Vuelta a España Femenina": {"cycling"},

    "Formula 1": {"formula1", "motorsport"},
    "Formula 2": {"motorsport"},
    "Formula 3": {"motorsport"},
    "MotoGP": {"motogp", "motorcycle_racing", "motorsport"},
    "Moto2": {"motogp", "motorcycle_racing", "motorsport"},
    "Moto3": {"motogp", "motorcycle_racing", "motorsport"},
    "World Superbike Championship": {"motorcycle_racing", "motorsport"},
    "World Rally Championship": {"motorsport"},
    "World Endurance Championship": {"motorsport"},
    "24 Hours of Le Mans": {"motorsport"},
    "NASCAR Cup Series": {"motorsport"},
    "IndyCar Series": {"motorsport"},
    "Dakar Rally": {"motorsport"},
    "World Motocross Championship": {"motocross", "motorsport"},

    "Winter Olympics": {"skiing", "snowboarding", "ice_skating", "curling", "ice_hockey", "biathlon"},
    "Winter Paralympics": {"para_sports"},
    "FIS Alpine Ski World Cup": {"skiing"},
    "FIS Nordic World Ski Championships": {"skiing"},
    "Biathlon World Championships": {"biathlon"},
    "World Figure Skating Championships": {"ice_skating"},
    "World Curling Championships": {"curling"},
    "IIHF Women's World Championship": {"ice_hockey"},

    "World Artistic Gymnastics Championships": {"gymnastics"},
    "World Rhythmic Gymnastics Championships": {"gymnastics"},
    "World Trampoline Championships": {"trampoline"},

    "World Chess Championship": {"chess"},
    "Women's World Chess Championship": {"chess"},
    "World Rapid Chess Championship": {"chess"},
    "World Blitz Chess Championship": {"chess"},
    "Chess Olympiad": {"chess"},
    "Candidates Tournament": {"chess"},

    "The Masters": {"golf"},
    "PGA Championship": {"golf"},
    "The Open Championship": {"golf"},
    "US Open Golf": {"golf"},
    "Ryder Cup": {"golf"},
    "PGA Tour": {"golf"},
    "LIV Golf": {"golf"},

    "World Archery Championships": {"archery"},
    "ISSF World Championships": {"shooting"},
    "World Rowing Championships": {"rowing"},
    "World Canoe Championships": {"canoeing"},
    "World Sailing Championships": {"sailing"},
    "World Triathlon Championship Series": {"triathlon"},
    "World Triathlon Championships": {"triathlon"},
    "World Climbing Championships": {"sport_climbing"},
    "World Surfing Games": {"surfing"},
    "World Skateboarding Championships": {"skateboarding"},
    "World Billiards Championship": {"billiards"},
    "World Darts Championship": {"darts"},
    "World Bowling Championships": {"bowling"},
    "World Equestrian Games": {"equestrian"},
    "FEI World Championships": {"equestrian"},
    "World Karate Games": {"karate"},
    "World Para Athletics Championships": {"para_athletics"},
    "World Para Swimming Championships": {"para_swimming"},
    "BWF World Championships": {"badminton"},
    "BWF World Tour Finals": {"badminton"},
    "World Table Tennis Championships": {"table_tennis"},
    "ITTF World Cup": {"table_tennis"},
    "World Padel Championships": {"padel"},
    "World Esports Championship": {"esports"},
    "The International": {"esports"},
    "League of Legends World Championship": {"esports"},
    "Valorant Champions": {"esports"},

    "World Cup": set(),
    "World Championship": set(),
}


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------

SPORT_ALIASES = {
    "football": {"football", "soccer", "فوتبال"},
    "basketball": {"basketball", "بسکتبال"},
    "volleyball": {"volleyball", "والیبال"},
    "tennis": {"tennis", "تنیس"},
    "cricket": {"cricket", "کریکت"},
    "handball": {"handball", "هندبال"},
    "rugby": {"rugby", "راگبی"},
    "baseball": {"baseball", "بیسبال"},
    "softball": {"softball", "سافتبال"},
    "hockey": {"hockey", "field hockey", "هاکی"},
    "ice_hockey": {"ice hockey", "هاکی روی یخ"},
    "wrestling": {"wrestling", "کشتی"},
    "boxing": {"boxing", "بوکس"},
    "taekwondo": {"taekwondo", "تکواندو"},
    "karate": {"karate", "کاراته"},
    "judo": {"judo", "جودو"},
    "fencing": {"fencing", "شمشیربازی"},
    "mma": {"mma", "mixed martial arts"},
    "kickboxing": {"kickboxing", "کیک بوکسینگ"},
    "muay_thai": {"muay thai", "muaythai", "موی تای"},
    "wushu": {"wushu", "ووشو"},
    "weightlifting": {"weightlifting", "وزنه برداری", "وزنه‌برداری"},
    "powerlifting": {"powerlifting", "پاورلیفتینگ"},
    "strongman": {"strongman"},
    "athletics": {"athletics", "دوومیدانی"},
    "marathon": {"marathon", "ماراتن"},
    "swimming": {"swimming", "شنا"},
    "diving": {"diving", "شیرجه"},
    "water_polo": {"water polo", "واترپلو"},
    "artistic_swimming": {"artistic swimming", "شنای موزون"},
    "cycling": {"cycling", "دوچرخه سواری", "دوچرخه‌سواری"},
    "mountain_biking": {"mountain biking", "دوچرخه سواری کوهستان"},
    "bmx": {"bmx"},
    "formula1": {"formula 1", "formula one", "f1", "فرمول یک"},
    "motogp": {"motogp", "موتوجی پی"},
    "motorcycle_racing": {"motorcycle racing", "مسابقات موتورسواری"},
    "motorsport": {"motorsport", "موتوراسپرت"},
    "motocross": {"motocross", "موتوکراس"},
    "skiing": {"skiing", "اسکی"},
    "snowboarding": {"snowboarding", "اسنوبرد"},
    "biathlon": {"biathlon", "بیاتلون"},
    "ice_skating": {"ice skating", "اسکیت روی یخ"},
    "curling": {"curling", "کرلینگ"},
    "gymnastics": {"gymnastics", "ژیمناستیک"},
    "trampoline": {"trampoline", "ترامپولین"},
    "chess": {"chess", "شطرنج"},
    "golf": {"golf", "گلف"},
    "archery": {"archery", "تیراندازی با کمان"},
    "shooting": {"shooting", "تیراندازی"},
    "rowing": {"rowing", "روئینگ"},
    "canoeing": {"canoeing", "قایقرانی"},
    "sailing": {"sailing", "قایقرانی بادبانی"},
    "triathlon": {"triathlon", "سه گانه", "سه‌گانه"},
    "sport_climbing": {"sport climbing", "سنگنوردی", "سنگ‌نوردی"},
    "surfing": {"surfing", "موج سواری", "موج‌سواری"},
    "skateboarding": {"skateboarding", "اسکیت بورد"},
    "billiards": {"billiards", "بیلیارد"},
    "darts": {"darts", "دارت"},
    "bowling": {"bowling", "بولینگ"},
    "equestrian": {"equestrian", "سوارکاری"},
    "badminton": {"badminton", "بدمینتون"},
    "table_tennis": {"table tennis", "تنیس روی میز"},
    "padel": {"padel", "پدل"},
    "esports": {"esports", "e sports", "ورزش الکترونیک"},
    "para_sports": {"para sports", "پارالمپیک"},
    "para_athletics": {"para athletics"},
    "para_swimming": {"para swimming"},
}


def _normalize(value: str) -> str:
    """یکسان‌سازی متن فارسی و انگلیسی."""

    value = (value or "").strip().lower()
    value = value.replace("ي", "ی")
    value = value.replace("ك", "ک")
    value = value.replace("\u200c", " ")
    return " ".join(value.split())


def _resolve_sport(sport: Optional[str]) -> Optional[str]:
    """تبدیل نام رشته یا alias به شناسه استاندارد."""

    if not sport:
        return None

    normalized = _normalize(str(sport))

    for sport_id, aliases in SPORT_ALIASES.items():
        if normalized == _normalize(sport_id):
            return sport_id

        if normalized in {_normalize(alias) for alias in aliases}:
            return sport_id

    return normalized


def _sport_is_allowed(league: str, sport: Optional[str]) -> bool:
    """بررسی ارتباط رقابت با رشته ورزشی."""

    allowed_sports = LEAGUE_SPORTS.get(league)

    if allowed_sports is None:
        return True

    if sport:
        return sport in allowed_sports

    # عبارات عمومی بدون رشته مشخص، مبهم هستند.
    if league in {"World Cup", "World Championship"}:
        return False

    return True


# ----------------------------------------------------------------------
# Main detector
# ----------------------------------------------------------------------

def detect_league(
    text: str,
    sport: Optional[str] = None,
) -> Optional[str]:
    """
    تشخیص نام مسابقه از متن خبر.

    مثال:
        detect_league(text)
        detect_league(text, sport="football")
        detect_league(text, sport="cricket")

    خروجی:
        نام استاندارد مسابقه یا None
    """

    if not text:
        return None

    normalized_text = _normalize(text)
    normalized_sport = _resolve_sport(sport)

    if not normalized_text:
        return None

    for league, keywords in LEAGUE_KEYWORDS.items():

        if not _sport_is_allowed(league, normalized_sport):
            continue

        for keyword in keywords:

            normalized_keyword = _normalize(keyword)

            if not normalized_keyword:
                continue

            try:
                if keyword_in_text(normalized_keyword, normalized_text):
                    return league

            except Exception:
                continue

    return None
