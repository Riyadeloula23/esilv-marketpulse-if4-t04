"""Offline checks for the dashboard presentation contract."""

import unittest
from dataclasses import replace

import numpy as np
import pandas as pd

from src.app.preview import demo_report, load_demo
from src.app.viewmodel import (
    export_frame,
    from_store,
    select_period,
    to_store,
    validate_report,
)


class TestDashboardViewModel(unittest.TestCase):
    def setUp(self):
        self.data = load_demo("demo")

    def test_roundtrip(self):
        restored = from_store(to_store(self.data))
        pd.testing.assert_frame_equal(
            restored.prices, self.data.prices.rename_axis("Date"), check_freq=False
        )
        self.assertEqual(restored.mode, "demo")

    def test_period_changes_rebase(self):
        year = select_period(self.data.prices, "1y")
        month = select_period(self.data.prices, "1m")
        self.assertLess(len(month), len(year))
        self.assertEqual(year.index[-1], month.index[-1])
        self.assertTrue((demo_report(month).base100.iloc[0] == 100).all())

    def test_missing_data_error(self):
        with self.assertRaisesRegex(ValueError, "indisponible"):
            from_store({"error": "Source indisponible"})

    def test_two_prices_volatility_unavailable(self):
        frame = self.data.prices.iloc[:2]
        self.assertIsNone(demo_report(frame).metrics["TSLA"].volatility)

    def test_reject_incomplete_analytics(self):
        frame = self.data.prices
        report = demo_report(frame)
        corrupted = report.base100.copy()
        corrupted.iloc[-1, 0] = np.inf
        with self.assertRaisesRegex(ValueError, "Base 100"):
            validate_report(replace(report, base100=corrupted), frame)

    def test_reject_defined_first_return(self):
        frame = self.data.prices
        report = demo_report(frame)
        returns = report.returns.copy()
        returns.iloc[0] = 0.0
        with self.assertRaisesRegex(ValueError, "premier rendement"):
            validate_report(replace(report, returns=returns), frame)

    def test_reject_invalid_risk(self):
        frame = self.data.prices
        report = demo_report(frame)
        metrics = dict(report.metrics)
        metrics["TSLA"] = replace(metrics["TSLA"], volatility=-0.2)
        with self.assertRaisesRegex(ValueError, "Volatilité"):
            validate_report(replace(report, metrics=metrics), frame)

    def test_all_periods_share_end_date(self):
        windows = [select_period(self.data.prices, p) for p in ("1y", "6m", "3m", "1m")]
        self.assertEqual(len({w.index[-1] for w in windows}), 1)
        self.assertEqual(
            [len(w) for w in windows], sorted((len(w) for w in windows), reverse=True)
        )

    def test_export_matches_view(self):
        frame = select_period(self.data.prices, "3m")
        report = demo_report(frame)
        csv = export_frame(self.data, frame, report)
        self.assertEqual(len(csv), len(frame))
        self.assertTrue((csv["mode"] == "demo").all())
        self.assertAlmostEqual(
            csv["TSLA_cumulative_pct"].iloc[-1],
            report.metrics["TSLA"].performance * 100,
        )
        self.assertTrue(pd.isna(csv["TSLA_return_pct"].iloc[0]))


if __name__ == "__main__":
    unittest.main()
