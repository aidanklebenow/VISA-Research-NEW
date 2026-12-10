from io import BytesIO
import json
import os
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from analyst import BLOCKED, BlockedAnswer, request_analysis, select_facts
from decision import evaluate
from evidence_review import request_studio_review
from help_text import HELP, help_for
from studio_ai import analyst_facts, ceiling_reasons, question_facts, suggested_answer
from studio_ui import money, pct, share


class UiV3Tests(unittest.TestCase):
    def test_help_uses_one_plain_language_template(self):
        for key in HELP:
            with self.subTest(key=key):
                paragraph = help_for(key, "0.00%")
                for label in ("What it is:", "Raise it:", "Lower it:", "Default:"):
                    self.assertIn(label, paragraph)

    def test_why_ceiling_cites_price_high_case_and_risk_includes_limit(self):
        case = evaluate()
        inputs = {"discount": 0., "maximum": 0., "target": 7.5, "volatility_limit": 10.}
        facts = analyst_facts(case, inputs, None)
        answer = suggested_answer("Why is the ceiling 0%?", facts)["Answer"]
        self.assertIn("visa.price_cases", [identifier for identifier, _ in answer])
        self.assertIn("$402.61", facts["visa.price_cases"])
        self.assertIn("$374.73", facts["visa.price_cases"])
        self.assertIn("above the high case", facts["visa.price_cases"])
        self.assertIn("6.8% vs the 10.0% limit — passes", facts["etf.risk"])
        self.assertIn("less than 0.1 percentage points", facts["etf.return"])
        self.assertIn("above the $374.73 high case", ceiling_reasons(case, inputs)[0])
        self.assertGreaterEqual(len(answer), 2)
        self.assertLessEqual(len(answer), 4)

    def test_guard_rejects_duplicates_and_short_live_answers(self):
        facts = {"a": "Fact A.", "b": "Fact B."}
        allowed = {"Strengths": ["a", "b"], "Risks": ["a", "b"]}
        with self.assertRaisesRegex(ValueError, "repeated"):
            select_facts('{"Strengths":["a"],"Risks":["a"]}', facts, allowed)
        with self.assertRaises(ValueError):
            select_facts('{"Answer":["a"]}', facts, {"Answer": ["a", "b"]}, answer_minimum=2)
        answer = select_facts('{"Answer":["a","b"]}', facts, {"Answer": ["a", "b"]}, answer_minimum=2)
        self.assertEqual(len(answer["Answer"]), 2)

    def test_purdue_rate_limit_messages_do_not_include_credentials(self):
        failure = HTTPError("https://example.invalid", 429, "Rate limited", None, BytesIO())
        with patch("analyst.urlopen", side_effect=failure), self.assertRaisesRegex(ValueError, "20/min"):
            request_analysis("Purdue GenAI Studio", "test", "placeholder", "Question", {}, {})
        with patch("urllib.request.urlopen", side_effect=failure), self.assertRaisesRegex(ValueError, "20 requests per minute"):
            request_studio_review("Prompt", "placeholder", "test")

    def test_key_free_overview_preview_and_saved_evidence(self):
        from streamlit.testing.v1 import AppTest

        path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"GENAI_API_KEY": "", "OPENAI_API_KEY": ""}):
            app = AppTest.from_file(str(path)).run(timeout=90)
            self.assertFalse(app.exception)
            self.assertIn("Ask the AI", [tab.label for tab in app.tabs])
            self.assertTrue(any("add GENAI_API_KEY to .env" in row.value for row in app.info))
            app.selectbox(key="common_question").set_value(("Visa decision", "Why can't the portfolio buy Visa right now?")).run(timeout=90)
            self.assertTrue(any("[visa.price_cases]" in row.value and "$374.73" in row.value for row in app.markdown))
            self.assertTrue(any(row.value.startswith("Pre-written fact summary (no AI)") for row in app.caption))
            next(button for button in app.button if button.label == "Load saved example").click().run(timeout=90)
            record = json.loads((path.parent / "evidence" / "ai-manual-review.json").read_text())
            _, source, excerpt = record["prompt"].splitlines()
            self.assertEqual(app.text_input(key="source").value, source.removeprefix("Source: "))
            self.assertEqual(app.text_area(key="excerpt").value, excerpt.removeprefix("Excerpt: "))
            self.assertFalse(any("The quote and format passed" in row.value for row in app.caption))

            values = {row.key: row.value for row in app.number_input}
            preview = lambda: next(button for button in app.button if button.label == "Preview at $165 comparison price")
            preview().click().run(timeout=90)
            self.assertEqual({row.key: row.value for row in app.number_input}, values | {"price": 165., "maximum": 5.})
            self.assertFalse(app.slider(key="sleeve").proto.disabled)
            self.assertEqual(app.slider(key="sleeve").value, 5.)
            next(button for button in app.button if button.label == "Back to original").click().run(timeout=90)
            self.assertEqual(app.number_input(key="price").value, 402.61)
            self.assertEqual(app.number_input(key="maximum").value, 0.)
            self.assertFalse(app.exception)

    def test_every_number_can_be_blank(self):
        from streamlit.testing.v1 import AppTest

        path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"GENAI_API_KEY": "", "OPENAI_API_KEY": ""}):
            app = AppTest.from_file(str(path)).run(timeout=90)
            count = len(app.number_input)
            self.assertGreater(count, 20)
            for widget in app.number_input:
                widget.set_value(None)
            app.run(timeout=90)
            self.assertFalse(app.exception)
            self.assertEqual(sum("Blank — using original value" in row.value for row in app.caption), count)
            self.assertTrue(any(item.value == "$267.46" for item in app.metric))
            self.assertFalse(any("Modified case" in row.value for row in app.info))
            for formatter in (money, pct, share):
                self.assertEqual(formatter(None), "—")

    @staticmethod
    def provider_reply(raw):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(
            {"choices": [{"message": {"content": raw}}]}
        ).encode()
        return response

    def test_relevant_ids_are_sent_to_the_provider(self):
        inputs = {"discount": 0., "maximum": 0., "target": 7.5, "volatility_limit": 10.,
                  "reserve": 10., "size": 100000.}
        all_facts = analyst_facts(evaluate(), inputs, None)
        for question, expected in (
            ("How much is the SGOV reserve?", ("etf.reserve", "etf.weights")),
            ("How does the portfolio compare to 60/40?", ("benchmark.6040", "etf.return", "etf.risk")),
            ("What are the biggest risks?", ("risk.valuation", "etf.return", "mandate.issuer")),
        ):
            with self.subTest(question=question):
                facts, required = question_facts(question, all_facts)
                raw = json.dumps({"Answer": expected})
                with patch("analyst.urlopen", return_value=self.provider_reply(raw)) as send:
                    result = request_analysis("Purdue GenAI Studio", "test", "dummy", question,
                                              facts, {"Answer": list(facts)}, required=required)
                payload = json.loads(send.call_args.args[0].data)
                offered = json.loads(payload["messages"][-1]["content"])
                self.assertEqual(offered["required"], list(expected))
                self.assertTrue(set(expected).issubset(offered["facts"]))
                self.assertNotIn("visa.price_cases", offered["facts"])
                self.assertEqual([key for key, _ in result["Answer"]], list(expected))
                self.assertIn("question actually asked", payload["messages"][0]["content"])

    def test_guard_retries_once_and_redacts_rejected_replies(self):
        facts = {"a": "Fact A.", "b": "Fact B."}
        allowed = {"Answer": list(facts)}
        bad = self.provider_reply('{"Answer":["dummy","outside"]}')
        good = self.provider_reply('{"Answer":["a","b"]}')
        with patch("analyst.urlopen", side_effect=[bad, good]) as send:
            response = request_analysis("Purdue GenAI Studio", "test", "dummy", "Question", facts, allowed)
        self.assertEqual(len(response["Answer"]), 2)
        self.assertEqual(send.call_count, 2)
        prompt = json.loads(send.call_args.args[0].data)["messages"][0]["content"]
        self.assertIn("previous response failed validation", prompt)
        with patch("analyst.urlopen", return_value=bad) as send:
            with self.assertRaises(BlockedAnswer) as rejected:
                request_analysis("Purdue GenAI Studio", "test", "dummy", "Question", facts, allowed)
        self.assertEqual(str(rejected.exception), BLOCKED)
        self.assertEqual(send.call_count, 2)
        self.assertTrue(all("[redacted]" in raw and "dummy" not in raw for raw in rejected.exception.replies))
        with patch("analyst.urlopen", side_effect=URLError("connection failed")) as send:
            with self.assertRaisesRegex(ValueError, "add GENAI_API_KEY to .env"):
                request_analysis("Purdue GenAI Studio", "test", "dummy", "Question", facts, allowed)
        self.assertEqual(send.call_count, 1)

    def test_suggestion_dispatches_live_and_blocked_reply_is_visible(self):
        from streamlit.testing.v1 import AppTest

        path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"GENAI_API_KEY": "dummy", "GENAI_MODEL": "test"}):
            app = AppTest.from_file(str(path)).run(timeout=90)
            with patch("studio_chat.request_analysis", side_effect=BlockedAnswer(["Rejected content"])) as send:
                app.selectbox(key="common_question").set_value(("Visa decision", "Why can't the portfolio buy Visa right now?")).run(timeout=90)
            self.assertEqual(send.call_count, 1)
            self.assertEqual(send.call_args.args[3], "Why can't the portfolio buy Visa right now?")
            self.assertTrue(any(row.value == BLOCKED for row in app.warning))
            self.assertTrue(any(item.label == "Rejected AI reply" for item in app.expander))
            self.assertFalse(any("Pre-written fact summary" in row.value for row in app.caption))
