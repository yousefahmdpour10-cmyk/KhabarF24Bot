"""
Weather check

تست دریافت هوای تهران (جست‌وجوی مختصات + Open-Meteo) روی GitHub.
اجرا: workflow «Weather Test» (باید ref شاخه‌ی KhabarF24-v2 را checkout کند).
"""

import asyncio
import sys
from pathlib import Path

# ریشه‌ی پروژه برای import app
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.weather.geocoding import GeocodingClient  # noqa: E402
from app.weather.weather_service import WeatherService  # noqa: E402


async def main() -> int:
    city = "تهران"
    print("=" * 60)
    print("KhabarF24 Weather Test")
    print("=" * 60)

    location = await GeocodingClient().get_city(city=city, language="fa", country_code="IR")

    if not location:
        print("❌ شهر پیدا نشد.")
        return 1

    print(f"✅ Geocoding: {location.get('name')} | {location.get('latitude')}, {location.get('longitude')} | {location.get('timezone')}")

    weather = await WeatherService().get_weather(
        latitude=location["latitude"], longitude=location["longitude"], forecast_days=3
    )

    if not weather:
        print("❌ دریافت اطلاعات هواشناسی ناموفق بود.")
        return 1

    current = weather.get("current", {})
    print(f"✅ Open-Meteo: {current.get('icon')} {current.get('description')} | {current.get('temperature')}°C | رطوبت {current.get('humidity')}% | باد {current.get('wind_speed')} km/h")

    for day in (weather.get("daily") or [])[:3]:
        print(
            f"   {day.get('date')} | {day.get('icon')} {day.get('description')} | "
            f"{day.get('temperature_min')}° تا {day.get('temperature_max')}° | بارش {day.get('precipitation_probability')}%"
        )

    print("=" * 60)
    print("RESULT | weather_ok=True")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
