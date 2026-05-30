import yfinance as yf


def get_stock_news(symbol, limit=5):
    ticker = yf.Ticker(symbol)
    news_items = ticker.news

    articles = []

    for item in news_items[:limit]:
        content = item.get("content", item)

        title = content.get("title", "No title")
        publisher = content.get("provider", {}).get("displayName", "Unknown")
        link = content.get("canonicalUrl", {}).get("url", "")

        articles.append({
            "title": title,
            "publisher": publisher,
            "link": link
        })

    return articles
