"""Wrappers around yfinance for fetching stock data."""

from __future__ import annotations

import yfinance as yf
import pandas as pd
from typing import Optional


def get_stock_info(ticker: str) -> dict:
    """Return basic company info for *ticker*."""
    stock = yf.Ticker(ticker)
    info = stock.info
    keys = [
        "shortName", "sector", "industry", "country",
        "marketCap", "trailingPE", "forwardPE",
        "dividendYield", "beta", "fiftyTwoWeekHigh",
        "fiftyTwoWeekLow", "currentPrice", "volume",
        "averageVolume", "longBusinessSummary",
    ]
    return {k: info.get(k) for k in keys}


def get_price_history(
    ticker: str,
    period: str = "1y",
    interval: str = "1d",
) -> pd.DataFrame:
    """
    Fetch OHLCV history.

    Parameters
    ----------
    ticker : str  e.g. "AAPL"
    period : str  yfinance period string, e.g. "1d", "5d", "1mo", "3mo", "1y", "2y", "5y"
    interval : str  yfinance interval string, e.g. "1m", "5m", "1h", "1d", "1wk"
    """
    df = yf.download(ticker, period=period, interval=interval, progress=False)
    df.index = pd.to_datetime(df.index)
    return df


def get_multiple_quotes(tickers: list[str]) -> pd.DataFrame:
    """
    Fetch the latest closing price for a list of tickers.

    Returns a DataFrame with columns: Ticker, Price, Change, Change%.
    """
    rows = []
    for t in tickers:
        try:
            hist = yf.download(t, period="2d", interval="1d", progress=False)
            if len(hist) < 2:
                continue
            prev_close = float(hist["Close"].iloc[-2])
            curr_close = float(hist["Close"].iloc[-1])
            change = curr_close - prev_close
            change_pct = (change / prev_close) * 100
            rows.append(
                {
                    "Ticker": t,
                    "Price": round(curr_close, 2),
                    "Change": round(change, 2),
                    "Change %": round(change_pct, 2),
                }
            )
        except Exception:
            continue
    return pd.DataFrame(rows)


def get_news(ticker: str, limit: int = 8) -> list[dict]:
    """Return recent news items for *ticker*."""
    stock = yf.Ticker(ticker)
    news = stock.news or []
    return news[:limit]
