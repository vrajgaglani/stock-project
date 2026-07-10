"""
Stock Market Dashboard — main entry point.

Run with:
    streamlit run app.py
"""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import mplfinance as mpf
import pandas as pd

from src.data_fetcher import get_stock_info, get_price_history, get_news
from src.technical import compute_all

st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide",
)

plt.style.use("dark_background")

# ── Sidebar ─────────────────────────────────────────────────────────────────
st.sidebar.title("📈 Stock Dashboard")
ticker = st.sidebar.text_input("Ticker Symbol", value="AAPL").upper().strip()
period = st.sidebar.selectbox(
    "Period",
    ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
    index=3,
)
show_sma = st.sidebar.checkbox("Show SMA (20/50/200)", value=True)
show_bb = st.sidebar.checkbox("Show Bollinger Bands", value=False)

st.sidebar.markdown("---")
st.sidebar.markdown("**Pages**")
st.sidebar.page_link("app.py", label="🏠 Home")
st.sidebar.page_link("pages/1_Portfolio.py", label="💼 Portfolio")
st.sidebar.page_link("pages/2_Technical_Analysis.py", label="🔬 Technical Analysis")
st.sidebar.page_link("pages/3_Screener.py", label="🔍 Screener")

# ── Main ─────────────────────────────────────────────────────────────────────
st.title(f"📊 {ticker} — Market Overview")

with st.spinner(f"Fetching data for {ticker}…"):
    info = get_stock_info(ticker)
    df = get_price_history(ticker, period=period)
    df = compute_all(df)

if df.empty:
    st.error("No data found. Please check the ticker symbol.")
    st.stop()

# ── Key Metrics ───────────────────────────────────────────────────────────────
current_price = info.get("currentPrice") or float(df["Close"].iloc[-1])
prev_close = float(df["Close"].iloc[-2]) if len(df) > 1 else current_price
change = current_price - prev_close
change_pct = (change / prev_close) * 100

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Price", f"${current_price:,.2f}", f"{change:+.2f} ({change_pct:+.2f}%)")
col2.metric("Market Cap", f"${info.get('marketCap', 0)/1e9:.1f}B" if info.get("marketCap") else "N/A")
col3.metric("P/E (TTM)", f"{info.get('trailingPE', 'N/A')}")
col4.metric("52W High", f"${info.get('fiftyTwoWeekHigh', 'N/A')}")
col5.metric("52W Low", f"${info.get('fiftyTwoWeekLow', 'N/A')}")

# ── Latest Signal Badge ───────────────────────────────────────────────────────
latest_signal = df["Signal"].iloc[-1] if "Signal" in df.columns else "HOLD"
latest_reason = df["Signal_Reason"].iloc[-1] if "Signal_Reason" in df.columns else ""
signal_color = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}.get(latest_signal, "🟡")
st.markdown(
    f"### Current Signal: {signal_color} **{latest_signal}**"
    + (f"  —  *{latest_reason}*" if latest_reason else "")
)

# ── Candlestick + Volume Chart (Matplotlib / mplfinance) ─────────────────────
st.subheader("📉 Price Chart")

# Build mplfinance addplot overlays
apds = []
if show_sma:
    sma_styles = [
        ("SMA_20", "orange", "SMA 20"),
        ("SMA_50", "mediumpurple", "SMA 50"),
        ("SMA_200", "deepskyblue", "SMA 200"),
    ]
    for col_name, color, label in sma_styles:
        if col_name in df.columns:
            apds.append(mpf.make_addplot(df[col_name].squeeze(), color=color, width=1.2, label=label))

if show_bb:
    bb_upper = next((c for c in df.columns if c.startswith("BBU_")), None)
    bb_lower = next((c for c in df.columns if c.startswith("BBL_")), None)
    if bb_upper and bb_lower:
        apds.append(mpf.make_addplot(df[bb_upper].squeeze(), color="gray", linestyle="--", width=0.8, label="BB Upper"))
        apds.append(mpf.make_addplot(df[bb_lower].squeeze(), color="gray", linestyle="--", width=0.8, label="BB Lower"))

# Mark BUY / SELL signals on price chart
buy_prices = df["Close"].squeeze().where(df["Signal"] == "BUY")
sell_prices = df["Close"].squeeze().where(df["Signal"] == "SELL")
if buy_prices.notna().any():
    apds.append(mpf.make_addplot(buy_prices, type="scatter", markersize=80, marker="^", color="lime", label="BUY"))
if sell_prices.notna().any():
    apds.append(mpf.make_addplot(sell_prices, type="scatter", markersize=80, marker="v", color="red", label="SELL"))

mc = mpf.make_marketcolors(up="#26a69a", down="#ef5350", volume="in", wick="inherit", edge="inherit")
style = mpf.make_mpf_style(base_mpf_style="nightclouds", marketcolors=mc)

fig_candle, axes = mpf.plot(
    df[["Open", "High", "Low", "Close", "Volume"]].dropna(),
    type="candle",
    volume=True,
    addplot=apds if apds else None,
    style=style,
    figsize=(14, 7),
    returnfig=True,
    tight_layout=True,
)
axes[0].legend(loc="upper left", fontsize=8)
st.pyplot(fig_candle)
plt.close(fig_candle)

# ── Company Info ──────────────────────────────────────────────────────────────
with st.expander("ℹ️ Company Info"):
    left, right = st.columns(2)
    left.markdown(f"**Name:** {info.get('shortName', 'N/A')}")
    left.markdown(f"**Sector:** {info.get('sector', 'N/A')}")
    left.markdown(f"**Industry:** {info.get('industry', 'N/A')}")
    left.markdown(f"**Country:** {info.get('country', 'N/A')}")
    right.markdown(f"**Beta:** {info.get('beta', 'N/A')}")
    right.markdown(f"**Dividend Yield:** {(info.get('dividendYield') or 0)*100:.2f}%")
    right.markdown(f"**Avg Volume:** {info.get('averageVolume', 'N/A'):,}" if info.get("averageVolume") else "**Avg Volume:** N/A")
    st.markdown("**About:**")
    st.write(info.get("longBusinessSummary", "N/A"))

# ── News ──────────────────────────────────────────────────────────────────────
st.subheader("📰 Latest News")
news = get_news(ticker)
if news:
    for item in news:
        title = item.get("title", "No title")
        link = item.get("link", "#")
        publisher = item.get("publisher", "")
        st.markdown(f"- [{title}]({link}) — *{publisher}*")
else:
    st.info("No recent news found.")
