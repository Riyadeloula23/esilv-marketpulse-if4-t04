"""Dash presentation and interactions; finance and acquisition are injected."""

from collections.abc import Callable
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, dcc, html
from dash.exceptions import PreventUpdate

from .viewmodel import (
    SYMBOLS,
    Dataset,
    Report,
    export_frame,
    from_store,
    select_period,
    to_store,
    validate_report,
)

NAMES = {"TSLA": "Tesla", "BRK-B": "Berkshire Hathaway", "^GSPC": "S&P 500"}
COLORS = {"TSLA": "#fb7185", "BRK-B": "#60a5fa", "^GSPC": "#34d399"}
Loader = Callable[[str], Dataset]
Analyzer = Callable[[pd.DataFrame], Report]


def make_figure(report: Report | None, metric: str = "base100") -> go.Figure:
    """Create the three-series Plotly chart without calculating finance."""
    figure = go.Figure()
    if report is not None:
        frame = report.base100 if metric == "base100" else report.cumulative * 100
        for symbol in SYMBOLS:
            figure.add_trace(
                go.Scatter(
                    x=frame.index,
                    y=frame[symbol],
                    name=f"{NAMES[symbol]} ({symbol})",
                    mode="lines",
                    line={"width": 2.4, "color": COLORS[symbol]},
                    hovertemplate="%{y:.2f}" + (" %" if metric == "cumulative" else ""),
                )
            )
    else:
        figure.add_annotation(
            text="Aucune série à afficher",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor="#151f30",
        plot_bgcolor="#151f30",
        font={"color": "#e2e8f0", "family": "Arial"},
        margin={"l": 52, "r": 14, "t": 64, "b": 48},
        legend={"orientation": "h", "y": 1.03, "yanchor": "bottom", "x": 0},
        hovermode="x unified",
        yaxis_title="Base 100" if metric == "base100" else "Performance (%)",
        xaxis_title="Date de séance",
        autosize=True,
        hoverlabel={"bgcolor": "#223049", "font": {"color": "#f8fafc"}},
    )
    figure.update_yaxes(
        gridcolor="#29374d",
        ticksuffix=" %" if metric == "cumulative" else "",
        automargin=True,
    )
    if report is not None:
        figure.add_hline(
            y=100 if metric == "base100" else 0,
            line_dash="dot",
            line_color="#64748b",
            line_width=1,
        )
    figure.update_xaxes(gridcolor="#29374d")
    return figure


def format_metric(value: float | None, unit: str = "%", *, signed: bool = True) -> str:
    """Format decimal metrics without obscuring undefined values."""
    if value is None or pd.isna(value):
        return "N/D"
    spec = "+.2f" if signed else ".2f"
    return f"{value * 100:{spec}} {unit}"


def metric_row(label: str, value: str):
    return html.Div([html.Dt(label), html.Dd(value)], className="mp-metric-row")


def make_cards(report: Report) -> list:
    """Render the indicators supplied by the financial team."""
    cards = []
    for symbol in SYMBOLS:
        item = report.metrics[symbol]
        details = [
            metric_row(
                "Volatilité annualisée", format_metric(item.volatility, signed=False)
            ),
            metric_row("Drawdown maximal", format_metric(item.drawdown, signed=False)),
            metric_row(
                "Écart au S&P 500",
                "Référence" if symbol == "^GSPC" else format_metric(item.excess, "pp"),
            ),
        ]
        cards.append(
            html.Article(
                [
                    html.Div(
                        [
                            html.Span(
                                symbol,
                                className="mp-ticker",
                                style={"color": COLORS[symbol]},
                            ),
                            html.Span(
                                "Indice" if symbol == "^GSPC" else "Action US",
                                className="mp-instrument-type",
                            ),
                        ],
                        className="mp-card-top",
                    ),
                    html.H3(NAMES[symbol], className="mp-instrument"),
                    html.P("Performance sur la période", className="mp-muted"),
                    html.P(
                        format_metric(item.performance),
                        className="mp-performance",
                        style={"color": COLORS[symbol]},
                    ),
                    html.Dl(details, className="mp-metrics"),
                ],
                className="mp-panel mp-kpi",
                style={"borderTopColor": COLORS[symbol]},
            )
        )
    return cards


def evaluate_view(payload: dict, period: str, analyze: Analyzer) -> tuple:
    """Use one selection for the chart, KPIs and export."""
    data = from_store(payload)
    prices = select_period(data.prices, period)
    report = validate_report(analyze(prices), prices)
    return data, prices, report


def create_app(load: Loader, analyze: Analyzer, *, preview: bool = False) -> Dash:
    """Build the interface with explicit injected providers and analytics."""
    app = Dash(
        __name__,
        title="MarketPulse",
        assets_folder=str(Path(__file__).with_name("assets")),
    )
    options = [
        {"label": "Démonstration synthétique", "value": "demo"},
        {"label": "Yahoo Finance — réel", "value": "live", "disabled": preview},
    ]
    app.layout = html.Main(
        [
            dcc.Store(id="market-data", storage_type="memory"),
            dcc.Download(id="download-csv"),
            html.Header(
                [
                    html.Div(
                        [
                            html.P("MARKETPULSE", className="mp-brand"),
                            html.H1("Growth vs Value"),
                            html.P(
                                "Tesla · Berkshire Hathaway · S&P 500",
                                className="mp-subtitle",
                            ),
                        ]
                    ),
                    html.Span(
                        "Mode démo" if preview else "Analyse comparative",
                        className="mp-mode-chip",
                    ),
                ],
                className="mp-header",
            ),
            html.Div(
                [
                    html.Div(
                        [
                            html.Label("Source", htmlFor="mode"),
                            dcc.Dropdown(options, "demo", id="mode", clearable=False),
                        ],
                        className="mp-field",
                    ),
                    html.Div(
                        [
                            html.Label("Période", htmlFor="period"),
                            dcc.Dropdown(
                                [
                                    {"label": "1 an", "value": "1y"},
                                    {"label": "6 mois", "value": "6m"},
                                    {"label": "3 mois", "value": "3m"},
                                    {"label": "1 mois", "value": "1m"},
                                ],
                                "1y",
                                id="period",
                                clearable=False,
                            ),
                        ],
                        className="mp-field",
                    ),
                    html.Div(
                        [
                            html.Label("Métrique", htmlFor="metric"),
                            dcc.Dropdown(
                                [
                                    {"label": "Base 100", "value": "base100"},
                                    {
                                        "label": "Performance cumulée",
                                        "value": "cumulative",
                                    },
                                ],
                                "base100",
                                id="metric",
                                clearable=False,
                            ),
                        ],
                        className="mp-field",
                    ),
                    html.Button(
                        "Actualiser",
                        id="refresh",
                        n_clicks=0,
                        className="mp-button mp-primary",
                    ),
                ],
                className="mp-panel mp-controls",
            ),
            html.Div(
                "Données synthétiques uniquement : aucune cotation réelle."
                if preview
                else "",
                className="mp-demo-notice" if preview else "mp-hidden",
            ),
            dcc.Loading(
                html.Div(id="data-status", role="status", className="mp-data-status"),
                type="circle",
            ),
            html.Section(
                [
                    html.H2(
                        "Indicateurs de performance et de risque",
                        className="mp-section-title",
                    ),
                    html.Div(id="kpis", className="mp-kpi-grid"),
                ],
                className="mp-kpi-section",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            html.Div(
                                [
                                    html.H2(
                                        "Comparaison des performances",
                                        className="mp-section-title",
                                    ),
                                    html.P(
                                        "Trois séries · dates communes",
                                        className="mp-muted",
                                    ),
                                ]
                            ),
                            html.Button(
                                "Exporter CSV",
                                id="export",
                                n_clicks=0,
                                disabled=True,
                                className="mp-button mp-secondary",
                            ),
                        ],
                        className="mp-chart-head",
                    ),
                    dcc.Graph(
                        id="performance-chart",
                        responsive=True,
                        className="mp-chart",
                        style={"height": "clamp(340px, 42vh, 500px)", "width": "100%"},
                        config={"displaylogo": False, "responsive": True},
                    ),
                    html.P(
                        "Base 100 : premier prix de la fenêtre = 100. "
                        "Les écarts au benchmark sont exprimés en points de pourcentage (pp).",
                        className="mp-chart-note",
                    ),
                ],
                className="mp-panel mp-chart-panel",
            ),
            html.Footer(
                "MarketPulse · ESILV · IF4–T04 | Analyse historique, fréquence journalière",
                className="mp-footer",
            ),
        ],
        className="mp-shell",
    )

    @app.callback(
        Output("market-data", "data"),
        Input("mode", "value"),
        Input("refresh", "n_clicks"),
    )
    def acquire(mode: str, _clicks: int) -> dict:
        try:
            if preview and mode != "demo":
                raise ValueError("Le mode réel n'est pas encore intégré.")
            dataset = load(mode)
            if dataset.mode != mode:
                raise ValueError("La provenance ne correspond pas au mode demandé.")
            return to_store(dataset)
        except Exception as error:
            return {"error": f"Acquisition indisponible : {error}", "mode": mode}

    @app.callback(
        Output("performance-chart", "figure"),
        Output("kpis", "children"),
        Output("data-status", "children"),
        Output("export", "disabled"),
        Input("market-data", "data"),
        Input("period", "value"),
        Input("metric", "value"),
    )
    def render(payload: dict | None, period: str, metric: str) -> tuple:
        try:
            data, prices, report = evaluate_view(payload or {}, period, analyze)
            mode = "DONNÉES SYNTHÉTIQUES" if data.mode == "demo" else "DONNÉES RÉELLES"
            date_range = f"{prices.index[0].date()} — {prices.index[-1].date()}"
            status = f"{mode} · {data.source} · {date_range} · {len(prices)} observations journalières · acquisition : {data.acquired_at}"
            if data.diagnostic:
                status += f" · {data.diagnostic}"
            return make_figure(report, metric), make_cards(report), status, False
        except Exception as error:
            return (
                make_figure(None, metric),
                [],
                f"Données indisponibles — {error}",
                True,
            )

    @app.callback(
        Output("download-csv", "data"),
        Input("export", "n_clicks"),
        State("market-data", "data"),
        State("period", "value"),
        prevent_initial_call=True,
    )
    def download(clicks: int, payload: dict | None, period: str) -> dict:
        if not clicks:
            raise PreventUpdate
        try:
            data, prices, report = evaluate_view(payload or {}, period, analyze)
        except Exception as error:
            raise PreventUpdate from error
        frame = export_frame(data, prices, report)
        return dcc.send_data_frame(
            frame.to_csv, f"marketpulse_{data.mode}_{period}.csv"
        )

    return app
