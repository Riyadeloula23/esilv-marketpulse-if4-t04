"""Historical risk indicators for aligned daily market prices."""

import numpy as np
import pandas as pd

from .metrics import daily_returns, validate_prices

TRADING_DAYS = 252


def annualized_volatility(prices: pd.DataFrame) -> pd.Series:
    """Calculate annualized historical volatility.

    Use the sample standard deviation of simple daily returns
    multiplied by the square root of 252 trading days.

    At least three price observations are required to obtain
    two valid returns. Otherwise, volatility is undefined.

    Results are expressed in decimal units.
    Historical volatility is not a forecast.
    """

    returns = daily_returns(prices)

    volatility = returns.std(ddof=1) * np.sqrt(TRADING_DAYS)

    return volatility.rename("volatility")


def drawdown(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate the decline from each instrument's running peak.

    Drawdown is expressed in decimal units and is always
    negative or zero for valid positive prices.
    """

    frame = validate_prices(prices)

    running_peak = frame.cummax()

    return frame.div(running_peak) - 1


def maximum_drawdown(prices: pd.DataFrame) -> pd.Series:
    """Return the largest historical peak-to-trough decline.

    The result is the minimum drawdown observed within
    the selected analysis window.
    """

    drawdowns = drawdown(prices)

    return drawdowns.min().rename("maximum_drawdown")


def risk_summary(prices: pd.DataFrame) -> pd.DataFrame:
    """Build a historical risk summary for all instruments.

    Undefined volatility is represented by NaN and should
    be displayed as unavailable by the presentation layer.
    """

    volatility = annualized_volatility(prices)
    max_drawdown = maximum_drawdown(prices)

    return pd.concat([volatility, max_drawdown], axis=1)
