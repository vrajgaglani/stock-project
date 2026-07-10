# 📈 Stock Market Dashboard

A full-featured stock market analysis dashboard built with Python and Streamlit. Track portfolios, analyze technical indicators, and visualize real-time market data.

## Features

- **Real-time Stock Data** — Fetch live quotes and historical price data via `yfinance`
- **Technical Analysis** — SMA, EMA, RSI, MACD, Bollinger Bands
- **Portfolio Tracker** — Add/remove positions, track P&L, view allocation pie chart
- **Interactive Charts** — Candlestick charts with volume overlays (Plotly)
- **Stock Screener** — Filter stocks by market cap, P/E ratio, volume, and more
- **News Feed** — Latest news headlines for any ticker

## Tech Stack

| Layer | Library |
|---|---|
| UI | Streamlit |
| Data | yfinance, pandas |
| Charts | Plotly |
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
├── app.py                  # Streamlit entry point
├── requirements.txt
├── README.md
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── data_fetcher.py     # yfinance wrappers
│   ├── technical.py        # Technical indicator calculations
│   ├── portfolio.py        # Portfolio management logic
│   └── screener.py         # Stock screener
├── pages/
│   ├── 1_Portfolio.py
│   ├── 2_Technical_Analysis.py
│   └── 3_Screener.py
└── tests/
    ├── test_data_fetcher.py
    ├── test_technical.py
    └── test_portfolio.py
```

## Screenshots

Run `streamlit run app.py` to see the live dashboard.

## License

MIT
