import asyncio
import json
import random
from playwright.async_api import async_playwright

PROXIES = [
    {"server": "http://142.111.48.253:7030", "username": "mmvapvxh", "password": "e171nc77ydry"},
    {"server": "http://23.95.150.145:6114",  "username": "mmvapvxh", "password": "e171nc77ydry"},
    {"server": "http://45.38.107.97:6014",   "username": "mmvapvxh", "password": "e171nc77ydry"},
]

base_url = "https://www.avito.ru/moskovskaya_oblast/doma_dachi_kottedzhi/prodam/kottedzh-ASgBAgICAkSUA9AQ2AjKWQ?context=H4sIAAAAAAAA_wEmANn_YToxOntzOjE6InkiO3M6MTY6IjFPWUcxcjhORXZJZFQyUkUiO32kuNLMJgAAAA&localPriority=0&p={}"

keywords = ["без ремонта", "требует ремонта", "под чистовую",
            "черновая отделка", "без отделки", "нет ремонта",
            "требует вложений", "под отделку"]

async def make_browser(p, proxy):
    browser = await p.chromium.launch(
        headless=False,
        args=["--disable-blink-features=AutomationControlled"],
        proxy=proxy
    )
    context = await browser.new_context(
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        viewport={"width": 1280, "height": 800},
        locale="ru-RU",
        timezone_id="Europe/Moscow"
    )
    await context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        window.chrome = { runtime: {} };
    """)
    page = await context.new_page()
    return browser, page

async def close_popups(page):
    try:
        btn = await page.query_selector('button:has-text("Хорошо")')
        if btn:
            await btn.click()
            await asyncio.sleep(1)
    except Exception:
        pass

async def parse_avito():
    results = []

    async with async_playwright() as p:

        for page_num in range(1, 6):  # 5 страниц = 250 объявлений
            proxy = random.choice(PROXIES)
            print(f"\n📄 Страница {page_num}...")

            browser, page = await make_browser(p, proxy)

            try:
                await page.goto("https://www.avito.ru", wait_until="domcontentloaded", timeout=60000)
                await asyncio.sleep(random.uniform(3, 5))
                await close_popups(page)

                await page.goto(base_url.format(page_num), wait_until="domcontentloaded", timeout=60000)
                await asyncio.sleep(random.uniform(6, 9))
                await close_popups(page)

                try:
                    await page.wait_for_selector('[data-marker="item"]', timeout=20000)
                except Exception:
                    print("   ⚠️ Таймаут")
                    await browser.close()
                    continue

                await page.evaluate("window.scrollTo(0, 0)")
                await asyncio.sleep(1)

                # Скроллим вниз чтобы всё загрузилось
                for _ in range(8):
                    await page.mouse.wheel(0, 500)
                    await asyncio.sleep(0.5)

                await page.evaluate("window.scrollTo(0, 0)")
                await asyncio.sleep(1)

                cards = await page.query_selector_all('[data-marker="item"]')
                print(f"   Карточек: {len(cards)}")

                for card in cards:
                    try:
                        title_el = await card.query_selector('h2[itemprop="name"] a')
                        title = await title_el.inner_text() if title_el else ""

                        price_el = await card.query_selector('meta[itemprop="price"]')
                        price = await price_el.get_attribute("content") if price_el else ""

                        address_el = await card.query_selector('[data-marker="item-address"]')
                        address = await address_el.inner_text() if address_el else ""

                        link_el = await card.query_selector('a[itemprop="url"]')
                        link = await link_el.get_attribute("href") if link_el else ""
                        if link and not link.startswith("http"):
                            link = "https://www.avito.ru" + link

                        # Берём всё текстовое содержимое карточки
                        full_card_text = await card.inner_text()
                        full_text = full_card_text.lower()

                        matched = [kw for kw in keywords if kw in full_text]

                        if matched:
                            results.append({
                                "title": title,
                                "price": price,
                                "address": address.strip(),
                                "link": link,
                                "description": full_card_text[:500],
                                "renovation_keywords": matched
                            })
                            print(f"   ✅ БЕЗ РЕМОНТА: {title[:50]}")

                    except Exception:
                        continue

                print(f"   Итого найдено без ремонта на этой странице: {len([r for r in results])}")

            except Exception as e:
                print(f"   ⚠️ Ошибка: {e}")

            await browser.close()
            await asyncio.sleep(random.uniform(6, 10))

    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Готово! Найдено коттеджей без ремонта: {len(results)}")
    print("📁 Результат сохранён в results.json")

asyncio.run(parse_avito())
