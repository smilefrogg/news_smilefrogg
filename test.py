import asyncio
from playwright.async_api import async_playwright
from typing import List

async def fetch_news_for_interest(interest: str, limit: int = 5) -> List[dict]:
    url = f'https://lenta.ru/search/?q={interest}'
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url)
        try:
            await page.wait_for_selector('.search-results__list', timeout=10000)
        except Exception:
            await browser.close()
            return []

        items = await page.query_selector_all('.search-results__item._news')
        news_list = []
        for item in items[:limit]:
            title_el = await item.query_selector('.card-full-news__title')
            link_el = await item.query_selector('a.card-full-news')
            title = await title_el.inner_text() if title_el else 'No title'
            href = await link_el.get_attribute('href') if link_el else ''
            link = 'https://lenta.ru' + href if href else ''
            news_list.append({'title': title, 'link': link})

        await browser.close()
        return news_list


async def main():
    query = input("Введите тему для поиска новостей: ").strip()
    print(f"Ищем новости по: {query}")
    news = await fetch_news_for_interest(query, limit=5)
    if not news:
        print("Новостей не найдено.")
        return

    for i, item in enumerate(news, 1):
        print(f"{i}. {item['title']}\n   {item['link']}\n")


if __name__ == '__main__':
    asyncio.run(main())
    