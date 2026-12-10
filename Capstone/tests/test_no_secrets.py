import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.scan_secrets import inspect


class NoSecretsTests(unittest.TestCase):
    def test_tracked_files_contain_no_credentials(self):
        self.assertEqual(list(inspect()), [])
