"""Technical analysis page with RSI, MACD, Bollinger Bands."""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

from src.data_fetcher import get_price_history
from src.technical import compute_all

st.set_page_config(page_title="Technical Analysis", page_icon="🔬", layout="wide")
st.title("🔬 Technical Analysis")

# ── Controls ─────────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
ticker = col1.text_input("Ticker", value="AAPL").upper().strip()
period = col2.selectbox("Period", ["3mo", "6mo", "1y", "2y"], index=2)

with st.spinner("Computing indicators…"):
    df = get_price_history(ticker, period=period)
    df = compute_all(df)

if df.empty:
    st.error("No data found.")
    st.stop()

# ── Price + SMAs ──────────────────────────────────────────────────────────────
fig = make_subplots(
    rows=3, cols=1,
    shared_xaxes=True,
    row_heights=[0.5, 0.25, 0.25],
    vertical_spacing=0.04,
    subplot_titles=("Price & Moving Averages", "RSI (14)", "MACD"),
)

# Candlesticks
fig.add_trace(
    go.Candlestick(
        x=df.index,
        open=df["Open"].squeeze(), high=df["High"].squeeze(),
        low=df["Low"].squeeze(), close=df["Close"].squeeze(),
        name="OHLC",
        increasing_line_color="#26a69a",
        decreasing_line_color="#ef5350",
    ),
    row=1, col=1,
)

sma_styles = {
    "SMA_20": ("SMA 20", "#ffb300"),
    "SMA_50": ("SMA 50", "#7e57c2"),
    "SMA_200": ("SMA 200", "#42a5f5"),
}
for col_name, (label, color) in sma_styles.items():
    if col_name in df.columns:
        fig.add_trace(
            go.Scatter(x=df.index, y=df[col_name].squeeze(), name=label,
                       line=dict(color=color, width=1.2)),
            row=1, col=1,
        )

# Bollinger Bands
bb_upper = next((c for c in df.columns if c.startswith("BBU_")), None)
bb_lower = next((c for c in df.columns if c.startswith("BBL_")), None)
if bb_upper and bb_lower:
    fig.add_trace(
        go.Scatter(x=df.index, y=df[bb_upper].squeeze(), name="BB Upper",
                   line=dict(color="rgba(180,180,180,0.4)", dash="dot")),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df[bb_lower].squeeze(), name="BB Lower",
                   line=dict(color="rgba(180,180,180,0.4)", dash="dot"),
                   fill="tonexty", fillcolor="rgba(180,180,180,0.06)"),
        row=1, col=1,
    )

# RSI
if "RSI" in df.columns:
    fig.add_trace(
        go.Scatter(x=df.index, y=df["RSI"].squeeze(), name="RSI",
                   line=dict(color="#ab47bc", width=1.5)),
        row=2, col=1,
    )
    fig.add_hline(y=70, line=dict(color="red", dash="dash", width=0.8), row=2, col=1)
    fig.add_hline(y=30, line=dict(color="green", dash="dash", width=0.8), row=2, col=1)

# MACD
macd_col = next((c for c in df.columns if c.startswith("MACD_") and "s" not in c.lower() and "h" not in c.lower()), None)
macd_s_col = next((c for c in df.columns if "MACDs" in c), None)
macd_h_col = next((c for c in df.columns if "MACDh" in c), None)

if macd_col and macd_s_col:
    fig.add_trace(
        go.Scatter(x=df.index, y=df[macd_col].squeeze(), name="MACD",
                   line=dict(color="#29b6f6", width=1.5)),
        row=3, col=1,
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df[macd_s_col].squeeze(), name="Signal",
                   line=dict(color="#ff7043", width=1.5)),
        row=3, col=1,
    )
    if macd_h_col:
        hist_vals = df[macd_h_col].squeeze()
        colors = ["#26a69a" if v >= 0 else "#ef5350" for v in hist_vals]
        fig.add_trace(
            go.Bar(x=df.index, y=hist_vals, name="Histogram", marker_color=colors, opacity=0.7),
            row=3, col=1,
        )

fig.update_layout(
    height=750,
    template="plotly_dark",
    xaxis_rangeslider_visible=False,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=40, r=40, t=60, b=40),
)
fig.update_yaxes(title_text="Price", row=1, col=1)
fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
fig.update_yaxes(title_text="MACD", row=3, col=1)

st.plotly_chart(fig, use_container_width=True)

# ── Latest Indicator Values ───────────────────────────────────────────────────
st.subheader("📋 Latest Values")
latest = df.iloc[-1]

mc1, mc2, mc3, mc4 = st.columns(4)
mc1.metric("Close", f"${float(latest['Close']):.2f}")
mc2.metric("RSI (14)", f"{float(latest['RSI']):.1f}" if "RSI" in df.columns else "N/A")
if "SMA_20" in df.columns:
    mc3.metric("SMA 20", f"${float(latest['SMA_20']):.2f}")
if "SMA_50" in df.columns:
    mc4.metric("SMA 50", f"${float(latest['SMA_50']):.2f}")
