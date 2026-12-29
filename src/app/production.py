"""Production integration of MarketPulse data and analytics."""

import pandas as pd

from src.analytics.metrics import (
    base_100,
    cumulative_returns,
    daily_returns,
    relative_performance,
    total_performance,
)
from src.analytics.risk import annualized_volatility, maximum_drawdown
from src.data.cleaning import align, quality_note
from src.data.provider import download_prices

from .dashboard import create_app
from .preview import load_demo
from .viewmodel import SYMBOLS, Dataset, Metrics, Report


def load_dataset(mode: str) -> Dataset:
    """Load real prices or explicitly requested synthetic data."""
    if mode == "demo":
        return load_demo(mode)

    if mode != "live":
        raise ValueError("Mode de données inconnu.")

    prices = align(download_prices())

    return Dataset(
        prices=prices,
        source=prices.attrs["source"],
        acquired_at=prices.attrs["acquisition_date"],
        mode=mode,
        diagnostic=quality_note(prices),
    )


def build_report(prices: pd.DataFrame) -> Report:
    """Build the dashboard report using the team's financial modules."""
    performance = total_performance(prices)
    volatility = annualized_volatility(prices)
    drawdown = maximum_drawdown(prices)
    excess = relative_performance(prices)

    metrics = {
        symbol: Metrics(
            performance=float(performance[symbol]),
            volatility=None
            if pd.isna(volatility[symbol])
            else float(volatility[symbol]),
            drawdown=float(drawdown[symbol]),
            excess=None if symbol == "^GSPC" else float(excess[symbol]),
        )
        for symbol in SYMBOLS
    }

    return Report(
        base100=base_100(prices),
        cumulative=cumulative_returns(prices),
        returns=daily_returns(prices),
        metrics=metrics,
    )


if __name__ == "__main__":
    create_app(load_dataset, build_report, preview=False).run(
        host="127.0.0.1", port=8050, debug=False
    )
