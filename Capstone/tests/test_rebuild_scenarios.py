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
