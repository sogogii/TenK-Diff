"""Daily adjusted closing prices, downloaded once and cached as CSV.

Source: Yahoo Finance via yfinance. It is unofficial and can break, which is why
prices are cached; to switch sources, only this file needs to change.
"""

import pandas as pd
import yfinance as yf

from tenk_diff.config import DATA_DIR

PRICE_DIR = DATA_DIR / "prices"
START = "2005-01-01"
BENCHMARK = "SPY"   # S&P 500 ETF


def load_prices(ticker):
    """Adjusted daily closes for a ticker, indexed by date."""
    path = PRICE_DIR / f"{ticker}.csv"
    if not path.exists():
        PRICE_DIR.mkdir(parents=True, exist_ok=True)
        history = yf.Ticker(ticker).history(start=START, auto_adjust=True)
        if history.empty:
            raise RuntimeError(f"No prices for {ticker}")
        close = history["Close"]
        close.index = close.index.tz_localize(None).normalize()   # drop time zone and time
        close.rename("close").to_csv(path, index_label="date")
    return pd.read_csv(path, index_col="date", parse_dates=True)["close"]