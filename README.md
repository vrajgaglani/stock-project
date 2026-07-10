# 📈 Stock Market Portfolio Tracker & Analyzer

A Python-based stock market analysis dashboard that fetches live data via the **yfinance API**, computes technical indicators, generates **buy/sell signals**, and displays a real-time **P&L dashboard** with portfolio allocation and sector-wise exposure charts.

> **Tech Stack:** Python · Pandas · yfinance · Matplotlib · mplfinance · Streamlit

## Features

- **Live Stock Data** — Real-time quotes and OHLCV history via yfinance API
- **Technical Indicators** — SMA, EMA, RSI, MACD, Bollinger Bands (pandas-ta)
- **Buy/Sell Signal Generation** — Signals from SMA crossovers (Golden/Death Cross), RSI overbought/oversold, and MACD crossovers
- **Portfolio P&L Dashboard** — Track positions, cost basis, market value, and unrealised P&L
- **Portfolio Allocation Chart** — Matplotlib pie chart by holding
- **Sector-wise Exposure** — Matplotlib pie + bar charts showing portfolio split by GICS sector
- **Stock Screener** — Filter large-cap stocks by P/E, market cap, dividend yield, and beta
- **News Feed** — Latest headlines per ticker

## Tech Stack

| Layer | Library |
|---|---|
| UI | Streamlit |
| Data | yfinance, pandas |
| Charts | **Matplotlib**, mplfinance |
| Analysis | pandas-ta |
| Storage | JSON (local) |

## Getting Started

### Prerequisites

- Python 3.9+

### Installation

```bash
git clone https://github.com/vrajgaglani/stock-project.git
cd stock-project
pip install -r requirements.txt
```

### Run the App

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

## Project Structure

```
stock-project/
├── app.py                        # Home — candlestick chart + signals + news
├── requirements.txt
├── README.md
├── .gitignore
├── src/
│   ├── data_fetcher.py           # yfinance wrappers (quotes, history, news)
│   ├── technical.py              # SMA, EMA, RSI, MACD, BB + signal generation
│   ├── portfolio.py              # Portfolio CRUD + P&L calculation
│   └── screener.py               # Stock screener with fundamental filters
├── pages/
│   ├── 1_Portfolio.py            # P&L dashboard + allocation + sector exposure
│   ├── 2_Technical_Analysis.py   # 4-panel Matplotlib chart with signals
│   └── 3_Screener.py             # Fundamental screener UI
└── tests/
    ├── test_data_fetcher.py
    ├── test_technical.py
    └── test_portfolio.py
```

## Signal Logic

| Signal | Trigger |
|---|---|
| 🟢 BUY | RSI < 30 (oversold) · MACD bullish crossover · Golden Cross (SMA20 > SMA50) |
| 🔴 SELL | RSI > 70 (overbought) · MACD bearish crossover · Death Cross (SMA20 < SMA50) |
| 🟡 HOLD | No trigger conditions met |

## License

MIT
