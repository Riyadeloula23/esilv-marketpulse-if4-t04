"""Temporary, synthetic-only preview for checking the interface.

Not a market data provider or the production financial analytics implementation.
Remove this adapter when the team's approved data and analytics modules arrive.
"""

import numpy as np
import pandas as pd

from .viewmodel import SYMBOLS, Dataset, Metrics, Report, validate_prices


def load_demo(mode: str) -> Dataset:
    """Build a reproducible artificial input for interface checks only."""
    if mode != "demo":
        raise ValueError("Le prototype ne contient aucune acquisition réelle.")
    dates = pd.bdate_range("2025-01-02", periods=260)
    steps = np.arange(len(dates))
    frame = pd.DataFrame(
        {
            "TSLA": 100 * np.exp(0.001 * steps + 0.045 * np.sin(steps / 10)),
            "BRK-B": 200 * np.exp(0.0007 * steps + 0.014 * np.sin(steps / 18)),
            "^GSPC": 5000 * np.exp(0.0005 * steps + 0.01 * np.sin(steps / 13)),
        },
        index=dates,
    )
    return Dataset(
        frame, "Séries artificielles de prévisualisation", "N/A — fixture", mode
    )


def demo_report(prices: pd.DataFrame) -> Report:
    """Temporary calculation oracle for synthetic UI tests, not production."""
    frame = validate_prices(prices)
    base100 = frame.div(frame.iloc[0]) * 100
    cumulative = base100 / 100 - 1
    returns = frame.pct_change(fill_method=None)
    performance = cumulative.iloc[-1]
    volatility = returns.std(ddof=1) * np.sqrt(252)
    drawdown = (frame.div(frame.cummax()) - 1).min()
    metrics = {
        ticker: Metrics(
            performance=float(performance[ticker]),
            volatility=None if len(frame) < 3 else float(volatility[ticker]),
            drawdown=float(drawdown[ticker]),
            excess=None
            if ticker == "^GSPC"
            else float(performance[ticker] - performance["^GSPC"]),
        )
        for ticker in SYMBOLS
    }
    return Report(base100, cumulative, returns, metrics)


if __name__ == "__main__":
    from .dashboard import create_app

    create_app(load_demo, demo_report, preview=True).run(
        host="127.0.0.1", port=8050, debug=False
    )
