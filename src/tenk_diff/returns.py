"""Stock and market returns after each filing.

Usage: python -m tenk_diff.returns
Reads changes.csv and writes changes_returns.csv with each stock's return and its excess
over SPY for 1, 3 and 12 months (21, 63, 252 trading days).
"""

import pandas as pd

from tenk_diff.config import PROCESSED_DIR
from tenk_diff.prices import BENCHMARK, load_prices

HORIZONS = {"1m": 21, "3m": 63, "12m": 252}


def forward_return(prices, filing_date, days):
    """Return from the first close after the filing date to `days` trading days later."""
    # Enter the day after the filing, so a filing released after the close is
    # never traded on before it was public
    # "left" could buy at the filing day's close, using information that wasn't public yet.
    entry = prices.index.searchsorted(filing_date, side="right")
    exit = entry + days
    if exit >= len(prices):
        return None   # the window has not finished yet
    return prices.iloc[exit] / prices.iloc[entry] - 1


def main():
    df = pd.read_csv(PROCESSED_DIR / "changes.csv", parse_dates=["filing_date", "prev_filing_date"])
    market = load_prices(BENCHMARK)
    prices = {ticker: load_prices(ticker) for ticker in df["ticker"].unique()}


    for name, days in HORIZONS.items():
        stock = [forward_return(prices[t], d, days) for t, d in zip(df["ticker"], df["filing_date"])]
        bench = [forward_return(market, d, days) for d in df["filing_date"]]
        df[f"ret_{name}"] = stock
        df[f"excess_{name}"] = [None if s is None or b is None else s - b
                                for s, b in zip(stock, bench)]

    out = PROCESSED_DIR / "changes_returns.csv"
    df.to_csv(out, index=False)
    print(f"Saved {out}")
    print(df[[f"excess_{n}" for n in HORIZONS]].count().to_string())


if __name__=="__main__":
    main()