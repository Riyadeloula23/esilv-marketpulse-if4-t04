"""Dash presentation and interactions; finance and acquisition are injected."""

from collections.abc import Callable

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
PANEL = {
    "background": "#151f30",
    "border": "1px solid #29374d",
    "borderRadius": "12px",
    "padding": "18px",
}
GRID = {
    "display": "grid",
    "gridTemplateColumns": "repeat(auto-fit, minmax(210px, 1fr))",
    "gap": "12px",
}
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
                    hovertemplate="%{x|%d/%m/%Y} : %{y:.2f}",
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
        margin={"l": 55, "r": 20, "t": 15, "b": 50},
        legend={"orientation": "h", "y": -0.22},
        hovermode="x unified",
        yaxis_title="Base 100" if metric == "base100" else "Performance (%)",
        xaxis_title="Date de séance",
        height=420,
    )
    figure.update_yaxes(gridcolor="#29374d")
    figure.update_xaxes(gridcolor="#29374d")
    return figure


def format_metric(value: float | None, unit: str = "%") -> str:
    """Format decimal metrics without obscuring undefined values."""
    if value is None or pd.isna(value):
        return "N/D"
    return f"{value * 100:+.2f} {unit}"


def make_cards(report: Report) -> list:
    """Render the indicators supplied by the financial team."""
    cards = []
    for symbol in SYMBOLS:
        item = report.metrics[symbol]
        details = [
            html.Div(f"Volatilité : {format_metric(item.volatility)}"),
            html.Div(f"Drawdown maximal : {format_metric(item.drawdown)}"),
        ]
        if symbol != "^GSPC":
            details.append(
                html.Div(f"Écart à l'indice : {format_metric(item.excess, 'pp')}")
            )
        cards.append(
            html.Div(
                [
                    html.Div(f"{NAMES[symbol]} · {symbol}", style={"color": "#a9b9cf"}),
                    html.H2(
                        format_metric(item.performance), style={"color": COLORS[symbol]}
                    ),
                    *details,
                ],
                style=PANEL,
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
    app = Dash(__name__, title="MarketPulse")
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
                    html.H1("MarketPulse", style={"marginBottom": "4px"}),
                    html.P("Growth vs Value · Tesla, Berkshire Hathaway et S&P 500"),
                ],
                style={"marginBottom": "24px"},
            ),
            html.Div(
                [
                    html.Label(
                        [
                            "Source",
                            dcc.Dropdown(options, "demo", id="mode", clearable=False),
                        ]
                    ),
                    html.Label(
                        [
                            "Période",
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
                        ]
                    ),
                    html.Label(
                        [
                            "Métrique",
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
                        ]
                    ),
                    html.Button("Actualiser", id="refresh", n_clicks=0),
                ],
                style=GRID
                | {
                    "color": "#25334b",
                    "background": "#e2e8f0",
                    "padding": "12px",
                    "borderRadius": "10px",
                },
            ),
            html.Div(
                "Données synthétiques uniquement — prototype technique."
                if preview
                else "",
                style={"color": "#fbbf24", "marginTop": "12px"},
            ),
            dcc.Loading(html.Div(id="data-status", role="status"), type="circle"),
            html.Div(id="kpis", style=GRID | {"marginTop": "12px"}),
            html.Section(
                [
                    html.H2("Comparaison des performances"),
                    dcc.Graph(
                        id="performance-chart",
                        config={"displaylogo": False, "responsive": True},
                    ),
                    html.Button(
                        "Exporter la sélection CSV",
                        id="export",
                        n_clicks=0,
                        disabled=True,
                    ),
                ],
                style=PANEL | {"marginTop": "18px"},
            ),
        ],
        style={
            "minHeight": "100vh",
            "background": "#0b1322",
            "color": "#e2e8f0",
            "fontFamily": "Arial, sans-serif",
            "padding": "clamp(16px, 3vw, 42px)",
            "boxSizing": "border-box",
        },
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
            status = f"{mode} · {data.source} · {date_range} · {len(prices)} séances · acquisition : {data.acquired_at}"
            if data.diagnostic:
                status += f" · {data.diagnostic}"
            return make_figure(report, metric), make_cards(report), status, False
        except Exception as error:
            return make_figure(None, metric), [], str(error), True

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
