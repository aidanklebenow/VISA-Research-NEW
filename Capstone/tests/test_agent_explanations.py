"""Regression checks for common questions and complete, verified fallbacks."""
import json
import unittest
from unittest.mock import Mock, patch

from agent_explanations import common_explanation, explanation_topic
from decision import evaluate
from portfolio_agent import claim_error, run_agent
from studio_catalog import Catalog


class ExplanationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()
        cls.inputs = {"size": 100000., "withdrawal": 4000., "history_months": 60, "maximum": 0., "discount": 0.}
        cls.catalog = Catalog()
        cls.catalog.add("test.context", "The model has a saved reference case.", "Overview", "etf-allocation", "Case")

    def test_rephrasings_have_the_same_topic(self):
        cases = {
            "sgov": ("Why 55% in SGOV?", "Why so much SGOV", "why treasury bills"),
            "visa": ("Why is the Visa ceiling 0%?", "What keeps Visa out of the portfolio?"),
            "review": ("What price reopens Visa research?", "At what share price would you revisit Visa?"),
            "benchmark": ("How does this compare to 60/40?", "What does the balanced benchmark tell us?"),
            "risks": ("What are the biggest risks?", "What key risks should the committee watch?"),
            "withdrawals": ("Can we support the annual withdrawals?", "What if I take out $6,000 every year?"),
            "sensitivity": ("How sensitive is Visa's value to WACC and g?", "What happens if terminal growth changes?"),
            "decision": ("What would change the committee's decision?", "What are the reversal triggers?"),
            "fund": ("Why add another ETF?", "What changes when adding a fund?", "Research SCHD and tell me if it fits."),
        }
        for topic, variants in cases.items():
            for question in variants:
                with self.subTest(question=question):
                    self.assertEqual(explanation_topic(question), topic)
                    with patch("investment_research.research_ticker", side_effect=ValueError("No fixture")):
                        _, rows = common_explanation(question, self.result, self.inputs, self.catalog)
                    self.assertEqual(sum(item.framing == "summary" for item in rows), 2)
                    self.assertGreaterEqual(sum(item.framing == "detail" for item in rows), 4)

    def test_client_questions_keep_their_verified_routes(self):
        from studio_agent import QUESTION_CHOICES

        questions = (
            ("How sensitive is Visa's value to the discount rate (WACC) and long-term growth?", "sensitivity"),
            ("Why is so much of my money in Treasury bills (SGOV)?", "sgov"),
            ("Why can't the portfolio buy Visa right now?", "visa"),
            ("At what price would Visa be worth a closer look?", "review"),
            ("How does my portfolio compare with a standard 60% stock / 40% bond mix?", "benchmark"),
            ("What are the biggest risks to my plan?", "risks"),
            ("Can I keep withdrawing $4,000 a year?", "withdrawals"),
            ("What would make the committee change its decision?", "decision"),
            ("Would the Schwab U.S. Dividend Equity fund (SCHD) fit my portfolio?", "fund"),
            ("What would happen if we added Apple stock (AAPL)?", "fund"),
        )
        choices = {question for _, question in QUESTION_CHOICES}
        for question, topic in questions:
            with self.subTest(question=question):
                self.assertIn(question, choices)
                self.assertEqual(explanation_topic(question), topic)
        self.assertEqual(explanation_topic("Why is so much in SGOV?"), "sgov")
        self.assertEqual(explanation_topic("Why is the Visa ceiling 0%?"), "visa")

    def test_guard_failure_keeps_two_cited_reason_sentences_and_detail(self):
        malformed = {"answer_simple": [{"text": "SGOV has 99% volatility.", "evidence": ["E1"]}],
                     "answer_detail": []}
        reply = Mock(return_value=json.dumps(malformed))
        with patch("portfolio_agent.log_rejection"):
            answer = run_agent("Why 55% in SGOV?", "Overview", "Purdue GenAI Studio",
                               self.result, self.inputs, self.catalog, reply=reply)
        self.assertTrue(answer["fallback"])
        self.assertEqual(len(answer["answer_simple"]), 2)
        self.assertGreaterEqual(len(answer["answer_detail"]), 4)
        self.assertTrue(all(claim_error(claim, answer["evidence"]) is None for claim in answer["claims"]))
        combined = " ".join(claim["text"] for claim in answer["claims"])
        for fact in ("$4,000", "lowest-volatility", "55%", "7.50%", "6.80%", "10%", "highest SGOV"):
            self.assertIn(fact, combined)
        self.assertTrue(all("99%" not in claim["text"] for claim in answer["claims"]))

    def test_provider_error_is_saved_as_a_note_with_a_complete_answer(self):
        reply = Mock(side_effect=ValueError("Network error while contacting the AI provider."))
        answer = run_agent("What keeps Visa out of the portfolio?", "Overview", "Purdue GenAI Studio",
                           self.result, self.inputs, self.catalog, reply=reply)
        self.assertIn("Network error", answer["guard_note"])
        self.assertEqual(len(answer["answer_simple"]), 2)
        self.assertIn("$402.61", answer["answer_simple"][0]["text"])
        self.assertIn("$374.73", answer["answer_simple"][0]["text"])

    def test_rephrased_withdrawal_uses_the_requested_amount(self):
        _, rows = common_explanation("What if I take out $6,000 every year?", self.result, self.inputs, self.catalog)
        self.assertIn("$6,000", rows[0].text)
        self.assertNotIn("$4,000", rows[0].text)
