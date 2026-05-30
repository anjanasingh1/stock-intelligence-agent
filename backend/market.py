import yfinance as yf


def get_market_data(symbol):
    ticker = yf.Ticker(symbol)

    hist = ticker.history(period="5d")
    info = ticker.info

    if hist.empty:
        return {
            "symbol": symbol,
            "error": "No market data found"
        }

    latest_price = hist["Close"].iloc[-1]
    previous_price = hist["Close"].iloc[-2] if len(hist) > 1 else latest_price

    change = latest_price - previous_price
    change_percent = (change / previous_price) * 100 if previous_price != 0 else 0

    return {
        "symbol": symbol.upper(),
        "company_name": info.get("longName", symbol.upper()),
        "latest_price": round(float(latest_price), 2),
        "previous_close": round(float(previous_price), 2),
        "change": round(float(change), 2),
        "change_percent": round(float(change_percent), 2),
        "currency": info.get("currency", "USD"),
        "market_cap": info.get("marketCap", "N/A"),
        "sector": info.get("sector", "N/A")
    }
