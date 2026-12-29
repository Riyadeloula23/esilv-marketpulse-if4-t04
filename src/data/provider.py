"""Download historical market prices from Yahoo Finance."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import yfinance as yf

INDEX = "^GSPC"
SYMBOLS = ("TSLA", "BRK-B", INDEX)

PRICE_FIELDS = {
    "TSLA": "Adj Close",
    "BRK-B": "Adj Close",
    INDEX: "Close",
}


class DataError(ValueError):
    """Raised when market data cannot be processed."""


def extract_prices(data: pd.DataFrame) -> pd.DataFrame:
    """Extract adjusted stock prices and benchmark closing prices."""

    if data.empty:
        raise DataError("Yahoo Finance returned no data.")

    if not data.columns.is_unique:
        raise DataError("Duplicate market data columns.")

    if not isinstance(data.columns, pd.MultiIndex):
        raise DataError("Unexpected Yahoo Finance column format.")

    prices = {}

    for ticker, field in PRICE_FIELDS.items():
        key = (field, ticker)

        if key not in data.columns:
            key = (ticker, field)

        if key not in data.columns:
            raise DataError(f"Missing {field} for {ticker}.")

        series = data[key]

        if pd.to_numeric(series, errors="coerce").isna().all():
            raise DataError(f"No valid prices for {ticker}.")

        prices[ticker] = series

    return pd.DataFrame(prices).sort_index()


def download_prices() -> pd.DataFrame:
    """Download one calendar year of daily market prices."""

    now = datetime.now(ZoneInfo("America/New_York"))
    today = now.date()
    start = (pd.Timestamp(today) - pd.DateOffset(years=1)).date()

    # Exclude provisional daily prices before the regular US market close.
    # This conservative cutoff also applies on early closing days.
    before_close = now.hour < 16
    end = today - timedelta(days=1) if before_close else today

    try:
        data = yf.download(
            list(SYMBOLS),
            start=start.isoformat(),
            end=(end + timedelta(days=1)).isoformat(),
            interval="1d",
            auto_adjust=False,
            progress=False,
            threads=False,
            timeout=15,
        )
    except Exception as error:
        raise DataError("Yahoo Finance download failed.") from error

    prices = extract_prices(data)

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise DataError("Invalid date index.")

    if prices.index.hasnans:
        raise DataError("Invalid trading dates.")

    if prices.index.tz is not None:
        prices.index = prices.index.tz_convert("America/New_York").tz_localize(None)

    prices.index = prices.index.normalize()
    prices.index.name = "Date"

    prices = prices.loc[str(start) : str(end)]

    if prices.empty:
        raise DataError("No prices within the requested period.")

    prices.attrs = {
        "source": "Yahoo Finance",
        "frequency": "1d",
        "market_timezone": "America/New_York",
        "session_cutoff": "16:00",
        "current_day_excluded": before_close,
        "acquisition_date": now.isoformat(timespec="seconds"),
        "requested_start": str(start),
        "requested_end": str(end),
        "first_observation": str(prices.index.min().date()),
        "last_observation": str(prices.index.max().date()),
        "observations": len(prices),
        "price_fields": PRICE_FIELDS.copy(),
    }

    return prices
