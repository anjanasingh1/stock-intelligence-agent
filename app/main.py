import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import random

from utils.agent import stock_agent
from utils.backtest import save_prediction, get_accuracy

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

st.write("Accuracy:", accuracy)
st.write("Correct:", correct)
st.write("Total:", total)

# ---------------- AGENT ----------------
st.subheader("🧠 AI Agent")

if st.button("Generate Insight"):

    result = stock_agent(stock, latest_price, change_pct)

    st.write(result)

    # simulate prediction (MVP ONLY)
    predicted = random.choice(["UP", "DOWN"])
    actual = random.choice(["UP", "DOWN"])

    save_prediction(stock, predicted, actual)

    st.write("Prediction:", predicted)
    st.write("Actual:", actual)

    if predicted == actual:
        st.success("Correct Prediction")
    else:
        st.warning("Wrong Prediction")
