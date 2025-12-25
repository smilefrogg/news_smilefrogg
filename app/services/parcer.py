import feedparser

INTEREST_TO_RSS = {
    "россия": "https://lenta.ru/rss/news/russia",
    "мир": "https://lenta.ru/rss/news/world",
    "бывший ссср": "https://lenta.ru/rss/news/ussr",
    "экономика": "https://lenta.ru/rss/news/economics",
    "силовые структуры": "https://lenta.ru/rss/news/forces",
    "наука и техника": "https://lenta.ru/rss/news/science",
    "культура": "https://lenta.ru/rss/news/culture",
    "спорт": "https://lenta.ru/rss/news/sport",
    "интернет и сми": "https://lenta.ru/rss/news/media",
    "ценности": "https://lenta.ru/rss/news/style",
    "путешествия": "https://lenta.ru/rss/news/travel",
    "из жизни": "https://lenta.ru/rss/news/life",
    # общий поток с Ленты, если интерес не известен
    "_default": "https://lenta.ru/rss/news",
}

def _get_rss_for_interest(query: str) -> str:
    key = query.strip().lower()
    return INTEREST_TO_RSS.get(key, INTEREST_TO_RSS["_default"])

async def fetch_news_for_interest(query: str, limit: int = 5):
    rss_url = _get_rss_for_interest(query)
    print(f"[DEBUG] RSS for {query!r}: {rss_url}")
    feed = feedparser.parse(rss_url)

    items = []
    for entry in feed.entries[:limit]:
        title = entry.get("title", "Без заголовка")
        link = entry.get("link", "")
        if not link:
            continue
        items.append({"title": title, "url": link})

    print(f"[DEBUG] fetched {len(items)} items from RSS")
    return items
    