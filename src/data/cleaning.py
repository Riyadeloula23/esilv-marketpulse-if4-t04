"""Clean and align historical closing prices."""

import numpy as np
import pandas as pd

from .yahoo_finance import SYMBOLS

INDEX = "^GSPC"


class DataError(ValueError):
    """Raised when market data cannot be used."""


def align(prices: pd.DataFrame) -> pd.DataFrame:
    """Keep valid closing prices on common trading dates."""

    if prices.empty:
        raise DataError("The price dataset is empty.")

    missing = set(SYMBOLS) - set(prices.columns)
    if missing:
        raise DataError(f"Missing instruments: {sorted(missing)}")

    if not prices.columns.is_unique:
        raise DataError("Duplicate instrument columns.")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise DataError("A DatetimeIndex is required.")

    df = prices.loc[:, list(SYMBOLS)].copy()

    if df.index.tz is not None:
        df.index = df.index.tz_convert("America/New_York").tz_localize(None)

    df.index = df.index.normalize()
    df.index.name = "Date"

    if df.index.hasnans:
        raise DataError("Invalid trading dates.")

    if not df.index.is_unique:
        raise DataError("Duplicate trading dates.")

    df = df.sort_index()
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df.replace([np.inf, -np.inf], np.nan)

    # Keep only dates with valid prices for all instruments.
    df = df.where(df > 0).dropna(how="any")

    if len(df) < 2:
        raise DataError("Not enough common trading dates.")

    return df
