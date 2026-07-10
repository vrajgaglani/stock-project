"""Tests for portfolio module (file-based, no network calls)."""

import os
import json
import pytest
from src.portfolio import add_position, remove_position, _load, _save, PORTFOLIO_FILE


@pytest.fixture(autouse=True)
def clean_portfolio(tmp_path, monkeypatch):
    """Redirect portfolio file to a temp path for each test."""
    monkeypatch.chdir(tmp_path)
    yield
    # cleanup handled by tmp_path fixture


def test_add_position():
    add_position("AAPL", 10, 150.0)
    positions = _load()
    assert len(positions) == 1
    assert positions[0].ticker == "AAPL"
    assert positions[0].shares == 10
    assert positions[0].avg_cost == 150.0


def test_add_position_averages():
    add_position("AAPL", 10, 100.0)
    add_position("AAPL", 10, 200.0)
    positions = _load()
    assert len(positions) == 1
    assert positions[0].avg_cost == 150.0
    assert positions[0].shares == 20


def test_remove_position():
    add_position("TSLA", 5, 250.0)
    removed = remove_position("TSLA")
    assert removed is True
    assert len(_load()) == 0


def test_remove_nonexistent():
    removed = remove_position("NVDA")
    assert removed is False


def test_multiple_positions():
    add_position("AAPL", 10, 150.0)
    add_position("MSFT", 5, 300.0)
    positions = _load()
    assert len(positions) == 2
    tickers = {p.ticker for p in positions}
    assert tickers == {"AAPL", "MSFT"}
