from io import BytesIO
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from analyst import request_analysis, select_facts
from decision import evaluate
from evidence_review import request_studio_review
from help_text import HELP, help_for
from studio_ai import analyst_facts, ceiling_reasons, suggested_answer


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
        with patch("analyst.urlopen", side_effect=failure), self.assertRaisesRegex(ValueError, "20 requests per minute"):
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
            app.button(key="overview_suggestion_0").click().run(timeout=90)
            self.assertEqual(app.text_input(key="overview_question").value, "Why is the Visa ceiling 0% today?")
            app.button(key="overview_generate").click().run(timeout=90)
            self.assertTrue(any("[visa.price_cases]" in row.value and "$374.73" in row.value for row in app.markdown))
            next(button for button in app.button if button.label == "Load saved example").click().run(timeout=90)
            record = json.loads((path.parent / "evidence" / "ai-manual-review.json").read_text())
            _, source, excerpt = record["prompt"].splitlines()
            self.assertEqual(app.text_input(key="source").value, source.removeprefix("Source: "))
            self.assertEqual(app.text_area(key="excerpt").value, excerpt.removeprefix("Excerpt: "))
            self.assertFalse(any("The quote and format passed" in row.value for row in app.caption))

            values = {row.key: row.value for row in app.number_input}
            preview = lambda: next(button for button in app.button if button.label == "Preview at $165 comparison price")
            preview().click().run(timeout=90)
            self.assertEqual({row.key: row.value for row in app.number_input}, values | {"price": 165.})
            self.assertTrue(app.slider(key="sleeve").proto.disabled)
            app.number_input(key="maximum").set_value(5.).run(timeout=90)
            self.assertFalse(app.slider(key="sleeve").proto.disabled)
            next(button for button in app.button if button.label == "Back to original").click().run(timeout=90)
            self.assertEqual(app.number_input(key="price").value, 402.61)
            self.assertEqual(app.number_input(key="maximum").value, 5.)
            self.assertFalse(app.exception)
