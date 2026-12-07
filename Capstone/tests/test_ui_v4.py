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
