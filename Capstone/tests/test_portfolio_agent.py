import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from decision import evaluate
from portfolio_agent import AgentGuardError, execute_tool, run_agent, run_what_if, screen_funds
from studio_catalog import Catalog

INPUTS = dict(size=100000., withdrawal=4000., price=402.61, maximum=0., target=7.5,
              reserve=10., discount=0., volatility_limit=10., history_months=60,
              fund_limits=None, overrides={})


class AgentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()

    def respond(self, actions):
        reply = Mock(side_effect=[json.dumps(action) for action in actions])
        with patch("portfolio_agent.log_rejection"):
            result = run_agent("Explain WACC", "Valuation", "Purdue GenAI Studio",
                               self.result, INPUTS, Catalog(), reply=reply)
        return result, reply

    def test_retries_unsupported_number_and_records_tool(self):
        result, reply = self.respond([
            {"tool": "calculate", "arguments": {"operation": "add", "left": 2, "right": 2}},
            {"answer": [{"text": "The result is 99.", "evidence": ["E1"]}]},
            {"answer": [{"text": "The result is 4.", "evidence": ["E1"]}]},
        ])
        self.assertEqual(reply.call_count, 3)
        self.assertEqual(result["audit"][0]["tool"], "calculate")
        self.assertIn("= 4", result["evidence"]["E1"].text)

    def test_unsupported_claim_is_rejected_twice(self):
        unsupported = {"answer": [{"text": "The result is $10,000.", "evidence": ["E1"]}]}
        with self.assertRaises(AgentGuardError) as guard:
            self.respond([
                {"tool": "glossary", "arguments": {"term": "WACC"}},
                unsupported, unsupported,
            ])
        self.assertEqual(len(guard.exception.rejected), 2)

    def test_sandbox_uses_locked_counterfactual_without_writing(self):
        path = Path(__file__).resolve().parents[1] / "inputs/model_inputs.json"
        before = path.read_bytes()
        cases = run_what_if(self.result, INPUTS, {"risk_free": .0609})
        self.assertAlmostEqual(cases["Original active case"]["Visa value"], 267.46, places=2)
        self.assertAlmostEqual(cases["Research what-if"]["Visa value"], 226.91, places=2)
        self.assertEqual(path.read_bytes(), before)

    def test_research_tool_uses_dated_cache_and_screens_funds(self):
        from investment_research import history_rows

        record = dict(ticker="SCHD", profile={"type": "ETF", "name": "Test ETF", "expense_ratio": .001},
                      prices={row[0][:7]: float(row[4]) for row in history_rows()[1:]},
                      source="https://finance.yahoo.com/quote/SCHD/", fetched_at="2026-12-08T00:00:00",
                      cached=True)
        with patch("portfolio_agent.research_ticker", return_value=record) as lookup:
            evidence = execute_tool("research_ticker", {"ticker": "SCHD"}, self.result, INPUTS, Catalog(), {})
        lookup.assert_called_once_with("SCHD")
        self.assertIn("cached", evidence[0].source)
        self.assertEqual(evidence[0].date, "2026-12-08")
        self.assertTrue(screen_funds(self.result, INPUTS, {"max_volatility": .06, "max_cost": .001}))
