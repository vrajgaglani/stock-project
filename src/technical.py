"""Technical indicator calculations + buy/sell signal generation."""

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


def generate_signals(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate BUY / SELL / HOLD signals based on SMA crossover, RSI, and MACD.

    Rules
    -----
    BUY  : RSI < 30  OR  (MACD crosses above Signal)  OR  (SMA_20 crosses above SMA_50)
    SELL : RSI > 70  OR  (MACD crosses below Signal)  OR  (SMA_20 crosses below SMA_50)
    HOLD : everything else

    Adds columns:
        Signal        — "BUY" | "SELL" | "HOLD"
        Signal_Reason — human-readable explanation
    """
    df = df.copy()

    close = df["Close"].squeeze()
    rsi = df["RSI"].squeeze() if "RSI" in df.columns else None

    macd_col = next((c for c in df.columns if c.startswith("MACD_") and "s" not in c.lower() and "h" not in c.lower()), None)
    macd_s_col = next((c for c in df.columns if "MACDs" in c), None)

    sma20 = df["SMA_20"].squeeze() if "SMA_20" in df.columns else None
    sma50 = df["SMA_50"].squeeze() if "SMA_50" in df.columns else None

    signals = []
    reasons = []

    for i in range(len(df)):
        buy_reasons = []
        sell_reasons = []

        # RSI signals
        if rsi is not None and not pd.isna(rsi.iloc[i]):
            if rsi.iloc[i] < 30:
                buy_reasons.append(f"RSI oversold ({rsi.iloc[i]:.1f})")
            elif rsi.iloc[i] > 70:
                sell_reasons.append(f"RSI overbought ({rsi.iloc[i]:.1f})")

        # MACD crossover
        if macd_col and macd_s_col and i > 0:
            macd_now = df[macd_col].squeeze().iloc[i]
            macd_prev = df[macd_col].squeeze().iloc[i - 1]
            sig_now = df[macd_s_col].squeeze().iloc[i]
            sig_prev = df[macd_s_col].squeeze().iloc[i - 1]
            if not any(pd.isna(v) for v in [macd_now, macd_prev, sig_now, sig_prev]):
                if macd_prev < sig_prev and macd_now >= sig_now:
                    buy_reasons.append("MACD bullish crossover")
                elif macd_prev > sig_prev and macd_now <= sig_now:
                    sell_reasons.append("MACD bearish crossover")

        # SMA crossover
        if sma20 is not None and sma50 is not None and i > 0:
            s20_now, s20_prev = sma20.iloc[i], sma20.iloc[i - 1]
            s50_now, s50_prev = sma50.iloc[i], sma50.iloc[i - 1]
            if not any(pd.isna(v) for v in [s20_now, s20_prev, s50_now, s50_prev]):
                if s20_prev < s50_prev and s20_now >= s50_now:
                    buy_reasons.append("Golden Cross (SMA20 > SMA50)")
                elif s20_prev > s50_prev and s20_now <= s50_now:
                    sell_reasons.append("Death Cross (SMA20 < SMA50)")

        if buy_reasons:
            signals.append("BUY")
            reasons.append("; ".join(buy_reasons))
        elif sell_reasons:
            signals.append("SELL")
            reasons.append("; ".join(sell_reasons))
        else:
            signals.append("HOLD")
            reasons.append("")

    df["Signal"] = signals
    df["Signal_Reason"] = reasons
    return df


def compute_all(df: pd.DataFrame) -> pd.DataFrame:
    """Add all indicators and signals to a copy of *df*."""
    df = add_sma(df)
    df = add_ema(df)
    df = add_rsi(df)
    df = add_macd(df)
    df = add_bollinger_bands(df)
    df = generate_signals(df)
    return df
