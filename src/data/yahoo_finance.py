"""Download daily closing prices from Yahoo Finance."""

import pandas as pd
import yfinance as yf

SYMBOLS = ("TSLA", "BRK-B", "^GSPC")


def download_prices(period: str = "1y") -> pd.DataFrame:
    """Return daily closing prices for the three instruments."""

    try:
        data = yf.download(
            list(SYMBOLS),
            period=period,
            interval="1d",
            auto_adjust=False,
            progress=False,
            threads=False,
            timeout=15,
        )
    except Exception as error:
        raise RuntimeError(
            "Unable to download market data from Yahoo Finance."
        ) from error

    if data.empty:
        raise ValueError("Yahoo Finance returned no data.")

    if "Close" not in data.columns:
        raise ValueError("Closing prices are unavailable.")

    prices = data["Close"].copy()

    for symbol in SYMBOLS:
        if symbol not in prices.columns or prices[symbol].isna().all():
            raise ValueError(f"No valid prices available for {symbol}.")

    return prices.loc[:, list(SYMBOLS)].sort_index()
