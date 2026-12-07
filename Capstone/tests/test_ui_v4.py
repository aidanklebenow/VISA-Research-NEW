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
