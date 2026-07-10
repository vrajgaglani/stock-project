"""Portfolio tracker page — P&L dashboard + sector-wise exposure."""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf

from src.portfolio import add_position, remove_position, get_portfolio_summary

st.set_page_config(page_title="Portfolio", page_icon="💼", layout="wide")
plt.style.use("dark_background")
st.title("💼 Portfolio Tracker")

# ── Add Position ──────────────────────────────────────────────────────────────
with st.expander("➕ Add / Update Position"):
    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
    new_ticker = c1.text_input("Ticker", placeholder="AAPL").upper().strip()
    new_shares = c2.number_input("Shares", min_value=0.001, value=1.0, step=0.001)
    new_cost = c3.number_input("Avg Cost per Share ($)", min_value=0.01, value=100.0, step=0.01)
    if c4.button("Add", use_container_width=True) and new_ticker:
        add_position(new_ticker, new_shares, new_cost)
        st.success(f"Added {new_shares} shares of {new_ticker} @ ${new_cost:.2f}")
        st.rerun()

# ── Remove Position ───────────────────────────────────────────────────────────
with st.expander("➖ Remove Position"):
    rm_ticker = st.text_input("Ticker to remove", placeholder="TSLA").upper().strip()
    if st.button("Remove") and rm_ticker:
        removed = remove_position(rm_ticker)
        if removed:
            st.success(f"Removed {rm_ticker} from portfolio.")
        else:
            st.warning(f"{rm_ticker} not found in portfolio.")
        st.rerun()

# ── Summary Table ─────────────────────────────────────────────────────────────
st.subheader("Portfolio Summary")
with st.spinner("Fetching current prices…"):
    summary = get_portfolio_summary()

if summary.empty:
    st.info("Your portfolio is empty. Add positions above to get started.")
    st.stop()


def color_pnl(val):
    if isinstance(val, (int, float)):
        return "color: limegreen" if val >= 0 else "color: salmon"
    return ""


styled = summary.style.applymap(color_pnl, subset=["P&L ($)", "P&L (%)"])
st.dataframe(styled, use_container_width=True)

# ── Portfolio Totals ──────────────────────────────────────────────────────────
numeric_mv = pd.to_numeric(summary["Market Value"], errors="coerce")
numeric_pnl = pd.to_numeric(summary["P&L ($)"], errors="coerce")
total_value = numeric_mv.sum()
total_pnl = numeric_pnl.sum()
total_cost = (summary["Shares"] * summary["Avg Cost"]).sum()
total_pnl_pct = (total_pnl / total_cost * 100) if total_cost else 0

col1, col2, col3 = st.columns(3)
col1.metric("Total Market Value", f"${total_value:,.2f}")
col2.metric("Total P&L", f"${total_pnl:,.2f}", f"{total_pnl_pct:+.2f}%")
col3.metric("Total Cost Basis", f"${total_cost:,.2f}")

# ── Charts: Allocation + Sector Exposure ─────────────────────────────────────
alloc_df = summary[["Ticker"]].copy()
alloc_df["Market Value"] = numeric_mv
alloc_df = alloc_df.dropna(subset=["Market Value"])

# Fetch sector for each holding
sector_map = {}
for t in alloc_df["Ticker"]:
    try:
        info = yf.Ticker(t).info
        sector_map[t] = info.get("sector") or "Unknown"
    except Exception:
        sector_map[t] = "Unknown"

alloc_df["Sector"] = alloc_df["Ticker"].map(sector_map)
sector_df = alloc_df.groupby("Sector")["Market Value"].sum().reset_index()

if not alloc_df.empty:
    chart_col1, chart_col2 = st.columns(2)

    # — Allocation pie (by ticker) —
    with chart_col1:
        st.subheader("📊 Portfolio Allocation")
        fig1, ax1 = plt.subplots(figsize=(6, 5), facecolor="#0e1117")
        ax1.set_facecolor("#0e1117")
        wedges, texts, autotexts = ax1.pie(
            alloc_df["Market Value"],
            labels=alloc_df["Ticker"],
            autopct="%1.1f%%",
            startangle=140,
            wedgeprops=dict(width=0.6, edgecolor="#0e1117"),
            textprops=dict(color="white", fontsize=10),
        )
        for at in autotexts:
            at.set_fontsize(9)
        ax1.set_title("Allocation by Holding", color="white", fontsize=13, pad=12)
        fig1.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

    # — Sector exposure pie —
    with chart_col2:
        st.subheader("🏭 Sector-wise Exposure")
        fig2, ax2 = plt.subplots(figsize=(6, 5), facecolor="#0e1117")
        ax2.set_facecolor("#0e1117")
        wedges2, texts2, autotexts2 = ax2.pie(
            sector_df["Market Value"],
            labels=sector_df["Sector"],
            autopct="%1.1f%%",
            startangle=140,
            wedgeprops=dict(width=0.6, edgecolor="#0e1117"),
            textprops=dict(color="white", fontsize=10),
        )
        for at in autotexts2:
            at.set_fontsize(9)
        ax2.set_title("Exposure by Sector", color="white", fontsize=13, pad=12)
        fig2.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    # — Sector bar chart —
    st.subheader("📈 Sector Value Breakdown")
    fig3, ax3 = plt.subplots(figsize=(10, 4), facecolor="#0e1117")
    ax3.set_facecolor("#161b22")
    bars = ax3.bar(
        sector_df["Sector"],
        sector_df["Market Value"],
        color=plt.cm.tab10.colors[: len(sector_df)],
        edgecolor="#0e1117",
        width=0.5,
    )
    ax3.set_ylabel("Market Value ($)", color="white")
    ax3.set_title("Market Value by Sector", color="white", fontsize=13)
    ax3.tick_params(colors="white")
    ax3.spines[:].set_color("#333")
    for bar in bars:
        ax3.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + total_value * 0.005,
            f"${bar.get_height():,.0f}",
            ha="center", va="bottom", color="white", fontsize=9,
        )
    fig3.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)
