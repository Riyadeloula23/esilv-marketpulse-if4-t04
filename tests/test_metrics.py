"""Unit tests for financial performance calculations."""

import numpy as np
import pandas as pd
import pytest

from src.analytics.metrics import (
    base_100,
    cumulative_returns,
    daily_returns,
    relative_performance,
    total_performance,
)


@pytest.fixture
def prices():
    """Create synthetic prices with hand-calculated expected results."""

    return pd.DataFrame(
        {
            "TSLA": [100.0, 110.0, 99.0],
            "BRK-B": [200.0, 220.0, 242.0],
            "^GSPC": [1000.0, 1000.0, 1050.0],
        },
        index=pd.bdate_range("2025-01-06", periods=3),
    )


def test_first_return_undefined(prices):
    result = daily_returns(prices)

    assert result.iloc[0].isna().all()


def test_daily_returns(prices):
    result = daily_returns(prices)

    np.testing.assert_allclose(
        result.iloc[1:].to_numpy(),
        [
            [0.10, 0.10, 0.00],
            [-0.10, 0.10, 0.05],
        ],
        atol=1e-12,
    )


def test_cumulative_returns(prices):
    result = cumulative_returns(prices)

    np.testing.assert_allclose(
        result.to_numpy(),
        [
            [0.00, 0.00, 0.00],
            [0.10, 0.10, 0.00],
            [-0.01, 0.21, 0.05],
        ],
        atol=1e-12,
    )


def test_base_100(prices):
    result = base_100(prices)

    np.testing.assert_allclose(
        result.to_numpy(),
        [
            [100, 100, 100],
            [110, 110, 100],
            [99, 121, 105],
        ],
        atol=1e-12,
    )


def test_total_performance(prices):
    result = total_performance(prices)

    assert result["TSLA"] == pytest.approx(-0.01)
    assert result["BRK-B"] == pytest.approx(0.21)
    assert result["^GSPC"] == pytest.approx(0.05)


def test_relative_performance(prices):
    result = relative_performance(prices)

    assert result["TSLA"] == pytest.approx(-0.06)
    assert result["BRK-B"] == pytest.approx(0.16)
    assert "^GSPC" not in result.index


def test_percentage_point_conversion(prices):
    result = relative_performance(prices) * 100

    assert result["TSLA"] == pytest.approx(-6.0)
    assert result["BRK-B"] == pytest.approx(16.0)


def test_compounded_returns(prices):
    returns = daily_returns(prices)
    compounded = (1 + returns.iloc[1:]).prod() - 1

    np.testing.assert_allclose(
        compounded.to_numpy(),
        total_performance(prices).to_numpy(),
        atol=1e-12,
    )


def test_selected_window_rebasing(prices):
    window = prices.iloc[1:]

    normalized = base_100(window)
    performance = total_performance(window)

    np.testing.assert_allclose(normalized.iloc[0], 100)

    assert performance["TSLA"] == pytest.approx(-0.10)
    assert performance["BRK-B"] == pytest.approx(0.10)
    assert performance["^GSPC"] == pytest.approx(0.05)


def test_constant_prices(prices):
    prices.loc[:, :] = 100.0

    np.testing.assert_allclose(total_performance(prices), 0)
    np.testing.assert_allclose(base_100(prices), 100)
    np.testing.assert_allclose(relative_performance(prices), 0)


def test_date_alignment(prices):
    for function in (daily_returns, cumulative_returns, base_100):
        result = function(prices)

        assert result.index.equals(prices.index)
        assert result.columns.equals(prices.columns)


def test_insufficient_observations(prices):
    with pytest.raises(ValueError):
        total_performance(prices.iloc[:1])


def test_empty_dataset():
    with pytest.raises(ValueError):
        daily_returns(pd.DataFrame())


def test_missing_benchmark(prices):
    incomplete = prices.drop(columns=["^GSPC"])

    with pytest.raises(ValueError):
        relative_performance(incomplete)


@pytest.mark.parametrize("invalid", [0, -10, np.nan, np.inf, -np.inf])
def test_invalid_prices(prices, invalid):
    prices.iloc[1, 0] = invalid

    with pytest.raises(ValueError):
        cumulative_returns(prices)


def test_duplicate_dates(prices):
    duplicated = pd.concat([prices, prices.iloc[[0]]])

    with pytest.raises(ValueError):
        daily_returns(duplicated)


def test_unsorted_dates(prices):
    with pytest.raises(ValueError):
        daily_returns(prices.iloc[::-1])


def test_invalid_date_index(prices):
    invalid = prices.reset_index(drop=True)

    with pytest.raises(TypeError):
        daily_returns(invalid)


def test_original_prices_preserved(prices):
    original = prices.copy(deep=True)

    daily_returns(prices)
    cumulative_returns(prices)
    base_100(prices)
    total_performance(prices)
    relative_performance(prices)

    pd.testing.assert_frame_equal(prices, original)
