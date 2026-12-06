import json
import unittest
from unittest.mock import patch

from decision import evaluate
from evidence_review import advancement, validate_response


class CapstoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = evaluate()

    def test_visa_known_answer(self):
        self.assertAlmostEqual(self.base["value"], 267.4584567757873, places=9)

    def test_portfolio_known_answer(self):
        candidate = self.base["candidate"]
        self.assertEqual(candidate["weights"], [.55, 0, 0, .30, .15])
        self.assertAlmostEqual(candidate["expected_return"], .07501332981935982, places=10)
        self.assertAlmostEqual(candidate["volatility"], .06797580826175709, places=10)

    def test_price_flows_to_portfolio_review(self):
        self.assertEqual(evaluate(price=402.61, max_weight=.05)["cap"], 0)
        result = evaluate(price=220, max_weight=.05)
        self.assertAlmostEqual(result["cap"], .05 * (1 - 220 / result["value"]))
        self.assertEqual(evaluate(price=165, max_weight=.10)["cap"], .07)
        self.assertEqual(evaluate(price=220, max_weight=.05, minimum_discount=.20)["cap"], 0)

    def test_favorable_valuation_cannot_override_portfolio_failure(self):
        result = evaluate(price=220, max_weight=.05, target=1)
        self.assertGreater(result["value"], result["price"])
        self.assertIsNone(result["candidate"])
        self.assertEqual(result["cap"], 0)

    def test_missing_portfolio_data_stops_pipeline(self):
        with patch("decision.run_portfolio", side_effect=FileNotFoundError("prices.csv")):
            with self.assertRaisesRegex(ValueError, "source data"):
                evaluate()

    def test_impossible_inputs(self):
        for price, cap in ((0, .05), (220, -.1), (220, 1.01), (float("nan"), .05)):
            with self.subTest(price=price, cap=cap), self.assertRaises(ValueError):
                evaluate(price=price, max_weight=cap)
        with self.assertRaisesRegex(ValueError, "Invalid mandate"):
            evaluate(target=1.01)

    def test_evidence_guard_controls_advancement(self):
        excerpt = "Client incentives may increase as contract terms change."
        raw = dict(quote="incentives fell by twenty percent", mechanism="Pressure on margins",
                   question="How quickly do contracts renew?")
        with self.assertRaisesRegex(ValueError, "quote must match"):
            validate_response(excerpt, json.dumps(raw))
        raw["quote"] = "incentives may increase as contract terms change"
        checked = validate_response(excerpt, json.dumps(raw))
        self.assertIn("verification is required", advancement(.05, None, True))
        self.assertIn("advance to portfolio diligence", advancement(.05, checked, True))
        self.assertNotIn("advance to portfolio diligence", advancement(.05, checked, False))
        self.assertIn("block", advancement(0, checked, True))


if __name__ == "__main__":
    unittest.main()
