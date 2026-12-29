"""Offline integration tests using synthetic CSV fixtures."""

from pathlib import Path

import pandas as pd
import pytest

from src.analytics.metrics import base_100
from src.analytics.risk import maximum_drawdown
from src.data.cleaning import align

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def missing_prices():
    return pd.read_csv(
        FIXTURES / "prices_missing.csv",
        parse_dates=["Date"],
        index_col="Date",
    )


@pytest.fixture
def invalid_prices():
    return pd.read_csv(
        FIXTURES / "prices_invalid.csv",
        parse_dates=["Date"],
        index_col="Date",
    )


def test_missing_prices_pipeline(missing_prices):
    clean = align(missing_prices)
    assert len(clean) == 3
    assert not clean.isna().any().any()
    assert clean.attrs["diagnostics"]["removed_dates"] == 2


def test_invalid_prices_pipeline(invalid_prices):
    clean = align(invalid_prices)
    assert len(clean) == 2
    assert clean.attrs["diagnostics"]["removed_dates"] == 3


def test_base100_after_cleaning(missing_prices):
    result = base_100(align(missing_prices))
    assert result.iloc[0].tolist() == [100, 100, 100]
    assert result.iloc[-1]["TSLA"] == pytest.approx(120)


def test_drawdown_after_cleaning(invalid_prices):
    result = maximum_drawdown(align(invalid_prices))
    assert (result == 0).all()
