"""Dash and Plotly checks using only synthetic inputs."""

import unittest
from unittest.mock import Mock

from src.app.dashboard import create_app, evaluate_view, format_metric, make_figure
from src.app.preview import demo_report, load_demo
from src.app.viewmodel import to_store


class TestDashboard(unittest.TestCase):
    def test_figures_and_period(self):
        payload = to_store(load_demo("demo"))
        _, selected, report = evaluate_view(payload, "1m", demo_report)
        figure = make_figure(report, "base100")
        self.assertEqual(len(figure.data), 3)
        for trace in figure.data:
            self.assertEqual(len(trace.y), len(selected))
            self.assertEqual(trace.y[0], 100)

    def test_cumulative_figure_has_percent_units(self):
        _, _, report = evaluate_view(to_store(load_demo("demo")), "3m", demo_report)
        figure = make_figure(report, "cumulative")
        self.assertEqual(figure.layout.yaxis.ticksuffix, " %")
        self.assertEqual(figure.layout.shapes[0].y0, 0)
        self.assertEqual(figure.data[0].y[0], 0)
        self.assertIn("%", figure.data[0].hovertemplate)

    def test_metric_formatting(self):
        self.assertEqual(format_metric(0.1, signed=False), "10.00 %")
        self.assertEqual(format_metric(0.1, "pp"), "+10.00 pp")
        self.assertEqual(format_metric(None), "N/D")

    def test_app_starts_without_external_provider(self):
        app = create_app(load_demo, demo_report, preview=True)
        client = app.server.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/_dash-layout").status_code, 200)
        self.assertGreaterEqual(len(app.callback_map), 3)
        css = client.get("/assets/marketpulse.css")
        self.assertEqual(css.status_code, 200)
        self.assertIn(b".mp-chart-panel", css.data)
        self.assertIn(b".mp-kpi-grid", css.data)
        layout = client.get("/_dash-layout").get_data(as_text=True)
        self.assertIn("mp-chart-panel", layout)
        self.assertIn("mp-footer", layout)

    def test_callback_roundtrip_and_error(self):
        loader = Mock(side_effect=load_demo)
        app = create_app(loader, demo_report, preview=True)
        client = app.server.test_client()
        render_key = next(
            key for key in app.callback_map if "performance-chart.figure" in key
        )

        def invoke(key, outputs, inputs, state=None):
            response = client.post(
                "/_dash-update-component",
                json={
                    "output": key,
                    "outputs": outputs,
                    "inputs": inputs,
                    "state": state or [],
                    "changedPropIds": [f"{inputs[0]['id']}.{inputs[0]['property']}"],
                },
            )
            self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
            return response.get_json()["response"]

        def acquire(mode):
            return invoke(
                "market-data.data",
                {"id": "market-data", "property": "data"},
                [
                    {"id": "mode", "property": "value", "value": mode},
                    {"id": "refresh", "property": "n_clicks", "value": 0},
                ],
            )["market-data"]["data"]

        def render(payload, period, metric):
            return invoke(
                render_key,
                [
                    {"id": "performance-chart", "property": "figure"},
                    {"id": "kpis", "property": "children"},
                    {"id": "data-status", "property": "children"},
                    {"id": "export", "property": "disabled"},
                ],
                [
                    {"id": "market-data", "property": "data", "value": payload},
                    {"id": "period", "property": "value", "value": period},
                    {"id": "metric", "property": "value", "value": metric},
                ],
            )

        payload = acquire("demo")
        view = render(payload, "1m", "cumulative")
        self.assertIn("DONNÉES SYNTHÉTIQUES", view["data-status"]["children"])
        self.assertEqual(len(view["performance-chart"]["figure"]["data"]), 3)
        self.assertFalse(view["export"]["disabled"])
        self.assertFalse(render(payload, "6m", "base100")["export"]["disabled"])
        loader.assert_called_once_with("demo")

        exported = invoke(
            "download-csv.data",
            {"id": "download-csv", "property": "data"},
            [{"id": "export", "property": "n_clicks", "value": 1}],
            [
                {"id": "market-data", "property": "data", "value": payload},
                {"id": "period", "property": "value", "value": "1m"},
            ],
        )["download-csv"]["data"]
        self.assertEqual(exported["filename"], "marketpulse_demo_1m.csv")
        self.assertIn("TSLA_cumulative_pct", exported["content"])
        self.assertIn("^GSPC_price_points", exported["content"])
        self.assertNotIn("^GSPC_price_usd", exported["content"])
        loader.assert_called_once_with("demo")

        error = render(acquire("live"), "1m", "base100")
        self.assertTrue(error["export"]["disabled"])
        self.assertEqual(error["kpis"]["children"], [])
        self.assertEqual(error["performance-chart"]["figure"]["data"], [])


if __name__ == "__main__":
    unittest.main()
