"""Tests for technical indicator calculations."""

import pytest
import pandas as pd
import numpy as np
from src.technical import add_sma, add_ema, add_rsi, add_macd, add_bollinger_bands


def _sample_df(n: int = 300) -> pd.DataFrame:
    """Generate a synthetic OHLCV DataFrame."""
    np.random.seed(42)
    close = 100 + np.cumsum(np.random.randn(n) * 1.5)
    df = pd.DataFrame(
        {
            "Open": close * (1 - np.random.uniform(0, 0.01, n)),
            "High": close * (1 + np.random.uniform(0, 0.01, n)),
            "Low": close * (1 - np.random.uniform(0, 0.01, n)),
            "Close": close,
            "Volume": np.random.randint(1_000_000, 10_000_000, n).astype(float),
        }
    )
    return df


def test_sma_columns():
    df = add_sma(_sample_df(), windows=[20, 50])
    assert "SMA_20" in df.columns
    assert "SMA_50" in df.columns


def test_ema_columns():
    df = add_ema(_sample_df(), windows=[12, 26])
    assert "EMA_12" in df.columns
    assert "EMA_26" in df.columns


def test_rsi_range():
    df = add_rsi(_sample_df())
    assert "RSI" in df.columns
    rsi = df["RSI"].dropna()
    assert (rsi >= 0).all() and (rsi <= 100).all()


def test_macd_columns():
    df = add_macd(_sample_df())
    macd_cols = [c for c in df.columns if "MACD" in c]
    assert len(macd_cols) >= 1


def test_bollinger_bands_columns():
    df = add_bollinger_bands(_sample_df())
    upper = [c for c in df.columns if c.startswith("BBU_")]
    lower = [c for c in df.columns if c.startswith("BBL_")]
    assert upper and lower
