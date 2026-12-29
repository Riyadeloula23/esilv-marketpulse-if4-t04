"""Dash and Plotly checks using only synthetic inputs."""

import unittest

from src.app.dashboard import create_app, evaluate_view, make_figure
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

    def test_app_starts_without_external_provider(self):
        app = create_app(load_demo, demo_report, preview=True)
        client = app.server.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/_dash-layout").status_code, 200)
        self.assertGreaterEqual(len(app.callback_map), 3)


if __name__ == "__main__":
    unittest.main()
