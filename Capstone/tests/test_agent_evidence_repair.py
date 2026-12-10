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
            ("Visa's modeled $267.46 per share is the cutoff for buying.", ["E2"]),
            ("The comparison price from analysts is $267.46 per share.", ["E2"]),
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

    def test_structured_answer_repairs_only_the_failing_detail_sentence(self):
        catalog = Catalog()
        catalog.add("test.return", "Portfolio estimated annual return is 7.50%.",
                    "Portfolio", "frontier", "Return")
        catalog.visuals["etf-allocation"] = [{"Fund": "SGOV", "Weight": "55.0%"}]
        def claim(text):
            return {"text": text, "evidence": ["E1"]}

        simple = [claim("The portfolio has an estimated return."), claim("The figure is a model estimate.")]
        detail = [claim("The portfolio return estimate is 7.5%."),
                  claim("Portfolio volatility is 99%."),
                  claim("The return is annualized."), claim("The estimate applies to the portfolio.")]
        replacement = claim("Use the return figure when comparing the portfolio.")
        provider = Mock(side_effect=[
            json.dumps({"answer_simple": simple, "answer_detail": detail, "chart": "etf-allocation"}),
            json.dumps({"answer_detail": [replacement], "chart": "unrecognized"}),
        ])
        with patch("portfolio_agent.log_rejection") as log:
            answer = run_agent("test", "Portfolio", "Purdue GenAI Studio", None, {}, catalog, reply=provider)
        self.assertEqual(answer["answer_simple"], simple)
        self.assertEqual(answer["answer_detail"], [detail[0], *detail[2:], replacement])
        self.assertEqual(answer["chart"], "etf-allocation")
        self.assertEqual(answer["chart_data"], catalog.visuals["etf-allocation"])
        log.assert_called_once()
        repair = json.loads(provider.call_args.args[-1][-1]["content"])["repair"]
        self.assertEqual([(item["section"], item["number"]) for item in repair], [("answer_detail", "99%")])

    def test_committee_answer_restores_policy_triggers_from_evidence(self):
        catalog = Catalog()
        catalog.add("committee.reversal", "Decision 6 records the reversal conditions.",
                    "Committee", "committee", "Decision 6")
        claim = lambda text: {"text": text, "evidence": ["E1"]}
        provider = Mock(return_value=json.dumps({
            "answer_simple": [claim("The portfolio needs to meet its limits."),
                              claim("The committee reviews the mandate if it cannot do so.")],
            "answer_detail": [claim("The committee set portfolio limits."),
                              claim("The conditions apply to the current policy."),
                              claim("The mandate is available for review."),
                              claim("Compliance matters for the portfolio.")],
        }))
        answer = run_agent("What would change the committee's decision?", "Overview", "Purdue GenAI Studio",
                           {"candidate": None}, {"size": 100000., "withdrawal": 4000., "history_months": 60},
                           catalog, reply=provider)
        detail = " ".join(item["text"] for item in answer["answer_detail"])
        self.assertEqual(len(answer["answer_detail"]), 6)
        for phrase in ("$267 reopens research", "separate amendment", "volatility above 10%",
                       "SGOV below 10%", "return below 7.50%", "reviews the mandate"):
            self.assertIn(phrase, detail)
        self.assertTrue(all(claim_error(item, answer["evidence"]) is None for item in answer["answer_detail"]))

    def test_guide_prompt_sets_widget_text_and_header_clears_it(self):
        from studio_agent import open_agent

        state = {"agent_question_dialog": "A stale value"}
        with patch("studio_agent.st.session_state", state):
            open_agent("Portfolio")
            self.assertEqual(state["open_agent_context"], "Portfolio")
            self.assertEqual(state["agent_question_dialog"], "Help me understand the current case on the Portfolio tab.")
            open_agent("Valuation", prefill=False)
            self.assertEqual(state["open_agent_context"], "Valuation")
            self.assertEqual(state["agent_question_dialog"], "")
