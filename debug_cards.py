import asyncio
import random
from playwright.async_api import async_playwright

PROXY = {"server": "http://142.111.48.253:7030", "username": "mmvapvxh", "password": "e171nc77ydry"}

async def debug():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, proxy=PROXY)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            locale="ru-RU",
            timezone_id="Europe/Moscow"
        )
        page = await context.new_page()

        url = "https://www.avito.ru/moskovskaya_oblast/doma_dachi_kottedzhi/prodam/kottedzh-ASgBAgICAkSUA9AQ2AjKWQ?context=H4sIAAAAAAAA_wEmANn_YToxOntzOjE6InkiO3M6MTY6IjFPWUcxcjhORXZJZFQyUkUiO32kuNLMJgAAAA&localPriority=0&p=1"

        await page.goto("https://www.avito.ru", wait_until="domcontentloaded", timeout=60000)
        await asyncio.sleep(4)
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        await asyncio.sleep(8)

        try:
            btn = await page.query_selector('button:has-text("Хорошо")')
            if btn:
                await btn.click()
                await asyncio.sleep(1)
        except Exception:
            pass

        await page.wait_for_selector('[data-marker="item"]', timeout=20000)

        # Берём первую карточку
        card = await page.query_selector('[data-marker="item"]')
        html = await card.inner_html()

        with open("card_html.txt", "w", encoding="utf-8") as f:
            f.write(html)

        print("✅ HTML карточки сохранён в card_html.txt")
        await browser.close()

asyncio.run(debug())

