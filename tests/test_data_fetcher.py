"""Tests for data_fetcher module (uses live yfinance — requires internet)."""

import pytest
import pandas as pd
from src.data_fetcher import get_price_history, get_stock_info, get_multiple_quotes


def test_price_history_returns_dataframe():
    df = get_price_history("AAPL", period="1mo")
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert "Close" in df.columns


def test_price_history_columns():
    df = get_price_history("MSFT", period="5d")
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        assert col in df.columns, f"Missing column: {col}"


def test_stock_info_keys():
    info = get_stock_info("AAPL")
    assert isinstance(info, dict)
    assert "shortName" in info
    assert "marketCap" in info


def test_multiple_quotes():
    df = get_multiple_quotes(["AAPL", "MSFT"])
    assert isinstance(df, pd.DataFrame)
    if not df.empty:
        assert "Ticker" in df.columns
        assert "Price" in df.columns
