import json
import os
import unittest
from unittest.mock import patch

from analyst import select_facts
from decision import evaluate
from portfolio import portfolio_volatility
from sleeve import aligned_estimates, allocation, sensitivity, valuation_cap, visa_issuer_weight
from src.visa_model import load


class IntegratedTests(unittest.TestCase):
    def test_hand_calculated_risk(self):
        self.assertAlmostEqual(portfolio_volatility([.5, .5], [[.01, 0], [0, .04]]), .0125 ** .5)

    def test_synchronized_before_after(self):
        estimates = aligned_estimates()
        self.assertEqual(estimates["months"], 60)
        base = evaluate()["candidate"]["weights"]
        before = allocation(base, 0, estimates)
        after = allocation(base, .05, estimates)
        self.assertAlmostEqual(before["volatility"], .06797580826175709)
        self.assertAlmostEqual(sum(after["weights"]), 1.)
        self.assertAlmostEqual(after["reserve_weight"], .5225)
        self.assertNotAlmostEqual(after["volatility"], before["volatility"])

    def test_range_and_veto(self):
        self.assertEqual(valuation_cap(405, 267, 179, 375, .07, 0, True), 0)
        self.assertEqual(valuation_cap(165, 267, 179, 375, .07, 0, False), 0)
        self.assertEqual(valuation_cap(165, 267, 179, 375, .07, 0, True), .07)
        self.assertAlmostEqual(valuation_cap(220, 267, 179, 375, .07, 0, True), .07 * (1-220/267))

    def test_invalid_grid_and_issuer_exposure(self):
        inputs, history = load()
        grid = sensitivity(inputs | {"terminal_growth": .095}, history)
        self.assertTrue(any("Invalid" in row.values() for row in grid))
        self.assertAlmostEqual(visa_issuer_weight([.5, .45, .05], [.01, 0]), .055)
        self.assertIsNone(visa_issuer_weight([.5, .45, .05], [None, 0]))

    def test_report_renders_only_app_facts(self):
        facts = {"v": "$267"}
        self.assertEqual(select_facts('{"Answer":["v"]}', facts, {"Answer": ["v"]}),
                         {"Answer": [("v", "$267")]})
        for raw in ('{"Answer":["$900"]}', '{"Answer":[900]}', '{"Answer":["v"],"Extra":900}'):
            with self.assertRaises(ValueError):
                select_facts(raw, facts, {"Answer": ["v"]})

    def test_app_key_free_and_price_changes_review_ceiling(self):
        from streamlit.testing.v1 import AppTest

        with patch.dict(os.environ, {"GENAI_API_KEY": "", "OPENAI_API_KEY": ""}):
            app = AppTest.from_file("../app.py").run(timeout=45)
            self.assertFalse(app.exception)
            self.assertIn("AI unavailable", " ".join(item.value for item in app.info))
            next(item for item in app.number_input if item.label.startswith("Trial maximum")).set_value(5.)
            next(item for item in app.number_input if item.label.startswith("Visa comparison")).set_value(220.)
            app.run(timeout=45)
            self.assertFalse(app.exception)
            self.assertEqual(next(item.value for item in app.metric if item.label == "Valuation Review Ceiling"), "0.9%")
            next(item for item in app.number_input if item.label.startswith("Visa comparison")).set_value(165.)
            app.run(timeout=45)
            self.assertFalse(app.exception)
            self.assertEqual(next(item.value for item in app.metric if item.label == "Valuation Review Ceiling"), "5.0%")
            app.slider[0].set_value(2.).run(timeout=45)
            self.assertFalse(app.exception)

            app.text_input(key="source").set_value("Public filing, 2026-10-19")
            app.text_area(key="excerpt").set_value("Client incentives may increase as contract terms change.")
            app.run(timeout=45)
            raw = json.dumps({"quote": "Client incentives may increase", "mechanism": "Margins could fall.",
                              "question": "When do contracts renew?"})
            for field, key, value in (
                (app.text_input, "source", "Updated public filing, 2026-10-20"),
                (app.text_area, "excerpt", "Client incentives may increase under new contracts."),
            ):
                app.text_area(key="response").set_value(raw).run(timeout=45)
                app.checkbox(key="verified").check().run(timeout=45)
                self.assertTrue(any("can advance to portfolio diligence" in row.value for row in app.markdown))
                field(key=key).set_value(value).run(timeout=45)
                self.assertFalse(app.exception)
                self.assertEqual(app.text_area(key="response").value, "")
                self.assertFalse(app.checkbox)
