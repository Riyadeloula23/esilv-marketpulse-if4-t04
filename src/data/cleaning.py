"""Validate, clean and align historical market prices."""

import numpy as np
import pandas as pd

from .provider import SYMBOLS, DataError

INDEX = "^GSPC"


def align(prices: pd.DataFrame) -> pd.DataFrame:
    """Return valid prices aligned on common trading dates."""

    if not isinstance(prices, pd.DataFrame) or prices.empty:
        raise DataError("The price dataset is empty or invalid.")

    if not prices.columns.is_unique:
        raise DataError("Duplicate instrument columns.")

    missing = [symbol for symbol in SYMBOLS if symbol not in prices.columns]

    if missing:
        raise DataError(f"Missing instruments: {missing}")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise DataError("Invalid date index.")

    data = prices.loc[:, list(SYMBOLS)].copy()

    if data.index.hasnans:
        raise DataError("Invalid trading dates.")

    if data.index.tz is not None:
        data.index = data.index.tz_convert("America/New_York").tz_localize(None)

    data.index = data.index.normalize()

    if not data.index.is_unique:
        raise DataError("Duplicate trading dates.")

    data = data.sort_index()

    # Identify invalid observations before cleaning
    missing_values = data.isna()
    numeric = data.apply(pd.to_numeric, errors="coerce").astype(float)

    non_numeric = numeric.isna() & ~missing_values
    infinite = np.isinf(numeric)
    non_positive = (numeric <= 0) & ~infinite

    # Keep only valid trading dates shared by all instruments
    invalid = missing_values | non_numeric | infinite | non_positive
    valid_dates = ~invalid.any(axis=1)

    clean = numeric.loc[valid_dates].copy()
    clean.index.name = "Date"

    if len(clean) < 2:
        raise DataError("Not enough common price observations.")

    # Preserve acquisition metadata
    clean.attrs = prices.attrs.copy()

    # Record data quality diagnostics
    clean.attrs["diagnostics"] = {
        "initial_observations": len(data),
        "final_observations": len(clean),
        "removed_dates": len(data) - len(clean),
        "excluded_dates": data.index[~valid_dates].strftime("%Y-%m-%d").tolist(),
        "missing_values": missing_values.sum().to_dict(),
        "non_numeric_values": non_numeric.sum().to_dict(),
        "infinite_values": infinite.sum().to_dict(),
        "non_positive_prices": non_positive.sum().to_dict(),
        "first_common_date": str(clean.index.min().date()),
        "last_common_date": str(clean.index.max().date()),
    }

    return clean


def quality_note(prices: pd.DataFrame) -> str:
    """Return a short data quality summary for the dashboard."""

    diagnostics = prices.attrs.get("diagnostics")

    if not diagnostics:
        raise DataError("Data quality diagnostics are unavailable.")

    return (
        f"{diagnostics['final_observations']} common trading dates. "
        f"{diagnostics['removed_dates']} invalid dates excluded. "
        f"Period: {diagnostics['first_common_date']} "
        f"to {diagnostics['last_common_date']}."
    )
