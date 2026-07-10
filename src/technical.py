"""Technical indicator calculations using pandas and pandas-ta."""

from __future__ import annotations

import pandas as pd
import pandas_ta as ta


def add_sma(df: pd.DataFrame, windows: list[int] = [20, 50, 200]) -> pd.DataFrame:
    """Add Simple Moving Average columns to *df*."""
    df = df.copy()
    for w in windows:
        df[f"SMA_{w}"] = ta.sma(df["Close"], length=w)
    return df


def add_ema(df: pd.DataFrame, windows: list[int] = [12, 26]) -> pd.DataFrame:
    """Add Exponential Moving Average columns to *df*."""
    df = df.copy()
    for w in windows:
        df[f"EMA_{w}"] = ta.ema(df["Close"], length=w)
    return df


def add_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """Add RSI column to *df*."""
    df = df.copy()
    df["RSI"] = ta.rsi(df["Close"], length=period)
    return df


def add_macd(df: pd.DataFrame) -> pd.DataFrame:
    """Add MACD, MACD Signal, and MACD Histogram columns to *df*."""
    df = df.copy()
    macd = ta.macd(df["Close"])
    if macd is not None:
        df = pd.concat([df, macd], axis=1)
    return df


def add_bollinger_bands(df: pd.DataFrame, period: int = 20, std: float = 2.0) -> pd.DataFrame:
    """Add Bollinger Bands to *df*."""
    df = df.copy()
    bbands = ta.bbands(df["Close"], length=period, std=std)
    if bbands is not None:
        df = pd.concat([df, bbands], axis=1)
    return df


def add_vwap(df: pd.DataFrame) -> pd.DataFrame:
    """Add VWAP column. Requires High, Low, Close, Volume columns."""
    df = df.copy()
    df["VWAP"] = ta.vwap(df["High"], df["Low"], df["Close"], df["Volume"])
    return df


def compute_all(df: pd.DataFrame) -> pd.DataFrame:
    """Add all common indicators to a copy of *df*."""
    df = add_sma(df)
    df = add_ema(df)
    df = add_rsi(df)
    df = add_macd(df)
    df = add_bollinger_bands(df)
    return df
