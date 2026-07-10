"""
Stock Market Dashboard — main entry point.

Run with:
    streamlit run app.py
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

from src.data_fetcher import get_stock_info, get_price_history, get_news
from src.technical import compute_all

st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide",
)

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

# ── Key Metrics ──────────────────────────────────────────────────────────────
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

# ── Candlestick Chart ────────────────────────────────────────────────────────
fig = make_subplots(
    rows=2, cols=1,
    shared_xaxes=True,
    row_heights=[0.7, 0.3],
    vertical_spacing=0.05,
)

fig.add_trace(
    go.Candlestick(
        x=df.index,
        open=df["Open"].squeeze(),
        high=df["High"].squeeze(),
        low=df["Low"].squeeze(),
        close=df["Close"].squeeze(),
        name="OHLC",
        increasing_line_color="#26a69a",
        decreasing_line_color="#ef5350",
    ),
    row=1, col=1,
)

# Optional: SMAs
if show_sma:
    colors = {"SMA_20": "#ffb300", "SMA_50": "#7e57c2", "SMA_200": "#42a5f5"}
    for col_name, color in colors.items():
        if col_name in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df.index, y=df[col_name].squeeze(),
                    name=col_name, line=dict(color=color, width=1.2),
                    opacity=0.85,
                ),
                row=1, col=1,
            )

# Optional: Bollinger Bands
if show_bb:
    bb_upper = [c for c in df.columns if c.startswith("BBU_")]
    bb_lower = [c for c in df.columns if c.startswith("BBL_")]
    bb_mid = [c for c in df.columns if c.startswith("BBM_")]
    if bb_upper and bb_lower:
        fig.add_trace(
            go.Scatter(x=df.index, y=df[bb_upper[0]].squeeze(), name="BB Upper",
                       line=dict(color="rgba(200,200,200,0.5)", dash="dot"), showlegend=True),
            row=1, col=1,
        )
        fig.add_trace(
            go.Scatter(x=df.index, y=df[bb_lower[0]].squeeze(), name="BB Lower",
                       line=dict(color="rgba(200,200,200,0.5)", dash="dot"),
                       fill="tonexty", fillcolor="rgba(200,200,200,0.05)", showlegend=True),
            row=1, col=1,
        )

# Volume bars
colors_vol = ["#26a69a" if c >= o else "#ef5350"
              for c, o in zip(df["Close"].squeeze(), df["Open"].squeeze())]
fig.add_trace(
    go.Bar(x=df.index, y=df["Volume"].squeeze(), name="Volume",
           marker_color=colors_vol, opacity=0.7),
    row=2, col=1,
)

fig.update_layout(
    height=600,
    xaxis_rangeslider_visible=False,
    template="plotly_dark",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=40, r=40, t=40, b=40),
)
fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
fig.update_yaxes(title_text="Volume", row=2, col=1)

st.plotly_chart(fig, use_container_width=True)

# ── Company Info ─────────────────────────────────────────────────────────────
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
