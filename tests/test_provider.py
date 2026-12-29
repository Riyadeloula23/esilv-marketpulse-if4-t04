"""Offline tests for the Yahoo Finance data provider."""

from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from src.data.provider import DataError, download_prices, extract_prices


@pytest.fixture
def market_data():
    """Create synthetic prices with distinct adjusted closing prices."""

    dates = pd.date_range("2025-01-06", periods=3)

    return pd.DataFrame(
        {
            ("Close", "TSLA"): [100, 110, 120],
            ("Close", "BRK-B"): [200, 210, 220],
            ("Close", "^GSPC"): [5000, 5100, 5200],
            ("Adj Close", "TSLA"): [95, 105, 120],
            ("Adj Close", "BRK-B"): [190, 205, 220],
            ("Adj Close", "^GSPC"): [4900, 5000, 5100],
        },
        index=dates,
    )


def test_pricing_conventions(market_data):
    result = extract_prices(market_data)

    assert result["TSLA"].tolist() == [95, 105, 120]
    assert result["BRK-B"].tolist() == [190, 205, 220]
    assert result["^GSPC"].tolist() == [5000, 5100, 5200]


def test_column_order(market_data):
    result = extract_prices(market_data)

    assert result.columns.tolist() == ["TSLA", "BRK-B", "^GSPC"]


def test_reversed_column_levels(market_data):
    reversed_data = market_data.swaplevel(axis=1)

    pd.testing.assert_frame_equal(
        extract_prices(reversed_data),
        extract_prices(market_data),
    )


@pytest.mark.parametrize(
    "field,ticker",
    [
        ("Adj Close", "TSLA"),
        ("Adj Close", "BRK-B"),
        ("Close", "^GSPC"),
    ],
)
def test_missing_required_column(market_data, field, ticker):
    incomplete = market_data.drop(columns=[(field, ticker)])

    with pytest.raises(DataError, match="Missing"):
        extract_prices(incomplete)


def test_empty_market_data():
    with pytest.raises(DataError):
        extract_prices(pd.DataFrame())


def test_unavailable_instrument(market_data):
    market_data[("Adj Close", "TSLA")] = float("nan")

    with pytest.raises(DataError, match="TSLA"):
        extract_prices(market_data)


def test_invalid_column_format():
    invalid = pd.DataFrame({"TSLA": [100, 110]})

    with pytest.raises(DataError):
        extract_prices(invalid)


def test_duplicate_columns(market_data):
    duplicated = pd.concat([market_data, market_data], axis=1)

    with pytest.raises(DataError, match="Duplicate"):
        extract_prices(duplicated)


def test_download_and_metadata(market_data):
    fixed_time = datetime(
        2025,
        1,
        10,
        18,
        0,
        tzinfo=ZoneInfo("America/New_York"),
    )

    with (
        patch("src.data.provider.datetime") as clock,
        patch("src.data.provider.yf.download") as mock_download,
    ):
        clock.now.return_value = fixed_time
        mock_download.return_value = market_data

        result = download_prices()

        mock_download.assert_called_once()

        options = mock_download.call_args.kwargs

        assert options["auto_adjust"] is False
        assert options["interval"] == "1d"
        assert options["start"] == "2024-01-10"
        assert options["end"] == "2025-01-11"

        assert result.attrs["source"] == "Yahoo Finance"
        assert result.attrs["frequency"] == "1d"
        assert result.attrs["observations"] == 3
        assert result.attrs["price_fields"] == {
            "TSLA": "Adj Close",
            "BRK-B": "Adj Close",
            "^GSPC": "Close",
        }


def test_download_failure():
    with (
        patch(
            "src.data.provider.yf.download",
            side_effect=ConnectionError("Network unavailable"),
        ),
        pytest.raises(DataError, match="download failed"),
    ):
        download_prices()


def test_empty_download():
    with (
        patch(
            "src.data.provider.yf.download",
            return_value=pd.DataFrame(),
        ),
        pytest.raises(DataError),
    ):
        download_prices()


@pytest.mark.parametrize(
    "hour,minute,expected_rows,expected_end,excluded",
    [
        (10, 0, 2, "2025-01-08", True),
        (15, 59, 2, "2025-01-08", True),
        (16, 0, 3, "2025-01-09", False),
        (18, 0, 3, "2025-01-09", False),
    ],
)
def test_market_session_cutoff(
    market_data,
    hour,
    minute,
    expected_rows,
    expected_end,
    excluded,
):
    """Exclude provisional daily prices before the regular market close."""

    fixed_time = datetime(
        2025,
        1,
        8,
        hour,
        minute,
        tzinfo=ZoneInfo("America/New_York"),
    )

    with (
        patch("src.data.provider.datetime") as clock,
        patch("src.data.provider.yf.download") as mock_download,
    ):
        clock.now.return_value = fixed_time

        # Simulate a provider returning today's observation
        # even when the requested end date excludes it.
        mock_download.return_value = market_data

        result = download_prices()

        options = mock_download.call_args.kwargs

        assert options["end"] == expected_end
        assert options["start"] == "2024-01-08"
        assert len(result) == expected_rows
        assert result.attrs["observations"] == expected_rows
        assert result.attrs["current_day_excluded"] is excluded
        assert result.attrs["market_timezone"] == "America/New_York"
        assert result.attrs["session_cutoff"] == "16:00"

        if excluded:
            assert pd.Timestamp("2025-01-08") not in result.index
            assert result.attrs["last_observation"] == "2025-01-07"
            assert result.attrs["requested_end"] == "2025-01-07"
        else:
            assert pd.Timestamp("2025-01-08") in result.index
            assert result.attrs["last_observation"] == "2025-01-08"
            assert result.attrs["requested_end"] == "2025-01-08"
