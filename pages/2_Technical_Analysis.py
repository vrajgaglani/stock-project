"""Technical analysis page — Matplotlib charts with buy/sell signals."""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.gridspec as gridspec
import pandas as pd

from src.data_fetcher import get_price_history
from src.technical import compute_all

st.set_page_config(page_title="Technical Analysis", page_icon="🔬", layout="wide")
plt.style.use("dark_background")
st.title("🔬 Technical Analysis")

# ── Controls ──────────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
ticker = col1.text_input("Ticker", value="AAPL").upper().strip()
period = col2.selectbox("Period", ["3mo", "6mo", "1y", "2y"], index=2)

with st.spinner("Computing indicators…"):
    df = get_price_history(ticker, period=period)
    df = compute_all(df)

if df.empty:
    st.error("No data found.")
    st.stop()

close = df["Close"].squeeze()
dates = df.index

# ── Latest Signal ─────────────────────────────────────────────────────────────
latest_signal = df["Signal"].iloc[-1]
latest_reason = df["Signal_Reason"].iloc[-1]
signal_color = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}.get(latest_signal, "🟡")
st.markdown(
    f"### Current Signal: {signal_color} **{latest_signal}**"
    + (f"  —  *{latest_reason}*" if latest_reason else "")
)

# ── Signal history table ──────────────────────────────────────────────────────
with st.expander("📋 All BUY / SELL Signals"):
    sig_df = df[df["Signal"] != "HOLD"][["Close", "Signal", "Signal_Reason"]].copy()
    sig_df.index = sig_df.index.strftime("%Y-%m-%d")
    sig_df.columns = ["Close Price", "Signal", "Reason"]
    st.dataframe(sig_df, use_container_width=True)

# ── Matplotlib: 4-panel chart ─────────────────────────────────────────────────
BG = "#0e1117"
PANEL = "#161b22"
GRID = "#2a2a2a"

fig = plt.figure(figsize=(14, 12), facecolor=BG)
gs = gridspec.GridSpec(4, 1, figure=fig, hspace=0.08,
                       height_ratios=[3, 1, 1, 1])

ax_price = fig.add_subplot(gs[0])
ax_vol   = fig.add_subplot(gs[1], sharex=ax_price)
ax_rsi   = fig.add_subplot(gs[2], sharex=ax_price)
ax_macd  = fig.add_subplot(gs[3], sharex=ax_price)

for ax in [ax_price, ax_vol, ax_rsi, ax_macd]:
    ax.set_facecolor(PANEL)
    ax.tick_params(colors="white", labelsize=8)
    ax.yaxis.label.set_color("white")
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linewidth=0.5, linestyle="--")

# ── Panel 1: Price + SMAs + signals ──────────────────────────────────────────
ax_price.plot(dates, close, color="white", linewidth=1.2, label="Close")

sma_styles = [("SMA_20", "orange", "SMA 20"), ("SMA_50", "mediumpurple", "SMA 50"), ("SMA_200", "deepskyblue", "SMA 200")]
for col_name, color, label in sma_styles:
    if col_name in df.columns:
        ax_price.plot(dates, df[col_name].squeeze(), color=color, linewidth=1, linestyle="--", label=label, alpha=0.85)

# Bollinger Bands
bb_upper = next((c for c in df.columns if c.startswith("BBU_")), None)
bb_lower = next((c for c in df.columns if c.startswith("BBL_")), None)
if bb_upper and bb_lower:
    ax_price.fill_between(dates, df[bb_upper].squeeze(), df[bb_lower].squeeze(),
                          alpha=0.08, color="white", label="BB Band")
    ax_price.plot(dates, df[bb_upper].squeeze(), color="gray", linewidth=0.6, linestyle=":")
    ax_price.plot(dates, df[bb_lower].squeeze(), color="gray", linewidth=0.6, linestyle=":")

# BUY / SELL markers
buy_mask = df["Signal"] == "BUY"
sell_mask = df["Signal"] == "SELL"
if buy_mask.any():
    ax_price.scatter(dates[buy_mask], close[buy_mask], marker="^", color="lime",
                     s=80, zorder=5, label="BUY Signal")
if sell_mask.any():
    ax_price.scatter(dates[sell_mask], close[sell_mask], marker="v", color="red",
                     s=80, zorder=5, label="SELL Signal")

ax_price.set_ylabel("Price (USD)", color="white")
ax_price.set_title(f"{ticker} — Price & Signals", color="white", fontsize=13, pad=8)
ax_price.legend(loc="upper left", fontsize=8, facecolor=PANEL, labelcolor="white")
plt.setp(ax_price.get_xticklabels(), visible=False)

# ── Panel 2: Volume ───────────────────────────────────────────────────────────
vol_colors = ["#26a69a" if c >= o else "#ef5350"
              for c, o in zip(df["Close"].squeeze(), df["Open"].squeeze())]
ax_vol.bar(dates, df["Volume"].squeeze(), color=vol_colors, width=1.0, alpha=0.8)
ax_vol.set_ylabel("Volume", color="white", fontsize=8)
plt.setp(ax_vol.get_xticklabels(), visible=False)

# ── Panel 3: RSI ──────────────────────────────────────────────────────────────
if "RSI" in df.columns:
    rsi = df["RSI"].squeeze()
    ax_rsi.plot(dates, rsi, color="#ce93d8", linewidth=1.2, label="RSI (14)")
    ax_rsi.axhline(70, color="red",   linewidth=0.8, linestyle="--", alpha=0.7)
    ax_rsi.axhline(30, color="green", linewidth=0.8, linestyle="--", alpha=0.7)
    ax_rsi.fill_between(dates, rsi, 70, where=(rsi >= 70), interpolate=True,
                        color="red", alpha=0.15)
    ax_rsi.fill_between(dates, rsi, 30, where=(rsi <= 30), interpolate=True,
                        color="lime", alpha=0.15)
    ax_rsi.set_ylim(0, 100)
    ax_rsi.set_ylabel("RSI", color="white", fontsize=8)
    ax_rsi.legend(loc="upper left", fontsize=7, facecolor=PANEL, labelcolor="white")
    plt.setp(ax_rsi.get_xticklabels(), visible=False)

# ── Panel 4: MACD ─────────────────────────────────────────────────────────────
macd_col = next((c for c in df.columns if c.startswith("MACD_") and "s" not in c.lower() and "h" not in c.lower()), None)
macd_s_col = next((c for c in df.columns if "MACDs" in c), None)
macd_h_col = next((c for c in df.columns if "MACDh" in c), None)

if macd_col and macd_s_col:
    macd_vals = df[macd_col].squeeze()
    sig_vals = df[macd_s_col].squeeze()
    ax_macd.plot(dates, macd_vals, color="#29b6f6", linewidth=1.2, label="MACD")
    ax_macd.plot(dates, sig_vals,  color="#ff7043", linewidth=1.2, label="Signal")
    if macd_h_col:
        hist_vals = df[macd_h_col].squeeze()
        colors_h = ["#26a69a" if v >= 0 else "#ef5350" for v in hist_vals]
        ax_macd.bar(dates, hist_vals, color=colors_h, width=1.0, alpha=0.6, label="Histogram")
    ax_macd.axhline(0, color="gray", linewidth=0.5)
    ax_macd.set_ylabel("MACD", color="white", fontsize=8)
    ax_macd.legend(loc="upper left", fontsize=7, facecolor=PANEL, labelcolor="white")

ax_macd.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax_macd.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
plt.setp(ax_macd.get_xticklabels(), rotation=30, ha="right", color="white", fontsize=8)

fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

# ── Latest Indicator Values ───────────────────────────────────────────────────
st.subheader("📋 Latest Indicator Values")
latest = df.iloc[-1]
mc1, mc2, mc3, mc4 = st.columns(4)
mc1.metric("Close", f"${float(latest['Close']):.2f}")
mc2.metric("RSI (14)", f"{float(latest['RSI']):.1f}" if "RSI" in df.columns and not pd.isna(latest["RSI"]) else "N/A")
if "SMA_20" in df.columns and not pd.isna(latest["SMA_20"]):
    mc3.metric("SMA 20", f"${float(latest['SMA_20']):.2f}")
if "SMA_50" in df.columns and not pd.isna(latest["SMA_50"]):
    mc4.metric("SMA 50", f"${float(latest['SMA_50']):.2f}")
