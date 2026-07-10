"""Simple stock screener — filters a watchlist by fundamental criteria."""

from __future__ import annotations

import yfinance as yf
import pandas as pd

# A default watchlist of popular tickers to screen
DEFAULT_WATCHLIST = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK-B",
    "JPM", "V", "UNH", "JNJ", "XOM", "PG", "MA", "HD", "CVX", "LLY",
    "ABBV", "BAC", "PFE", "KO", "AVGO", "PEP", "TMO", "COST", "MRK",
    "WMT", "CSCO", "ACN",
]


def screen_stocks(
    tickers: list[str] | None = None,
    max_pe: float | None = None,
    min_market_cap: float | None = None,
    min_dividend_yield: float | None = None,
    max_beta: float | None = None,
) -> pd.DataFrame:
    """
    Fetch info for *tickers* and apply the given filters.

    Returns a DataFrame with key fundamentals for stocks that pass.
    """
    tickers = tickers or DEFAULT_WATCHLIST
    rows = []
    for t in tickers:
        try:
            info = yf.Ticker(t).info
            row = {
                "Ticker": t,
                "Name": info.get("shortName"),
                "Sector": info.get("sector"),
                "Price": info.get("currentPrice"),
                "Market Cap ($B)": round(info.get("marketCap", 0) / 1e9, 2) if info.get("marketCap") else None,
                "P/E (TTM)": info.get("trailingPE"),
                "Fwd P/E": info.get("forwardPE"),
                "Div Yield %": round(info.get("dividendYield", 0) * 100, 2) if info.get("dividendYield") else 0.0,
                "Beta": info.get("beta"),
                "52W High": info.get("fiftyTwoWeekHigh"),
                "52W Low": info.get("fiftyTwoWeekLow"),
            }
            rows.append(row)
        except Exception:
            continue

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    if max_pe is not None:
        df = df[df["P/E (TTM)"].fillna(float("inf")) <= max_pe]
    if min_market_cap is not None:
        df = df[df["Market Cap ($B)"].fillna(0) >= min_market_cap]
    if min_dividend_yield is not None:
        df = df[df["Div Yield %"].fillna(0) >= min_dividend_yield]
    if max_beta is not None:
        df = df[df["Beta"].fillna(float("inf")) <= max_beta]

    return df.reset_index(drop=True)
