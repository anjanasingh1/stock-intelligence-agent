import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import random

from utils.agent import stock_agent
from utils.backtest import save_prediction, get_accuracy
from utils.pendo import track as pendo_track

# ---------------- PENDO SDK ----------------
components.html("""
<script>
(function(apiKey){
    (function(p,e,n,d,o){var v,w,x,y,z;o=p[d]=p[d]||{};o._q=o._q||[];
    v=['initialize','identify','updateOptions','pageLoad','track', 'trackAgent'];for(w=0,x=v.length;w<x;++w)(function(m){
    o[m]=o[m]||function(){o._q[m===v[0]?'unshift':'push']([m].concat([].slice.call(arguments,0)));};})(v[w]);
    y=e.createElement(n);y.async=!0;y.src='https://cdn.pendo.io/agent/static/'+apiKey+'/pendo.js';
    z=e.getElementsByTagName(n)[0];z.parentNode.insertBefore(y,z);})(window,document,'script','pendo');
})('478ba254-a986-4099-ae9e-331bc2654ce9');

pendo.initialize({
    visitor: {
        id: ''
    }
});
</script>
""", height=0, width=0)

# ---------------- TITLE ----------------
st.title("📊 Stock Decision Assistant AI")

# ---------------- STOCK SELECT ----------------
stock = st.selectbox("Select Stock", ["AAPL", "NVDA", "TSLA", "MSFT", "GOOGL"])

# ---------------- DATA GENERATION ----------------
np.random.seed(hash(stock) % 9999)

base_map = {
    "AAPL": 180,
    "NVDA": 450,
    "TSLA": 250,
    "MSFT": 370,
    "GOOGL": 140
}

days = 30
base = base_map.get(stock, 100)

price = base + np.cumsum(np.random.randn(days) * 3)

df = pd.DataFrame({
    "day": range(days),
    "price": price
})

latest_price = round(price[-1], 2)
change_pct = round(((price[-1] - price[0]) / price[0]) * 100, 2)

pendo_track("stock_analysis_performed", {
    "stock_symbol": stock,
    "latest_price": latest_price,
    "change_pct": change_pct,
    "days_analyzed": days,
    "base_price": base,
})

# ---------------- CHART ----------------
st.subheader(f"{stock} Trend")

fig, ax = plt.subplots()
ax.plot(df["day"], df["price"])
st.pyplot(fig)

# ---------------- SUMMARY ----------------
st.subheader("Summary")

st.write("Latest Price:", latest_price)
st.write("Change %:", change_pct)

# ---------------- BACKTEST ----------------
st.subheader("📊 Model Reliability")

accuracy, correct, total = get_accuracy()

pendo_track("backtest_accuracy_retrieved", {
    "accuracy_pct": accuracy,
    "correct_count": correct,
    "total_count": total,
})

st.write("Accuracy:", accuracy)
st.write("Correct:", correct)
st.write("Total:", total)

# ---------------- AGENT ----------------
st.subheader("🧠 AI Agent")

if st.button("Generate Insight"):

    result = stock_agent(stock, latest_price, change_pct)

    pendo_track("ai_insight_generated", {
        "stock_symbol": stock,
        "latest_price": latest_price,
        "change_pct": change_pct,
        "model_accuracy": accuracy,
        "correct_predictions": correct,
        "total_predictions": total,
    })

    st.write(result)

    # simulate prediction (MVP ONLY)
    predicted = random.choice(["UP", "DOWN"])
    actual = random.choice(["UP", "DOWN"])

    save_prediction(stock, predicted, actual)

    updated_accuracy, updated_correct, updated_total = get_accuracy()

    pendo_track("prediction_recorded", {
        "stock_symbol": stock,
        "predicted_direction": predicted,
        "actual_direction": actual,
        "is_correct": predicted == actual,
        "cumulative_accuracy": updated_accuracy,
        "total_predictions": updated_total,
    })

    st.write("Prediction:", predicted)
    st.write("Actual:", actual)

    if predicted == actual:
        st.success("Correct Prediction")
    else:
        st.warning("Wrong Prediction")
