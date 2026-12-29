"""Presentation contracts and filtering shared by the dashboard callbacks."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

SYMBOLS = ("TSLA", "BRK-B", "^GSPC")
PERIODS = {"1y": 12, "6m": 6, "3m": 3, "1m": 1}


@dataclass(frozen=True)
class Dataset:
    """Three aligned price series and their acquisition metadata."""

    prices: pd.DataFrame
    source: str
    acquired_at: str
    mode: str
    diagnostic: str = ""


@dataclass(frozen=True)
class Metrics:
    """Financial metrics delivered by the analytics layer, in decimal units."""

    performance: float
    volatility: float | None
    drawdown: float
    excess: float | None = None


@dataclass(frozen=True)
class Report:
    """Presentation-ready analytics; no acquisition is performed here."""

    base100: pd.DataFrame
    cumulative: pd.DataFrame
    returns: pd.DataFrame
    metrics: dict[str, Metrics]


def validate_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Reject malformed data rather than silently inventing or aligning prices."""
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Dates de cotation invalides.")
    if not prices.columns.is_unique or not set(SYMBOLS).issubset(prices.columns):
        raise ValueError("Les trois séries doivent être disponibles.")
    if prices.index.hasnans or not prices.index.is_unique:
        raise ValueError("Dates absentes ou dupliquées.")
    if not prices.index.is_monotonic_increasing:
        raise ValueError("Les dates doivent être triées.")
    frame = prices.loc[:, list(SYMBOLS)].apply(pd.to_numeric, errors="coerce")
    if len(frame) < 2:
        raise ValueError("Au moins deux observations communes sont nécessaires.")
    if not np.isfinite(frame.to_numpy()).all() or (frame <= 0).any().any():
        raise ValueError("Prix absents, invalides ou non positifs.")
    return frame


def select_period(prices: pd.DataFrame, period: str) -> pd.DataFrame:
    """Select a calendar window ending on the last common observed date."""
    if period not in PERIODS:
        raise ValueError("Période inconnue.")
    frame = validate_prices(prices)
    earliest = frame.index[-1] - pd.DateOffset(months=PERIODS[period])
    return validate_prices(frame.loc[frame.index >= earliest])


def to_store(dataset: Dataset) -> dict:
    """Serialize a dataset into a per-page Dash memory store."""
    prices = validate_prices(dataset.prices)
    return {
        "dates": [date.isoformat() for date in prices.index],
        "prices": prices.to_dict(orient="list"),
        "source": dataset.source,
        "acquired_at": dataset.acquired_at,
        "mode": dataset.mode,
        "diagnostic": dataset.diagnostic,
    }


def from_store(payload: dict | None) -> Dataset:
    """Recover the previously acquired data; never make a network request."""
    if not payload:
        raise ValueError("Aucune donnée disponible.")
    if payload.get("error"):
        raise ValueError(str(payload["error"]))
    frame = pd.DataFrame(payload["prices"], index=pd.to_datetime(payload["dates"]))
    frame.index.name = "Date"
    return Dataset(
        validate_prices(frame),
        payload["source"],
        payload["acquired_at"],
        payload["mode"],
        payload.get("diagnostic", ""),
    )


def validate_report(report: Report, prices: pd.DataFrame) -> Report:
    """Check that the injected financial report matches the selected window."""
    for frame in (report.base100, report.cumulative, report.returns):
        if not frame.index.equals(prices.index) or tuple(frame.columns) != SYMBOLS:
            raise ValueError("Les résultats ne correspondent pas aux dates affichées.")
    if set(report.metrics) != set(SYMBOLS):
        raise ValueError("Indicateurs financiers incomplets.")
    if not np.isfinite(report.base100.to_numpy(dtype=float)).all():
        raise ValueError("Base 100 incomplète ou non finie.")
    if not np.isfinite(report.cumulative.to_numpy(dtype=float)).all():
        raise ValueError("Performance cumulée incomplète ou non finie.")
    if not report.returns.iloc[0].isna().all():
        raise ValueError("Le premier rendement doit rester indéfini.")
    if not np.isfinite(report.returns.iloc[1:].to_numpy(dtype=float)).all():
        raise ValueError("Rendements incomplets ou non finis.")
    if not np.allclose(report.base100.iloc[0], 100.0):
        raise ValueError("La base 100 doit commencer à 100.")
    if not np.allclose(report.cumulative.iloc[0], 0.0):
        raise ValueError("La performance cumulée doit commencer à zéro.")
    for symbol, metric in report.metrics.items():
        required = (metric.performance, metric.drawdown)
        if not all(np.isfinite(value) for value in required):
            raise ValueError(f"Indicateurs non finis : {symbol}.")
        if metric.volatility is not None and (
            not np.isfinite(metric.volatility) or metric.volatility < 0
        ):
            raise ValueError(f"Volatilité invalide : {symbol}.")
        if len(prices) < 3 and metric.volatility is not None:
            raise ValueError("Volatilité non définie avec moins de trois prix.")
        if metric.drawdown > 0 or metric.drawdown < -1:
            raise ValueError(f"Drawdown invalide : {symbol}.")
        if symbol != "^GSPC" and (
            metric.excess is None or not np.isfinite(metric.excess)
        ):
            raise ValueError(f"Écart à l'indice indisponible : {symbol}.")
    return report


def export_frame(
    dataset: Dataset, prices: pd.DataFrame, report: Report
) -> pd.DataFrame:
    """Build the CSV of the exact selected window with provenance and units."""
    validate_report(report, prices)
    output = pd.DataFrame(index=prices.index)
    output.index.name = "Date"
    for symbol in SYMBOLS:
        unit = "points" if symbol == "^GSPC" else "usd"
        output[f"{symbol}_price_{unit}"] = prices[symbol]
        output[f"{symbol}_base100"] = report.base100[symbol]
        output[f"{symbol}_cumulative_pct"] = report.cumulative[symbol] * 100
        output[f"{symbol}_return_pct"] = report.returns[symbol] * 100
    output["source"] = dataset.source
    output["mode"] = dataset.mode
    output["acquired_at"] = dataset.acquired_at
    output["window_start"] = prices.index[0].date().isoformat()
    output["window_end"] = prices.index[-1].date().isoformat()
    return output
