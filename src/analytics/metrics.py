"""Financial performance metrics for aligned daily market prices."""

import numpy as np
import pandas as pd

SYMBOLS = ("TSLA", "BRK-B", "^GSPC")
BENCHMARK = "^GSPC"


def validate_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Validate aligned prices before financial calculations."""

    if not isinstance(prices, pd.DataFrame) or prices.empty:
        raise ValueError("The price dataset is empty or invalid.")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise TypeError("A DatetimeIndex is required.")

    if prices.index.hasnans:
        raise ValueError("Missing trading dates.")

    if not prices.index.is_unique:
        raise ValueError("Duplicate trading dates.")

    if not prices.index.is_monotonic_increasing:
        raise ValueError("Trading dates must be sorted.")

    if not prices.columns.is_unique:
        raise ValueError("Duplicate instrument columns.")

    missing = [symbol for symbol in SYMBOLS if symbol not in prices.columns]

    if missing:
        raise ValueError(f"Missing instruments: {missing}")

    frame = (
        prices.loc[:, list(SYMBOLS)].apply(pd.to_numeric, errors="coerce").astype(float)
    )

    if len(frame) < 2:
        raise ValueError("At least two common price observations are required.")

    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError("Prices must be finite and complete.")

    if (frame <= 0).any().any():
        raise ValueError("Prices must be strictly positive.")

    return frame


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate simple returns between consecutive observations.

    Returns are expressed in decimal units.
    The first observation is undefined.
    """

    frame = validate_prices(prices)

    return frame.pct_change(fill_method=None)


def cumulative_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate cumulative performance relative to the first price."""

    frame = validate_prices(prices)

    return frame.div(frame.iloc[0]) - 1


def base_100(prices: pd.DataFrame) -> pd.DataFrame:
    """Normalize each instrument to 100 on the first trading date."""

    frame = validate_prices(prices)

    return frame.div(frame.iloc[0]) * 100


def total_performance(prices: pd.DataFrame) -> pd.Series:
    """Calculate total performance over the selected period."""

    cumulative = cumulative_returns(prices)

    return cumulative.iloc[-1].rename("performance")


def relative_performance(prices: pd.DataFrame) -> pd.Series:
    """Calculate stock performance minus benchmark performance.

    Results are decimal differences.
    Multiply by 100 for display in percentage points.
    """

    performance = total_performance(prices)

    stocks = performance.drop(BENCHMARK)

    return stocks.sub(performance[BENCHMARK]).rename("excess")
