# ------------------ FIX IMPORT PATH ------------------
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ------------------ Imports ------------------
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
import plotly.graph_objects as go

from data.binance import fetch_binance_candles
from models.predict import predict_signal
from config.settings import FEATURES, CANDLE_LIMIT_LIVE
from features.technicals import add_technical_indicators
from data.news_sentiment import fetch_news_sentiment

# ------------------ Streamlit Page ------------------
st.set_page_config(page_title="BTC Trading Predictor", layout="wide")
st.title("🚀 Bitcoin Trading Prediction Dashboard")

# ------------------ Auto-refresh UI ------------------
st_autorefresh(interval=15000, key="auto_refresh")  # refresh every 15s

# ------------------ Fetch BTC Data ------------------
@st.cache_data
def load_data():
    df = fetch_binance_candles(limit=CANDLE_LIMIT_LIVE)
    df = add_technical_indicators(df)
    df["news_sentiment"] = fetch_news_sentiment()
    df.dropna(inplace=True)
    return df

df = load_data()

st.subheader("📊 Latest BTC Market Data")
st.dataframe(df.tail())

# ------------------ Get Prediction ------------------
signal, probability = predict_signal()

st.subheader("🔮 Latest Trading Signal")
if signal == 1:
    st.success(f"📈 BUY Signal | Confidence: {probability:.2f}")
elif signal == -1:
    st.error(f"📉 SELL Signal | Confidence: {probability:.2f}")
else:
    st.info(f"⚪ HOLD Signal | Confidence: {probability:.2f}")

# ------------------ Candlestick Chart ------------------
st.subheader("📈 BTC Price Chart")

fig = go.Figure(data=[go.Candlestick(
    x=df.index,
    open=df["Open"],
    high=df["High"],
    low=df["Low"],
    close=df["Close"],
    name="BTC"
)])

# Add marker for latest signal
latest_idx = df.index[-1]
latest_close = df["Close"].iloc[-1]

if signal == 1:
    fig.add_trace(go.Scatter(
        x=[latest_idx],
        y=[latest_close],
        mode="markers+text",
        marker=dict(size=15, color="green", symbol="arrow-up"),
        text=["BUY"],
        textposition="top center",
        showlegend=False
    ))
elif signal == -1:
    fig.add_trace(go.Scatter(
        x=[latest_idx],
        y=[latest_close],
        mode="markers+text",
        marker=dict(size=15, color="red", symbol="arrow-down"),
        text=["SELL"],
        textposition="bottom center",
        showlegend=False
    ))
else:
    fig.add_trace(go.Scatter(
        x=[latest_idx],
        y=[latest_close],
        mode="markers+text",
        marker=dict(size=12, color="gray", symbol="circle"),
        text=["HOLD"],
        textposition="middle right",
        showlegend=False
    ))

fig.update_layout(
    xaxis_title="Time",
    yaxis_title="Price (USDT)",
    xaxis_rangeslider_visible=False,
    height=500
)

st.plotly_chart(fig, use_container_width=True)
