"""Portfolio tracker page."""

import streamlit as st
import plotly.express as px
import pandas as pd

from src.portfolio import add_position, remove_position, get_portfolio_summary

st.set_page_config(page_title="Portfolio", page_icon="💼", layout="wide")
st.title("💼 Portfolio Tracker")

# ── Add Position ─────────────────────────────────────────────────────────────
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

# ── Summary ───────────────────────────────────────────────────────────────────
st.subheader("Portfolio Summary")

with st.spinner("Fetching current prices…"):
    summary = get_portfolio_summary()

if summary.empty:
    st.info("Your portfolio is empty. Add positions above to get started.")
    st.stop()

# Style P&L column
def color_pnl(val):
    if isinstance(val, (int, float)):
        color = "green" if val >= 0 else "red"
        return f"color: {color}"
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

# ── Allocation Pie ────────────────────────────────────────────────────────────
st.subheader("📊 Allocation")
alloc_df = summary[["Ticker"]].copy()
alloc_df["Market Value"] = numeric_mv
alloc_df = alloc_df.dropna(subset=["Market Value"])

if not alloc_df.empty:
    fig = px.pie(
        alloc_df,
        names="Ticker",
        values="Market Value",
        hole=0.4,
        template="plotly_dark",
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig, use_container_width=True)
