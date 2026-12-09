"""Check the local targets and URL syntax used by the studio's source register."""
import csv
import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

from studio_sources import CAPSTONE, reconciliation_rows, source_rows

ROOT = Path(__file__).resolve().parents[1]


class SourceLinkTests(unittest.TestCase):
    def test_source_urls_and_local_paths(self):
        with (ROOT / "inputs/source_register.csv").open(newline="") as file:
            register = list(csv.DictReader(file))
        universe = json.loads((ROOT / "data/fund_universe.json").read_text())
        urls = {row["Link"] for row in source_rows()}
        urls.update(row["source"] for row in universe)
        urls.update(row["Filing"] for row in reconciliation_rows())
        urls.update(row["source_url"] for row in register if row["source_url"].startswith("https://"))
        for target in urls:
            with self.subTest(target=target):
                url = urlsplit(target)
                self.assertEqual(url.scheme, "https")
                self.assertTrue(url.hostname)
                self.assertFalse(any(character.isspace() for character in target))
                if target.startswith(CAPSTONE):
                    path = target.removeprefix(CAPSTONE).split("#", 1)[0]
                    self.assertTrue((ROOT / path).is_file(), path)
                if url.hostname == "github.com" and "/Project-" in url.path:
                    local = url.path.split("/", 5)[-1]
                    self.assertTrue((ROOT.parent / local).is_file(), local)
