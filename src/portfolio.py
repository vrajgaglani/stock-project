"""Portfolio management: add/remove positions, compute P&L."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict
from typing import Optional

import pandas as pd
import yfinance as yf

PORTFOLIO_FILE = "portfolio.json"


@dataclass
class Position:
    ticker: str
    shares: float
    avg_cost: float  # cost per share in USD


def _load() -> list[Position]:
    if not os.path.exists(PORTFOLIO_FILE):
        return []
    with open(PORTFOLIO_FILE) as f:
        data = json.load(f)
    return [Position(**p) for p in data]


def _save(positions: list[Position]) -> None:
    with open(PORTFOLIO_FILE, "w") as f:
        json.dump([asdict(p) for p in positions], f, indent=2)


def add_position(ticker: str, shares: float, avg_cost: float) -> None:
    """Add or update a position. If ticker exists, averages in the new purchase."""
    positions = _load()
    for pos in positions:
        if pos.ticker.upper() == ticker.upper():
            total_shares = pos.shares + shares
            pos.avg_cost = (pos.shares * pos.avg_cost + shares * avg_cost) / total_shares
            pos.shares = total_shares
            _save(positions)
            return
    positions.append(Position(ticker=ticker.upper(), shares=shares, avg_cost=avg_cost))
    _save(positions)


def remove_position(ticker: str) -> bool:
    """Remove a position by ticker. Returns True if found."""
    positions = _load()
    new_positions = [p for p in positions if p.ticker.upper() != ticker.upper()]
    if len(new_positions) == len(positions):
        return False
    _save(new_positions)
    return True


def get_portfolio_summary() -> pd.DataFrame:
    """
    Return a DataFrame with columns:
    Ticker, Shares, Avg Cost, Current Price, Market Value, P&L, P&L %
    """
    positions = _load()
    if not positions:
        return pd.DataFrame()

    rows = []
    for pos in positions:
        try:
            hist = yf.download(pos.ticker, period="1d", interval="1d", progress=False)
            current_price = float(hist["Close"].iloc[-1]) if not hist.empty else None
        except Exception:
            current_price = None

        market_value = (current_price * pos.shares) if current_price else None
        cost_basis = pos.avg_cost * pos.shares
        pnl = (market_value - cost_basis) if market_value is not None else None
        pnl_pct = ((pnl / cost_basis) * 100) if pnl is not None and cost_basis else None

        rows.append(
            {
                "Ticker": pos.ticker,
                "Shares": pos.shares,
                "Avg Cost": round(pos.avg_cost, 2),
                "Current Price": round(current_price, 2) if current_price else "N/A",
                "Market Value": round(market_value, 2) if market_value else "N/A",
                "P&L ($)": round(pnl, 2) if pnl is not None else "N/A",
                "P&L (%)": round(pnl_pct, 2) if pnl_pct is not None else "N/A",
            }
        )
    return pd.DataFrame(rows)
