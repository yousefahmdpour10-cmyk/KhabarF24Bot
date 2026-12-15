"""
Price Preview

پست قیمت روزانه را روی GitHub با داده‌ی واقعی می‌سازد و فقط چاپ می‌کند
(چیزی منتشر نمی‌شود، چیزی ذخیره نمی‌شود).

خروجی:
1) هر منبع عددی چه داد و واحدش چطور تشخیص داده شد
2) خبرهای قیمت خودرو و گوشی که در فیدهای فارسی خودت پیدا شد، و ردیف‌هایی
   که برداشته شد (یا NOT FOUND)
3) ردیف‌های هر برند گوشی، برای انتخاب مدل‌ها
4) متن نهایی پست و فهرست خط‌های حذف‌شده
5) خط RESULT
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.prices import articles, post, providers  # noqa: E402
from app.prices.jalali import now_tehran  # noqa: E402


def main():
    now = now_tehran()
    today = now.strftime("%Y-%m-%d")
    previous = post.previous_prices(post.load_state(), today)

    print(f"Price preview | {now:%Y-%m-%d %H:%M} Tehran | yesterday's prices stored: {bool(previous)}\n")
    print("=" * 60 + "\n۱) منبع‌های عددی\n")

    prices, notes = providers.collect_api_prices(previous)

    for line in notes:
        print("  " + line)

    print("\n  prices from APIs:")

    for key, value in prices.items():
        print(f"    {key} = {value:,}" if isinstance(value, (int, float)) else f"    {key} = {value}")

    print("\n" + "=" * 60 + "\n۲) خودرو و گوشی از خبرهای فیدهای فارسی\n")
    cars, phones, brands = {}, {}, {}

    try:
        from config.sources import load_sources

        cars, phones, notes, brands = articles.collect_article_prices(load_sources())

        for line in notes:
            print("  " + line)

    except Exception as exc:
        print(f"  (cannot read articles: {type(exc).__name__}: {exc})")

    print("\n" + "=" * 60 + "\n۳) ردیف‌های هر برند گوشی (برای انتخاب مدل)\n")

    for brand, lines in brands.items():
        print(f"  {brand}: {len(lines)} rows")

        for line in lines:
            print("     " + line)

    prices["cars"], prices["phones"] = cars, phones

    text, omitted = post.build_price_post(prices, previous, now, source_note="منبع: tgju · نوبیتکس · خبرگزاری‌ها")

    print("\n" + "=" * 60 + "\n۴) پست نهایی (پیش‌نمایش)\n")
    print(text)
    print("\n  omitted lines:", omitted or "none")

    got = sum(1 for k in ("gold18", "usd", "usdt", "btc", "coin_full", "ounce") if prices.get(k))
    print("\n" + "=" * 60)
    print(f"RESULT | api_items={len(prices) - 2} | core_ok={got}/6 | cars={len(cars)}/8 | phones={len(phones)}/{len(__import__('app.prices.catalog', fromlist=['PHONES']).PHONES)} | omitted={len(omitted)}")


if __name__ == "__main__":
    main()
