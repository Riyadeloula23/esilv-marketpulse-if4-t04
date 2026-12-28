"""Tests for market data retrieval and cleaning."""

from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from src.data.cleaning import DataError, align
from src.data.yahoo_finance import download_prices


@pytest.fixture
def prices():
    dates = pd.date_range("2025-01-06", periods=5, freq="B")

    return pd.DataFrame(
        {
            "TSLA": [100.0, 105.0, 102.0, 110.0, 108.0],
            "BRK-B": [200.0, 202.0, 204.0, 203.0, 206.0],
            "^GSPC": [5000.0, 5050.0, 5030.0, 5100.0, 5120.0],
        },
        index=dates,
    )


def test_valid_prices(prices):
    result = align(prices)
    expected = prices.rename_axis("Date")
    pd.testing.assert_frame_equal(result, expected, check_freq=False)


@pytest.mark.parametrize("value", [np.nan, 0, -10, np.inf, -np.inf])
def test_invalid_prices(prices, value):
    prices.iloc[1, 0] = value
    result = align(prices)

    assert len(result) == 4
    assert prices.index[1] not in result.index


def test_duplicate_dates(prices):
    duplicated = pd.concat([prices, prices.iloc[[0]]])

    with pytest.raises(DataError, match="Duplicate trading dates"):
        align(duplicated)


def test_missing_instrument(prices):
    incomplete = prices.drop(columns=["^GSPC"])

    with pytest.raises(DataError, match="Missing instruments"):
        align(incomplete)


def test_empty_dataset():
    with pytest.raises(DataError, match="empty"):
        align(pd.DataFrame())


def test_chronological_order(prices):
    result = align(prices.iloc[::-1])

    assert result.index.is_monotonic_increasing


def test_insufficient_data(prices):
    with pytest.raises(DataError, match="Not enough"):
        align(prices.iloc[:1])


def test_original_data_unchanged(prices):
    original = prices.copy()
    align(prices)

    pd.testing.assert_frame_equal(prices, original)


@patch("src.data.yahoo_finance.yf.download")
def test_download_prices(mock_download, prices):
    mock_download.return_value = pd.concat({"Close": prices}, axis=1)

    result = download_prices()

    pd.testing.assert_frame_equal(result, prices)
    mock_download.assert_called_once()


@patch("src.data.yahoo_finance.yf.download")
def test_empty_download(mock_download):
    mock_download.return_value = pd.DataFrame()

    with pytest.raises(ValueError, match="no data"):
        download_prices()


@patch("src.data.yahoo_finance.yf.download")
def test_download_failure(mock_download):
    mock_download.side_effect = ConnectionError("Network unavailable")

    with pytest.raises(RuntimeError, match="Unable to download"):
        download_prices()
