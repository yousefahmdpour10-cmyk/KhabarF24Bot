"""اجرای مستقل گزارش هواشناسی KhabarF24: python weather_main.py [today|tomorrow]"""

import asyncio
import os
import sys

from app.weather.daily_weather_publisher import publish_daily_weather
from app.utils.logger import logger


async def main():
    day = (sys.argv[1] if len(sys.argv) > 1 else os.getenv("WEATHER_DAY", "today")).strip().lower()

    try:
        await publish_daily_weather(day)
    except Exception:
        logger.exception("Daily weather publication failed")
        raise


if __name__ == "__main__":
    asyncio.run(main())
