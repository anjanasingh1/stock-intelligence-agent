from utils.gemini import ask_gemini
from utils.backtest import get_accuracy


def get_market_data(stock):
    """
    Temporary mock function.
    Replace with real API later (Yahoo Finance / Alpha Vantage)
    """
    price = 100  # placeholder
    change_pct = 1.2  # placeholder
    return price, change_pct


def stock_agent(stock):

    # ✅ Fetch required inputs internally
    price, change_pct = get_market_data(stock)

    accuracy, correct, total = get_accuracy()

    prompt = f"""
    You are a Stock Decision Assistant AI.

    Stock: {stock}
    Latest Price: {price}
    Change %: {change_pct}

    Historical Performance:
    - Accuracy: {accuracy}%
    - Correct Predictions: {correct}/{total}

    TASK:
    1. Explain stock movement in simple terms
    2. Identify trend (bullish/bearish/volatile)
    3. Give confidence level (0-100)
    4. Give risk level (low/medium/high)
    5. Suggest action: Watch / Hold / Avoid

    Keep response simple and investor friendly.
    """

    # If Gemini is used
    try:
        return ask_gemini(prompt)
    except Exception:
        return prompt
