import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

import streamlit as st
import streamlit.components.v1 as components

from utils.agent import stock_agent
from utils.backtest import get_recent_accuracy
from utils.pendo import track as pendo_track
from utils.gemini import ask_gemini

from backend.market import get_market_data
from backend.news import get_stock_news


# ---------------- CONFIG ----------------
st.set_page_config(page_title="Stock Intelligence Agent", layout="wide")

st.title("📊 Stock Intelligence Agent")


# ---------------- IDENTITIES ----------------
VISITOR_ID = "anjana_dev_user"
ACCOUNT_ID = "stock_app"


# ---------------- SESSION STATE ----------------
if "market_data" not in st.session_state:
    st.session_state.market_data = None

if "news" not in st.session_state:
    st.session_state.news = None

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "accuracy_result" not in st.session_state:
    st.session_state.accuracy_result = None

if "decision_status" not in st.session_state:
    st.session_state.decision_status = None

if "news_decision" not in st.session_state:
    st.session_state.news_decision = None

if "last_stock" not in st.session_state:
    st.session_state.last_stock = None


# ---------------- HELPER: PRICE-BASED DECISION LOGIC ----------------
def get_decision_status(stock, market_data, news):
    change_percent = market_data.get("change_percent", 0)
    latest_price = market_data.get("latest_price", "N/A")
    company_name = market_data.get("company_name", stock)

    news_count = len(news) if news else 0

    if change_percent >= 2:
        trend = "Bullish"
        signal = "BUY / WATCH"
        risk = "Medium"
        reason = "The stock is showing strong positive price movement right now."
    elif change_percent >= 0.5:
        trend = "Slightly Bullish"
        signal = "HOLD / WATCH"
        risk = "Medium"
        reason = "The stock is moving up, but not strongly enough for a clear buy signal."
    elif change_percent > -0.5:
        trend = "Neutral"
        signal = "HOLD"
        risk = "Low to Medium"
        reason = "The stock is mostly flat right now, so there is no strong buy or sell signal."
    elif change_percent > -2:
        trend = "Slightly Bearish"
        signal = "HOLD / AVOID NEW BUY"
        risk = "Medium"
        reason = "The stock is moving down slightly, so it may be better to wait."
    else:
        trend = "Bearish"
        signal = "SELL / AVOID"
        risk = "High"
        reason = "The stock is showing strong negative price movement right now."

    if news_count == 0:
        news_summary = "No recent news found, so this signal is based mostly on price movement."
    else:
        news_summary = f"{news_count} recent news articles found. Review the news before making any decision."

    return {
        "stock": stock,
        "company_name": company_name,
        "latest_price": latest_price,
        "change_percent": change_percent,
        "trend": trend,
        "signal": signal,
        "risk": risk,
        "reason": reason,
        "news_summary": news_summary
    }


# ---------------- HELPER: NEWS-BASED DECISION LOGIC ----------------
def get_news_based_decision(stock, news):
    if not news:
        return """
News-Based Signal: WATCH

Reason:
No latest news was available, so no news-based buy or sell signal can be made.

News Summaries:
No news summaries available.

Disclaimer:
This is based only on latest news available in the app and is not financial advice.
"""

    news_text = ""

    for index, article in enumerate(news[:4], start=1):
        title = article.get("title", "No title")
        publisher = article.get("publisher", "Unknown")
        link = article.get("link", "")

        news_text += f"""
News {index}:
Title: {title}
Publisher: {publisher}
Link: {link}
"""

    prompt = f"""
You are a stock news analyst.

Stock: {stock}

Latest stock news:
{news_text}

TASK:
1. Create 3 to 4 short summaries based only on the latest news titles provided.
2. Based on the latest stock news, give one action signal:
   BUY / HOLD / SELL / WATCH
3. Explain the reason in simple language.
4. Do not invent facts that are not present in the news.
5. Do not give guaranteed financial advice.

Return in this exact format:

News-Based Signal: <BUY / HOLD / SELL / WATCH>

Reason:
<simple reason>

News Summaries:
1. <summary>
2. <summary>
3. <summary>
4. <summary>

Disclaimer:
This is based only on latest news headlines available in the app and is not financial advice.
"""

    try:
        return ask_gemini(prompt)
    except Exception:
        fallback = "News-Based Signal: WATCH\n\n"
        fallback += "Reason:\nCould not call Gemini. Review the latest news manually.\n\n"
        fallback += "News Summaries:\n"

        for index, article in enumerate(news[:4], start=1):
            fallback += f"{index}. {article.get('title', 'No title')}\n"

        fallback += "\nDisclaimer:\nThis is based only on latest news headlines available in the app and is not financial advice."

        return fallback


# ---------------- PENDO SDK FRONTEND ----------------
components.html(f"""
<script>
(function(apiKey) {{
    (function(p,e,n,d,o) {{
        var v,w,x,y,z;
        o=p[d]=p[d]||{{}};
        o._q=o._q||[];

        v=['initialize','identify','updateOptions','pageLoad','track'];

        for(w=0,x=v.length;w<x;++w)(function(m) {{
            o[m]=o[m]||function() {{
                o._q[m===v[0]?'unshift':'push']([m].concat([].slice.call(arguments,0)));
            }};
        }})(v[w]);

        y=e.createElement(n);
        y.async=true;
        y.src='https://cdn.pendo.io/agent/static/'+apiKey+'/pendo.js';

        z=e.getElementsByTagName(n)[0];
        z.parentNode.insertBefore(y,z);
    }})(window,document,'script','pendo');
}})('478ba254-a986-4099-ae9e-331bc2654ce9');

window.addEventListener("load", function () {{
    if (typeof pendo !== "undefined") {{
        pendo.initialize({{
            visitor: {{
                id: "{VISITOR_ID}"
            }},
            account: {{
                id: "{ACCOUNT_ID}"
            }}
        }});

        pendo.track("app_loaded", {{
            page: "main",
            app: "stock_intelligence_agent"
        }});
    }} else {{
        console.log("Pendo not loaded in this context");
    }}
}});
</script>
""", height=0)


# ---------------- USER INPUT ----------------
stock = st.text_input("Enter Stock Symbol", "AAPL").upper().strip()


# Clear old results if stock symbol changes
if st.session_state.last_stock != stock:
    st.session_state.market_data = None
    st.session_state.news = None
    st.session_state.analysis_result = None
    st.session_state.accuracy_result = None
    st.session_state.decision_status = None
    st.session_state.news_decision = None
    st.session_state.last_stock = stock


# ---------------- TOP NEWS-BASED BUY / SELL SIGNAL ----------------
with st.container(border=True):
    st.subheader("📰 Latest News-Based Stock Signal")

    if st.button("Refresh News-Based Signal", use_container_width=True, key="refresh_news_decision"):
        news = get_stock_news(stock)

        st.session_state.news = news
        st.session_state.news_decision = get_news_based_decision(stock, news)

        pendo_track(
            "news_based_signal_retrieved",
            {
                "stock": stock,
                "article_count": len(news)
            },
            visitor_id=VISITOR_ID,
            account_id=ACCOUNT_ID
        )

    news_decision = st.session_state.news_decision

    if news_decision is None:
        st.info("Click refresh to generate a buy/hold/sell signal based on latest stock news.")
    else:
        with st.container(height=260):
            st.write(news_decision)

    st.caption("This signal is based on latest news headlines available in the app, not full financial analysis.")


# ---------------- TOP PRICE-BASED CURRENT STATUS ----------------
with st.container(border=True):
    st.subheader("🚦 Current Market Status & Action Signal")

    if st.button("Refresh Current Status", use_container_width=True, key="refresh_decision_status"):
        market_data = get_market_data(stock)
        news = get_stock_news(stock)

        st.session_state.market_data = market_data
        st.session_state.news = news

        if "error" in market_data:
            st.session_state.decision_status = {
                "error": market_data["error"]
            }
        else:
            st.session_state.decision_status = get_decision_status(stock, market_data, news)

            pendo_track(
                "current_status_retrieved",
                {
                    "stock": stock,
                    "latest_price": market_data.get("latest_price"),
                    "change_percent": market_data.get("change_percent"),
                    "signal": st.session_state.decision_status.get("signal"),
                    "trend": st.session_state.decision_status.get("trend")
                },
                visitor_id=VISITOR_ID,
                account_id=ACCOUNT_ID
            )

    decision_status = st.session_state.decision_status

    if decision_status is None:
        st.info("Choose a stock and click Refresh Current Status to see the current trend and action signal.")
    elif "error" in decision_status:
        st.error(decision_status["error"])
    else:
        status_col1, status_col2, status_col3, status_col4 = st.columns(4)

        with status_col1:
            st.metric("Latest Price", decision_status["latest_price"])

        with status_col2:
            st.metric("Change %", f'{decision_status["change_percent"]}%')

        with status_col3:
            st.metric("Trend", decision_status["trend"])

        with status_col4:
            st.metric("Signal", decision_status["signal"])

        st.write(f"**Company:** {decision_status['company_name']}")
        st.write(f"**Risk Level:** {decision_status['risk']}")
        st.write(f"**Reason:** {decision_status['reason']}")
        st.write(f"**News Context:** {decision_status['news_summary']}")
        st.caption("This is an educational signal based on available app data, not financial advice.")


st.divider()


# ---------------- ROW 1 ----------------
row1_col1, row1_col2 = st.columns(2)


# ---------------- MARKET OVERVIEW ----------------
with row1_col1:
    with st.container(border=True):
        st.subheader("📈 Market Overview")

        if st.button("Refresh Market Data", use_container_width=True, key="refresh_market"):
            st.session_state.market_data = get_market_data(stock)

            if "error" not in st.session_state.market_data:
                pendo_track(
                    "market_data_retrieved",
                    {
                        "stock": stock,
                        "latest_price": st.session_state.market_data["latest_price"],
                        "change_percent": st.session_state.market_data["change_percent"]
                    },
                    visitor_id=VISITOR_ID,
                    account_id=ACCOUNT_ID
                )

        market_data = st.session_state.market_data

        if market_data is None:
            st.info("Click refresh to load market data.")
        elif "error" in market_data:
            st.error(market_data["error"])
        else:
            st.metric(
                "Latest Price",
                f'{market_data["currency"]} {market_data["latest_price"]}',
                f'{market_data["change_percent"]}%'
            )

            st.write(f"**Company:** {market_data['company_name']}")
            st.write(f"**Previous Close:** {market_data['previous_close']}")
            st.write(f"**Change:** {market_data['change']}")
            st.write(f"**Sector:** {market_data['sector']}")
            st.write(f"**Market Cap:** {market_data['market_cap']}")


# ---------------- LATEST STOCK NEWS ----------------
with row1_col2:
    with st.container(border=True):
        st.subheader("📰 Latest Stock News")

        if st.button("Refresh News", use_container_width=True, key="refresh_news"):
            st.session_state.news = get_stock_news(stock)

            pendo_track(
                "stock_news_retrieved",
                {
                    "stock": stock,
                    "article_count": len(st.session_state.news)
                },
                visitor_id=VISITOR_ID,
                account_id=ACCOUNT_ID
            )

        news = st.session_state.news

        if news is None:
            st.info("Click refresh to load latest news.")
        elif not news:
            st.warning("No news found.")
        else:
            with st.container(height=280):
                for index, article in enumerate(news[:4], start=1):
                    st.markdown(f"**{index}. {article['title']}**")
                    st.caption(f"Publisher: {article['publisher']}")

                    if article["link"]:
                        st.markdown(f"[Read full article]({article['link']})")

                    st.divider()

                if len(news) > 4:
                    st.caption(f"Showing 4 of {len(news)} articles.")


# ---------------- ROW 2 ----------------
row2_col1, row2_col2 = st.columns(2)


# ---------------- AI STOCK ANALYSIS ----------------
with row2_col1:
    with st.container(border=True):
        st.subheader("🤖 AI Stock Analysis")

        if st.button("Refresh AI Analysis", use_container_width=True, key="refresh_analysis"):
            market_data = get_market_data(stock)
            news = get_stock_news(stock)

            st.session_state.market_data = market_data
            st.session_state.news = news

            if "error" in market_data:
                st.session_state.analysis_result = market_data["error"]
            else:
                st.session_state.analysis_result = stock_agent(
                    stock=stock,
                    market_data=market_data,
                    news=news
                )

                pendo_track(
                    "stock_analysis_performed",
                    {
                        "stock": stock,
                        "latest_price": market_data.get("latest_price"),
                        "change_percent": market_data.get("change_percent"),
                        "news_count": len(news),
                        "result_size": len(str(st.session_state.analysis_result))
                    },
                    visitor_id=VISITOR_ID,
                    account_id=ACCOUNT_ID
                )

        analysis_result = st.session_state.analysis_result

        if analysis_result is None:
            st.info("Click refresh to generate AI analysis.")
        else:
            st.success("Analysis Loaded")

            with st.container(height=300):
                st.write(analysis_result)


# ---------------- STOCK-SPECIFIC BACKTEST ACCURACY ----------------
with row2_col2:
    with st.container(border=True):
        st.subheader("✅ Last 5 Predictions Accuracy")

        if st.button("Refresh Backtest", use_container_width=True, key="refresh_backtest"):
            st.session_state.accuracy_result = get_recent_accuracy(stock=stock, limit=5)

            accuracy_result = st.session_state.accuracy_result

            if isinstance(accuracy_result, tuple):
                acc, correct, total = accuracy_result
            else:
                acc = accuracy_result

            pendo_track(
                "backtest_accuracy_retrieved",
                {
                    "stock": stock,
                    "accuracy": acc
                },
                visitor_id=VISITOR_ID,
                account_id=ACCOUNT_ID
            )

        accuracy_result = st.session_state.accuracy_result

        if accuracy_result is None:
            st.info(f"Click refresh to load saved prediction accuracy for {stock}.")
        else:
            if isinstance(accuracy_result, tuple):
                acc, correct, total = accuracy_result
                st.metric("Model Accuracy", f"{acc}%")
                st.write(f"Correct Predictions: **{correct}/{total}**")
                st.caption(f"Accuracy shown only for {stock}, based on the last 5 saved predictions.")
            else:
                acc = accuracy_result
                st.metric("Model Accuracy", f"{acc}%")
                st.caption(f"Accuracy shown only for {stock}, based on saved predictions.")


# ---------------- DEBUG HELP ----------------
st.caption(
    "News-based signal uses latest news headlines. Current status uses live price movement. Backtest uses saved historical predictions."
)
