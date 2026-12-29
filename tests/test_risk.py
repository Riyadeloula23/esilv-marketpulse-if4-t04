"""Unit tests for historical volatility and drawdown calculations."""

import numpy as np
import pandas as pd
import pytest

from src.analytics.risk import (
    annualized_volatility,
    drawdown,
    maximum_drawdown,
    risk_summary,
)


@pytest.fixture
def prices():
    """Create deterministic prices with known drawdowns."""

    return pd.DataFrame(
        {
            "TSLA": [100.0, 120.0, 90.0, 110.0],
            "BRK-B": [100.0, 110.0, 115.0, 120.0],
            "^GSPC": [100.0, 100.0, 100.0, 100.0],
        },
        index=pd.bdate_range("2025-01-06", periods=4),
    )


def test_known_annualized_volatility():
    """Verify sample volatility against a hand-calculated result."""

    frame = pd.DataFrame(
        {
            "TSLA": [100.0, 110.0, 99.0],
            "BRK-B": [100.0, 100.0, 100.0],
            "^GSPC": [100.0, 100.0, 100.0],
        },
        index=pd.bdate_range("2025-01-06", periods=3),
    )

    result = annualized_volatility(frame)

    # Daily returns are +10% and -10%.
    # Their mean is zero and sample variance is 0.02.
    expected = np.sqrt(0.02) * np.sqrt(252)

    assert result["TSLA"] == pytest.approx(expected)


def test_non_negative_volatility(prices):
    result = annualized_volatility(prices)

    assert (result >= 0).all()
    assert np.isfinite(result).all()


def test_constant_prices(prices):
    prices.loc[:, :] = 100.0

    np.testing.assert_allclose(annualized_volatility(prices), 0)
    np.testing.assert_allclose(maximum_drawdown(prices), 0)
    np.testing.assert_allclose(drawdown(prices), 0)


def test_two_prices_volatility_unavailable(prices):
    result = annualized_volatility(prices.iloc[:2])

    assert result.isna().all()


def test_three_prices_volatility_available(prices):
    result = annualized_volatility(prices.iloc[:3])

    assert result.notna().all()


def test_known_maximum_drawdown(prices):
    result = maximum_drawdown(prices)

    assert result["TSLA"] == pytest.approx(-0.25)
    assert result["BRK-B"] == pytest.approx(0.0)
    assert result["^GSPC"] == pytest.approx(0.0)


def test_drawdown_trajectory(prices):
    result = drawdown(prices)

    expected = [0.0, 0.0, -0.25, -1 / 12]

    np.testing.assert_allclose(
        result["TSLA"].to_numpy(),
        expected,
        atol=1e-12,
    )


def test_decreasing_prices(prices):
    prices["TSLA"] = [100.0, 90.0, 80.0, 70.0]

    result = maximum_drawdown(prices)

    assert result["TSLA"] == pytest.approx(-0.30)


def test_increasing_prices(prices):
    result = maximum_drawdown(prices)

    assert result["BRK-B"] == pytest.approx(0.0)


def test_drawdown_recovery(prices):
    prices["TSLA"] = [100.0, 80.0, 90.0, 110.0]

    result = drawdown(prices)

    np.testing.assert_allclose(
        result["TSLA"].to_numpy(),
        [0.0, -0.20, -0.10, 0.0],
        atol=1e-12,
    )


def test_drawdown_sign(prices):
    result = drawdown(prices)

    assert (result <= 0).all().all()
    assert (result > -1).all().all()


def test_initial_drawdown(prices):
    result = drawdown(prices)

    np.testing.assert_allclose(result.iloc[0], 0)


def test_selected_window(prices):
    window = prices.iloc[2:]

    result = maximum_drawdown(window)

    assert result["TSLA"] == pytest.approx(0.0)
    assert annualized_volatility(window).isna().all()


def test_risk_summary_structure(prices):
    result = risk_summary(prices)

    assert result.shape == (3, 2)

    assert result.columns.tolist() == [
        "volatility",
        "maximum_drawdown",
    ]

    assert result.index.tolist() == ["TSLA", "BRK-B", "^GSPC"]


def test_insufficient_observations(prices):
    with pytest.raises(ValueError):
        risk_summary(prices.iloc[:1])


def test_original_prices_preserved(prices):
    original = prices.copy(deep=True)

    annualized_volatility(prices)
    drawdown(prices)
    maximum_drawdown(prices)
    risk_summary(prices)

    pd.testing.assert_frame_equal(prices, original)
