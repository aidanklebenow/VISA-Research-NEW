import unittest

from studio_sources import VIEWS, source_rows, view_attribution


class StudioV4Tests(unittest.TestCase):
    def test_attribution_uses_documented_sources_and_units(self):
        for name in VIEWS:
            with self.subTest(name=name):
                caption = view_attribution(name)
                self.assertIn("Source: [", caption)
                self.assertTrue(caption.split(" · Source:")[0])
        rows = source_rows()
        self.assertEqual(sum("adjusted history" in row["Item"] for row in rows), 5)
        self.assertTrue(any("CPIAUCSL" in row["Link"] for row in rows))
        self.assertTrue(any("sec.gov" in row["Link"] for row in rows))
        self.assertEqual(view_attribution("unattributed"), "Source: model assumption (see Methods)")

    def test_valuation_table_flags_derive_from_outputs(self):
        from decision import evaluate
        from src.analysis import reverse_dcf
        from studio_analysis import pro_forma
        from studio_tables import operating_table, valuation_signals
        from studio_ui import table_markup
        from help_text import GLOSSARY

        result = evaluate()
        visa = result["visa"]
        rows = pro_forma(visa)
        display, flags = operating_table(rows)
        self.assertIn("Year 1 (FY ending Oct 2027)", display[0])
        self.assertIn(("Growth", "Year 1 (FY ending Oct 2027)"), flags)
        html = table_markup(display, {}, key="pro-forma-test", row_help=GLOSSARY, flags=flags)
        self.assertNotIn("ⓘ", html.split("</thead>", 1)[0])
        self.assertEqual(html.count("studio-row-help"), len(display))
        self.assertIn("studio-notable", html)
        implied = reverse_dcf(visa["inputs"], visa["history"], price=result["price"])
        signals, notable = valuation_signals(result, rows, implied)
        self.assertEqual(next(row["Value"] for row in signals if row["Measure"] == "Reverse DCF growth"), "19.50%")
        self.assertIn("including the high case", notable["Price premium to base", "Value"])
        self.assertIn("after Year 5", notable["Terminal PV share", "Value"])

    def test_sensitivity_only_flags_actual_high_and_invalid_cells(self):
        from studio_tables import grid_flags

        grid = [
            {"WACC": "3.0%", "2.00%": "$401.00", "3.50%": "Invalid", "4.00%": "Invalid"},
            {"WACC": "5.0%", "2.00%": "$310.00", "3.50%": "$420.00", "4.00%": "$425.00"},
            {"WACC": "6.0%", "2.00%": "$290.00", "3.50%": "$360.00", "4.00%": "$400.00"},
        ]
        flags = grid_flags(grid, 402.61)
        self.assertIn("Invalid", flags["3.0%", "3.50%"])
        self.assertIn("Base cell", flags["5.0%", "3.50%"])
        self.assertIn("exceeds", flags["5.0%", "4.00%"])
        self.assertNotIn(("6.0%", "2.00%"), flags)

    def test_question_bank_glossary_scope_and_evidence_links(self):
        from analyst import select_facts
        from decision import evaluate
        from studio_ai import analyst_facts
        from studio_catalog import build_catalog
        from studio_chat import COMMON_QUESTIONS, QUESTION_OPTIONS, context_for, evidence_cards, scoped_reply
        from json import dumps

        result = evaluate()
        inputs = {"discount": 0., "maximum": 0., "target": 7.5, "volatility_limit": 10.,
                  "reserve": 10., "size": 100000., "withdrawal": 4000.,
                  "history_months": 60, "fund_limits": None}
        catalog = build_catalog(result, inputs, None, None, [], analyst_facts(result, inputs, None))
        self.assertGreaterEqual(len(QUESTION_OPTIONS), 20)
        self.assertEqual(len(COMMON_QUESTIONS), 8)
        for category, question in QUESTION_OPTIONS:
            with self.subTest(category=category, question=question):
                self.assertTrue(set(COMMON_QUESTIONS[category][question]).issubset(catalog.facts))
        facts, required = context_for("What does WACC stand for?", catalog)
        self.assertIn("glossary.wacc", required)
        reply = select_facts(dumps({"Answer": list(facts)}), facts, {"Answer": list(facts)})
        cards = evidence_cards(reply, catalog)
        self.assertEqual(len(cards), len(reply["Answer"]))
        self.assertIn("Weighted average cost of capital", cards[0][1].text)
        self.assertIn("glossary.wacc", [identifier for identifier, _ in cards])
        self.assertTrue(all(fact.tab and fact.view for _, fact in cards))
        facts, _ = context_for("Give me stock tips for AAPL", catalog)
        self.assertFalse(facts)
        self.assertTrue(any("cannot provide stock tips" in text for _, text in scoped_reply(catalog)["Answer"]))
        with self.assertRaises(ValueError):
            select_facts('{"Answer":["$123.45"]}', {"a": "Case fact."}, {"Answer": ["a"]})

    def test_chat_mocked_provider_scoping_and_history(self):
        import os
        from pathlib import Path
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest

        path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"GENAI_API_KEY": "fixture", "GENAI_MODEL": "fixture-model"}):
            app = AppTest.from_file(str(path)).run(timeout=90)
            with patch("studio_chat.request_analysis") as provider:
                def choose(*args, **kwargs):
                    facts = args[4]
                    return {"Answer": [(key, facts[key]) for key in facts]}
                provider.side_effect = choose
                app.chat_input(key="analyst_chat_input").set_value("What does WACC stand for?").run(timeout=90)
                self.assertFalse(app.exception)
                self.assertIn("glossary.wacc", provider.call_args.kwargs["required"])
                self.assertTrue(any("Evidence · glossary.wacc" in row.value for row in app.caption))
                app.chat_input(key="analyst_chat_input").set_value("Give me stock tips for AAPL").run(timeout=90)
                self.assertEqual(provider.call_count, 1)
                self.assertTrue(any("cannot provide stock tips" in row.value for row in app.markdown))
                self.assertEqual(len(app.session_state["studio_chat"]), 2)
            next(button for button in app.button if button.label == "Clear chat").click().run(timeout=90)
            self.assertEqual(app.session_state["studio_chat"], [])

    def test_methods_validation_handles_unfilled_and_completed_records(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from studio_validation import locked_record_present, read_test_results

        self.assertFalse(locked_record_present(""))
        fixture = """Pre-run GitHub commit: published record

## After Running With AI Off

Execution evidence: linked run

Actual results and decision effect: comparison complete

Reconciliation: reviewed
"""
        self.assertTrue(locked_record_present(fixture))
        self.assertFalse(locked_record_present(fixture.replace("linked run", "")))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test-results.json"
            self.assertIsNone(read_test_results(path))
            path.write_text("invalid")
            self.assertIsNone(read_test_results(path))
            evidence = {"passed": 3, "total": 3, "run_date": "2026-12-07"}
            path.write_text(json.dumps(evidence))
            self.assertEqual(read_test_results(path), evidence)
