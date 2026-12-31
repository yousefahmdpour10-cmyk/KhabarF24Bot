"""
تنظیمات اصلی پروژه KhabarF24
تمام بخش‌های پروژه فقط باید تنظیمات را از این فایل دریافت کنند.
هیچ فایل دیگری نباید مستقیماً فایل .env را بخواند.
"""
from pathlib import Path
import os

==========================================================


مسیرهای پروژه


==========================================================

BASE_DIR = Path(file).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"

==========================================================


اطلاعات پروژه


==========================================================

PROJECT_NAME = "KhabarF24"
VERSION = "2.1.0"
DEBUG = True

==========================================================


تنظیمات تلگرام


==========================================================

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHANNEL_ID = os.getenv("CHANNEL_ID", "")

نام کاربری عمومی کانال برای نمایش در پست‌ها (بدون @)، جدا از CHANNEL_ID


که آیدی عددی/chat id مخصوص فراخوانی API تلگرام است.

CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "KhabarF24")

==========================================================


تنظیمات هوش مصنوعی (Gemini)


==========================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

==========================================================


تنظیمات بررسی خبر


==========================================================

CHECK_INTERVAL = 180
SPORTS_API_KEY = os.getenv("SPORTS_API_KEY", "")
MAX_POSTS_PER_HOUR = 100
MIN_POST_DELAY = 5

==========================================================


تنظیمات شبکه اجتماعی ایکس (X / Twitter)


==========================================================

X_ENABLED = os.getenv("X_ENABLED", "true").lower() == "true"
X_API_KEY = os.getenv("X_API_KEY", "")
X_API_SECRET = os.getenv("X_API_SECRET", "")
X_ACCESS_TOKEN = os.getenv("X_ACCESS_TOKEN", "")
X_ACCESS_TOKEN_SECRET = os.getenv("X_ACCESS_TOKEN_SECRET", "")

==========================================================


تنظیمات اینستاگرام (Instagram Graph API)


==========================================================

IG_ENABLED = os.getenv("IG_ENABLED", "true").lower() == "true"
IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN", "")
IG_ACCOUNT_ID = os.getenv("IG_ACCOUNT_ID", "")

==========================================================


تنظیمات دیتابیس


==========================================================

DATABASE_NAME = "khabarf24.db"
DATABASE_PATH = DATA_DIR / DATABASE_NAME

==========================================================


تنظیمات لاگ


==========================================================

LOG_LEVEL = "INFO"
LOG_FILE = LOGS_DIR / "khabarf24.log"
