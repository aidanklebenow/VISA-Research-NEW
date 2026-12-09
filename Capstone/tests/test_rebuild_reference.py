"""Published committee and locked changed-input display values."""
import unittest

from decision import evaluate
from src.analysis import reverse_dcf
from src.visa_model import run, scenario_inputs


class RebuildReferenceTests(unittest.TestCase):
    def test_original_committee_case(self):
        result = evaluate()
        visa = result["visa"]
        value = visa["valuation"]
        inputs, history = visa["inputs"], visa["history"]
        downside = run(scenario_inputs(inputs, "downside"), history)["valuation"]
        reverse = reverse_dcf(inputs, history, price=result["price"])
        candidate, benchmark = result["candidate"], result["benchmark"]
        self.assertEqual(dict(zip(result["tickers"], candidate["weights"])),
                         {"SGOV": .55, "IEF": 0, "LQD": 0, "VTI": .30, "VXUS": .15})
        displayed = {
            "base": (result["value"], ",.2f", "267.46"),
            "low": (result["low"], ",.2f", "179.08"),
            "high": (result["high"], ",.2f", "374.73"),
            "downside": (downside["per_share"], ",.2f", "128.79"),
            "WACC": (result["wacc"], ".2%", "8.74%"),
            "EV": (value["enterprise_value"], ",.0f", "519,167"),
            "equity": (value["equity_value"], ",.0f", "505,336"),
            "shares": (value["economic_shares"], ",.1f", "1,889.4"),
            "reverse DCF": (reverse["implied_net_revenue_cagr"], ".2%", "19.50%"),
            "terminal share": (value["terminal_share"], ".1%", "76.1%"),
            "Visa ceiling": (result["cap"], ".1%", "0.0%"),
            "portfolio return": (candidate["expected_return"], ".2%", "7.50%"),
            "portfolio volatility": (candidate["volatility"], ".2%", "6.80%"),
            "benchmark return": (benchmark["expected_return"], ".2%", "7.17%"),
            "benchmark volatility": (benchmark["volatility"], ".2%", "11.51%"),
        }
        for label, (actual, spec, expected) in displayed.items():
            with self.subTest(label=label):
                self.assertEqual(format(actual, spec), expected)

    def test_locked_changed_input(self):
        original = evaluate()
        self.assertEqual(original["visa"]["inputs"]["risk_free"], .0509)
        changed = evaluate(overrides={"risk_free": .0609})
        self.assertEqual(f"{changed['value']:.2f}", "226.91")
        self.assertEqual(f"{changed['wacc']:.2%}", "9.73%")
