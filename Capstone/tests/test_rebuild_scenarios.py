from pathlib import Path
import unittest
from unittest.mock import patch

from studio_scenarios import ORIGINAL, PRESETS, RATE_INPUTS, preset_case


class ScenarioTests(unittest.TestCase):
    def test_every_preset_uses_sidebar_inputs_and_runs(self):
        for name, preset in PRESETS.items():
            with self.subTest(name=name):
                self.assertLessEqual(set(preset.changes), set(ORIGINAL) | RATE_INPUTS)
                result = preset_case(name)
                self.assertGreater(result["Visa value"], 0)

    def test_reference_and_conditional_preview(self):
        original = preset_case("Original committee case")
        self.assertEqual(original["Visa value"], 267.4584567757873)
        self.assertEqual(original["Visa ceiling"], 0)
        self.assertEqual(original["Allocation"], {"SGOV": .55, "IEF": 0, "LQD": 0, "VTI": .30, "VXUS": .15})
        self.assertEqual(preset_case("Visa on sale")["Visa ceiling"], .05)

    def test_presets_only_pass_model_shifts_in_memory(self):
        with patch("studio_scenarios.evaluate", wraps=__import__("decision").evaluate) as evaluate:
            preset_case("Rates up 1%")
            self.assertEqual(evaluate.call_args.kwargs["overrides"], {"wacc_shift": .01})

    def test_visa_on_sale_selects_trial_weight_and_original_resets_it(self):
        from streamlit.testing.v1 import AppTest

        app_path = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(app_path), default_timeout=30).run()
        app.selectbox(key="scenario_name").set_value("Visa on sale").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.slider(key="sleeve").proto.disabled)
        self.assertEqual(app.slider(key="sleeve").value, 5.)
        self.assertTrue(any("$5,000" in element.proto.body for element in app.get("html")
                            if "aria-label='after'" in element.proto.body))

        app.slider(key="sleeve").set_value(3.).run()
        self.assertEqual(app.slider(key="sleeve").value, 3.)
        next(button for button in app.button if button.label == "Back to original case").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key="scenario_name").value, "Original committee case")
        self.assertTrue(app.slider(key="sleeve").proto.disabled)
        self.assertEqual(app.slider(key="sleeve").value, 0.)

    def test_two_changed_dollar_inputs_render_as_literal_currency(self):
        from streamlit.testing.v1 import AppTest

        app_path = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(app_path), default_timeout=30).run()
        app.number_input(key="portfolio_size").set_value(250_000.)
        app.number_input(key="withdrawal").set_value(6_000.).run()
        self.assertFalse(app.exception)
        banner = next(info.value for info in app.info if info.value.startswith("Modified case"))
        self.assertIn(r"\$100,000 → \$250,000", banner)
        self.assertIn(r"\$4,000 → \$6,000", banner)
        self.assertEqual(banner.count("$"), banner.count(r"\$"))
