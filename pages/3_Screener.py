"""Stock screener page."""

import streamlit as st
import pandas as pd

from src.screener import screen_stocks, DEFAULT_WATCHLIST

st.set_page_config(page_title="Stock Screener", page_icon="🔍", layout="wide")
st.title("🔍 Stock Screener")

st.markdown(
    "Filter a watchlist of 30 large-cap stocks by fundamental criteria. "
    "Leave a filter blank to skip it."
)

with st.form("screener_form"):
    col1, col2, col3, col4 = st.columns(4)
    max_pe = col1.number_input("Max P/E Ratio", min_value=0.0, value=0.0, step=1.0,
                               help="0 = no filter")
    min_cap = col2.number_input("Min Market Cap ($B)", min_value=0.0, value=0.0, step=10.0,
                                help="0 = no filter")
    min_div = col3.number_input("Min Dividend Yield (%)", min_value=0.0, value=0.0, step=0.5,
                                help="0 = no filter")
    max_beta = col4.number_input("Max Beta", min_value=0.0, value=0.0, step=0.1,
                                 help="0 = no filter")

    custom_tickers = st.text_input(
        "Custom Watchlist (comma-separated, leave blank for default)",
        placeholder="AAPL, MSFT, GOOGL",
    )

    submitted = st.form_submit_button("🔍 Screen", use_container_width=True)

if submitted:
    tickers = (
        [t.strip().upper() for t in custom_tickers.split(",") if t.strip()]
        if custom_tickers.strip()
        else None
    )

    with st.spinner("Fetching data… this may take a moment for large lists"):
        results = screen_stocks(
            tickers=tickers,
            max_pe=max_pe if max_pe > 0 else None,
            min_market_cap=min_cap if min_cap > 0 else None,
            min_dividend_yield=min_div if min_div > 0 else None,
            max_beta=max_beta if max_beta > 0 else None,
        )

    if results.empty:
        st.warning("No stocks matched your criteria.")
    else:
        st.success(f"Found **{len(results)}** matching stocks.")
        st.dataframe(results, use_container_width=True)
else:
    st.info("Set your filters above and click **Screen** to start.")
    st.markdown(f"**Default watchlist ({len(DEFAULT_WATCHLIST)} stocks):** " +
                ", ".join(DEFAULT_WATCHLIST))
