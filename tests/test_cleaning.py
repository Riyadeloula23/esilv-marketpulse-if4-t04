"""Unit tests for market data cleaning and alignment."""

import numpy as np
import pandas as pd
import pytest

from src.data.cleaning import align, quality_note
from src.data.provider import DataError


@pytest.fixture
def prices():
    """Create deterministic synthetic market prices."""

    data = pd.DataFrame(
        {
            "TSLA": [100, 105, 110, 108, 115, 120],
            "BRK-B": [200, 202, 205, 210, 212, 215],
            "^GSPC": [5000, 5050, 5100, 5080, 5150, 5200],
        },
        index=pd.bdate_range("2025-01-06", periods=6),
        dtype=float,
    )

    data.attrs["source"] = "Synthetic data"
    data.attrs["frequency"] = "1d"

    return data


def test_clean_dataset(prices):
    result = align(prices)

    assert result.shape == (6, 3)
    assert result.index.name == "Date"
    assert result.attrs["diagnostics"]["removed_dates"] == 0


def test_metadata_preservation(prices):
    result = align(prices)

    assert result.attrs["source"] == "Synthetic data"
    assert result.attrs["frequency"] == "1d"


def test_multiple_invalid_observations(prices):
    prices.iloc[0, 0] = np.nan
    prices.iloc[1, 1] = -50
    prices.iloc[2, 2] = 0
    prices.iloc[3, 0] = np.inf

    result = align(prices)
    diagnostics = result.attrs["diagnostics"]

    assert diagnostics["initial_observations"] == 6
    assert diagnostics["final_observations"] == 2
    assert diagnostics["removed_dates"] == 4
    assert diagnostics["missing_values"]["TSLA"] == 1
    assert diagnostics["infinite_values"]["TSLA"] == 1
    assert diagnostics["non_positive_prices"]["BRK-B"] == 1
    assert diagnostics["non_positive_prices"]["^GSPC"] == 1


def test_non_numeric_values(prices):
    prices = prices.astype(object)
    prices.iloc[0, 0] = "invalid"

    result = align(prices)

    assert len(result) == 5
    assert result.attrs["diagnostics"]["non_numeric_values"]["TSLA"] == 1


def test_common_trading_dates(prices):
    prices.iloc[0, 0] = np.nan
    prices.iloc[1, 1] = np.nan

    result = align(prices)

    assert len(result) == 4
    assert result.index.equals(prices.index[2:])
    assert not result.isna().any().any()


def test_excluded_dates(prices):
    prices.iloc[0, 0] = np.nan

    result = align(prices)

    assert result.attrs["diagnostics"]["excluded_dates"] == ["2025-01-06"]


def test_multiple_errors_on_same_date(prices):
    prices.iloc[0, 0] = np.nan
    prices.iloc[0, 1] = -10
    prices.iloc[0, 2] = np.inf

    result = align(prices)

    assert result.attrs["diagnostics"]["removed_dates"] == 1
    assert len(result) == 5


def test_invalid_date_index(prices):
    prices = prices.reset_index(drop=True)

    with pytest.raises(DataError):
        align(prices)


def test_invalid_trading_date(prices):
    prices.index = pd.DatetimeIndex([pd.NaT, *prices.index[1:]])

    with pytest.raises(DataError):
        align(prices)


def test_duplicate_instruments(prices):
    duplicated = pd.concat([prices, prices[["TSLA"]]], axis=1)

    with pytest.raises(DataError):
        align(duplicated)


def test_quality_summary(prices):
    result = align(prices)
    summary = quality_note(result)

    assert "6 common trading dates" in summary
    assert "0 invalid dates excluded" in summary


def test_missing_diagnostics(prices):
    with pytest.raises(DataError):
        quality_note(prices)


def test_no_price_imputation(prices):
    excluded_date = prices.index[2]
    prices.iloc[2, 0] = np.nan

    result = align(prices)

    assert excluded_date not in result.index
    assert len(result) == 5


def test_original_dataset_preserved(prices):
    original = prices.copy(deep=True)

    align(prices)

    pd.testing.assert_frame_equal(prices, original)
    assert "diagnostics" not in prices.attrs


def test_duplicate_trading_dates(prices):
    duplicated = pd.concat([prices, prices.iloc[[0]]])

    with pytest.raises(DataError, match="Duplicate"):
        align(duplicated)


def test_unsorted_trading_dates(prices):
    shuffled = prices.iloc[::-1]

    result = align(shuffled)

    assert result.index.is_monotonic_increasing
    assert result.index.is_unique

    pd.testing.assert_frame_equal(
        result,
        prices.rename_axis("Date"),
        check_freq=False,
    )


def test_insufficient_common_dates(prices):
    incomplete = prices.iloc[:1]

    with pytest.raises(DataError, match="Not enough"):
        align(incomplete)


def test_empty_price_dataset():
    with pytest.raises(DataError, match="empty"):
        align(pd.DataFrame())


def test_misaligned_trading_dates(prices):
    tesla = prices["TSLA"].iloc[:-1]
    berkshire = prices["BRK-B"].iloc[1:]
    benchmark = prices["^GSPC"].iloc[1:-1]

    unaligned = pd.concat(
        [tesla, berkshire, benchmark],
        axis=1,
    )

    result = align(unaligned)

    expected_dates = prices.index[1:-1]

    assert result.index.equals(expected_dates)
    assert result.columns.tolist() == ["TSLA", "BRK-B", "^GSPC"]
    assert result.attrs["diagnostics"]["removed_dates"] == 2

    pd.testing.assert_frame_equal(
        result,
        prices.iloc[1:-1].rename_axis("Date"),
        check_freq=False,
    )


def test_missing_required_instrument(prices):
    incomplete = prices.drop(columns=["BRK-B"])

    with pytest.raises(DataError, match="Missing"):
        align(incomplete)
