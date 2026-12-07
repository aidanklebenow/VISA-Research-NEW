import os
from math import exp, sqrt
from pathlib import Path
import unittest
from unittest.mock import patch

from decision import evaluate
from model import Settings, sensitivity_grid, stress_suite
from sleeve import aligned_estimates, allocation
from src.analysis import reverse_dcf
from src.visa_model import run, scenario_inputs
from studio_analysis import pro_forma, project_balance


class StudioFinanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = evaluate()
        cls.visa = cls.base["visa"]

    def test_reference_values_and_published_demo(self):
        base, visa = self.base, self.visa
        self.assertEqual(round(base["value"], 2), 267.46)
        self.assertEqual(round(base["low"], 2), 179.08)
        self.assertEqual(round(base["high"], 2), 374.73)
        self.assertEqual(round(base["wacc"] * 100, 2), 8.74)
        downside = run(scenario_inputs(visa["inputs"], "downside"), visa["history"])
        self.assertEqual(round(downside["valuation"]["per_share"], 2), 128.79)
        implied = reverse_dcf(visa["inputs"], visa["history"], price=base["price"])
        self.assertEqual(round(implied["implied_net_revenue_cagr"] * 100, 2), 19.50)
        self.assertAlmostEqual(base["candidate"]["expected_return"], .07501332981935982)
        self.assertAlmostEqual(base["candidate"]["volatility"], .06797580826175709)
        self.assertEqual(round(base["benchmark"]["expected_return"] * 100, 2), 7.17)
        self.assertEqual(round(base["benchmark"]["volatility"] * 100, 2), 11.51)
        demo = evaluate(price=165, max_weight=.05)
        trial = allocation(demo["candidate"]["weights"], demo["cap"], aligned_estimates())
        self.assertEqual(demo["cap"], .05)
        self.assertEqual(round(trial["expected_return"] * 100, 2), 7.74)
        self.assertEqual(round(trial["volatility"] * 100, 2), 7.10)

    def test_pro_forma_cash_flow_and_value_bridge(self):
        rows, value = pro_forma(self.visa), self.visa["valuation"]
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertAlmostEqual(row["FCFF"], row["NOPAT"] + row["D&A"] - row["Capex"] - row["Change in NWC"])
            self.assertAlmostEqual(row["PV"], row["FCFF"] * row["Discount factor"])
        self.assertEqual(sum(row["PV"] for row in rows), value["explicit_pv"])
        self.assertEqual(value["explicit_pv"] + value["terminal_pv"], value["enterprise_value"])
        self.assertEqual(value["enterprise_value"] + value["excess_cash"] + value["liquid_securities"]
                         - value["debt"] - value["other_claims"], value["equity_value"])
        self.assertEqual(round(value["equity_value"] / value["economic_shares"], 2), 267.46)

    def test_annual_scenarios_change_future_outputs_only(self):
        adjusted = evaluate(overrides={"annual_revenue_growth": {1: .05}, "annual_growth_anchor": 0.,
                                       "annual_operating_margin": {1: .60}, "annual_margin_anchor": 0.})
        adjusted_rows = pro_forma(adjusted["visa"])
        self.assertEqual(self.visa["opening"], adjusted["visa"]["opening"])
        self.assertEqual(pro_forma(self.visa)[0], adjusted_rows[0])
        self.assertAlmostEqual(adjusted_rows[1]["Growth"], .05)
        self.assertAlmostEqual(adjusted_rows[1]["Margin"], .60)
        self.assertNotEqual(adjusted["value"], self.base["value"])

    def test_portfolio_limits_and_aligned_window(self):
        limited = evaluate(history_months=36, fund_limits={"VTI": 0}, target=.01, reserve=.25)
        self.assertEqual(limited["estimates"]["months"], 36)
        self.assertEqual(aligned_estimates(history_months=36)["months"], 36)
        self.assertEqual(limited["candidate"]["weights"][3], 0)
        self.assertGreaterEqual(limited["candidate"]["reserve_weight"], .25)
        tightened = evaluate(volatility_limit=.05, price=165, max_weight=.05)
        self.assertFalse(tightened["portfolio_passes"])
        self.assertEqual(tightened["cap"], 0)
        self.assertIsNone(evaluate(fund_limits={ticker: 0 for ticker in limited["tickers"]})["candidate"])
        options = {"history_months": 36, "fund_limits": {"VTI": 0}}
        active = Settings(target=.01, reserve=.25)
        self.assertEqual(stress_suite(active, **options)[0]["result"]["weights"], limited["candidate"]["weights"])
        self.assertIn(.01, [row["target"] for row in sensitivity_grid(active, **options)])

    def test_five_year_illustration_and_exhaustion(self):
        rows = project_balance(100000, .075, .068, 4000)
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["Ending balance"], 103500)
        self.assertEqual(rows[1]["Starting balance"], 103500)
        self.assertAlmostEqual(rows[1]["Ending balance"], 107262.5)
        for row in rows:
            spread = .068 * sqrt(row["Year"])
            self.assertAlmostEqual(row["Low"], row["Ending balance"] * exp(-spread))
            self.assertAlmostEqual(row["High"], row["Ending balance"] * exp(spread))
            self.assertGreaterEqual(row["Low"], 0)
            self.assertLessEqual(row["Low"], row["Ending balance"])
            self.assertGreaterEqual(row["High"], row["Ending balance"])
        for row in project_balance(100, .075, .7, 1000):
            self.assertEqual(row["Low"], 0.)
            self.assertEqual(row["High"], 0.)
        self.assertEqual(project_balance(100, 0., 0., 1000)[0]["Withdrawals"], 100)
        self.assertEqual(project_balance(100, 0., 0., 1000)[4]["Ending balance"], 0)

    def test_key_free_pages_and_reset_all_widgets(self):
        from streamlit.testing.v1 import AppTest
        from studio_ui import PAGES

        with patch.dict(os.environ, {"GENAI_API_KEY": "", "OPENAI_API_KEY": ""}):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=90)
            self.assertFalse(app.exception)
            self.assertEqual(tuple(tab.label for tab in app.tabs), PAGES)
            original = {widget.key: widget.value for widget in app.number_input}
            for key, value in (("portfolio_size", 120000.), ("withdrawal", 5000.), ("price", 165.),
                               ("maximum", 5.), ("target", 4.), ("reserve", 15.), ("volatility_limit", 12.),
                               ("discount", 1.), ("growth_2", 5.), ("margin_2", 60.), ("limit_LQD", 30.)):
                app.number_input(key=key).set_value(value)
            app.radio(key="appearance").set_value("Light")
            app.selectbox(key="history_months").set_value(48)
            app.multiselect(key="funds").unselect("LQD")
            app.text_input(key="source").set_value("Public source, 2026-10-19")
            app.text_area(key="excerpt").set_value("One exact public source excerpt.")
            app.run(timeout=90)
            self.assertFalse(app.exception)
            self.assertTrue(any("Modified case" in banner.value for banner in app.info))
            if not app.slider(key="sleeve").proto.disabled:
                maximum = app.slider(key="sleeve").proto.max
                app.slider(key="sleeve").set_value(min(2., maximum)).run(timeout=90)
                self.assertFalse(app.exception)
            next(button for button in app.button if button.label == "Reset to Original Inputs").click().run(timeout=90)
            self.assertFalse(app.exception)
            self.assertEqual({widget.key: widget.value for widget in app.number_input}, original)
            self.assertEqual(app.radio(key="appearance").value, "Dark")
            self.assertEqual(app.selectbox(key="history_months").value, 60)
            self.assertEqual(len(app.multiselect(key="funds").value), 5)
            self.assertEqual(app.text_input(key="source").value, "")
            self.assertEqual(app.text_area(key="excerpt").value, "")
            self.assertEqual(app.slider(key="sleeve").value, 0.)
            self.assertTrue(app.slider(key="sleeve").proto.disabled)
            self.assertFalse(any("Modified case" in banner.value for banner in app.info))
            self.assertTrue(any("AI unavailable" in banner.value for banner in app.info))
            self.assertTrue(any(panel.label == "Saved AI Evidence Example" for panel in app.expander))
