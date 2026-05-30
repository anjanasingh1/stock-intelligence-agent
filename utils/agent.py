from utils.gemini import ask_gemini
from utils.backtest import get_accuracy

from backend.market import get_market_data
from backend.news import get_stock_news


def stock_agent(stock, market_data=None, news=None):
    stock = stock.upper().strip()

    if market_data is None:
        market_data = get_market_data(stock)

    if news is None:
        news = get_stock_news(stock)

    if "error" in market_data:
        return f"Could not analyze {stock}. Reason: {market_data['error']}"

    accuracy = "Not available"
    correct = "Not available"
    total = "Not available"

    try:
        accuracy_result = get_accuracy()

        if isinstance(accuracy_result, tuple):
            accuracy, correct, total = accuracy_result
        else:
            accuracy = accuracy_result

    except Exception:
        pass

    news_text = ""

    if news:
        for article in news:
            title = article.get("title", "No title")
            publisher = article.get("publisher", "Unknown")
            news_text += f"- {title} | Publisher: {publisher}\n"
    else:
        news_text = "No recent news available."

    prompt = f"""
You are a Stock Decision Assistant AI.

Use ONLY the real live data provided below.
Do NOT invent prices, percentages, financial metrics, news, earnings, analyst ratings, or predictions.
If a value is missing, say "Not available in provided data."

Stock: {stock}

LIVE MARKET DATA:
Company Name: {market_data.get("company_name")}
Latest Price: {market_data.get("latest_price")} {market_data.get("currency")}
Previous Close: {market_data.get("previous_close")}
Change: {market_data.get("change")}
Change Percent: {market_data.get("change_percent")}%
Market Cap: {market_data.get("market_cap")}
Sector: {market_data.get("sector")}

RECENT NEWS:
{news_text}

HISTORICAL BACKTEST PERFORMANCE:
Accuracy: {accuracy}%
Correct Predictions: {correct}/{total}

TASK:
1. Explain the stock movement in simple terms
2. Identify trend: bullish, bearish, or volatile
3. Give confidence level from 0-100 based only on provided data
4. Give risk level: low, medium, or high
5. Suggest action: Watch / Hold / Avoid

Rules:
- Keep response simple and investor friendly.
- Do not give guaranteed financial advice.
- Do not make up missing data.
- Clearly mention that this is not financial advice.
"""

    try:
        return ask_gemini(prompt)
    except Exception:
        return prompt
