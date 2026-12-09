import json
import unittest
from unittest.mock import Mock, patch

from portfolio_agent import Evidence, claim_error, run_agent
from studio_catalog import Catalog


class EvidenceRepairTests(unittest.TestCase):
    def test_equivalent_rounding_and_metric_attribution(self):
        evidence = {
            "E1": Evidence("Portfolio estimated annual return is 7.50%.", "Model", "2026-12-09", number="7.50%"),
            "E2": Evidence("Visa base value per share is $267.46.", "Model", "2026-12-09", number="$267.46"),
            "E4": Evidence("The hypothetical risk-free rate is 6.09%.", "Model", "2026-12-09", number="6.09%"),
            "E3": Evidence("The portfolio weight in SGOV is 55.00%.", "Model", "2026-12-09", number="55.00%"),
        }
        for text, refs in (
            ("Portfolio return is 7.5%.", ["E1"]), ("Visa is worth about $267 per share.", ["E2"]),
        ):
            self.assertIsNone(claim_error({"text": text, "evidence": refs}, evidence))
        for text, refs in (
            (" portfolio value is $267.46 per share.", ["E2"]),
            ("Visa is worth $267 per share.", ["E2"]),
            ("Portfolio volatility is 7.5%.", ["E1"]),
            ("The baseline risk-free rate is 6.09%.", ["E4"]),
            ("The portfolio weight in VTI is 55%.", ["E3"]),
        ):
            self.assertIsNotNone(claim_error({"text": text, "evidence": refs}, evidence))

    def test_retains_verified_sentence_after_two_repairs(self):
        catalog = Catalog()
        catalog.add("test.return", "Portfolio estimated annual return is 7.50%.",
                    "Portfolio", "frontier", "Return")
        good = {"text": "Portfolio estimated annual return is 7.5%.", "evidence": ["E1"]}
        bad = {"text": "Portfolio volatility is 99%.", "evidence": ["E1"]}
        def send(*args):
            if send_mock.call_count > 1:
                repair = json.loads(args[-1][-1]["content"])["repair"]
                self.assertEqual(repair[0]["number"], "99%")
            return json.dumps({"answer": [good, bad]})
        send_mock = Mock(side_effect=send)
        with patch("portfolio_agent.log_rejection") as log:
            result = run_agent("test", "Portfolio", "Purdue GenAI Studio", None, {}, catalog, reply=send_mock)
        self.assertEqual(result["claims"], [good])
        self.assertEqual(result["removed"], 1)
        self.assertEqual(send_mock.call_count, 3)
        self.assertEqual(log.call_count, 3)
