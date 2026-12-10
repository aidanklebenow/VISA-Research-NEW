import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from run_app import read_environment

ROOT = Path(__file__).resolve().parents[1]


class LauncherTests(unittest.TestCase):
    def test_dotenv_parser_reads_literal_assignments_quietly(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "sample.txt"
            fixture.write_text(
                "\ufeff# Fixture only\nDEMO_TEXT=\"two words\"\n"
                "export DEMO_LITERAL='a # b'\nDEMO_EMPTY=\ninvalid line\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                self.assertEqual(read_environment(fixture), {
                    "DEMO_TEXT": "two words", "DEMO_LITERAL": "a # b", "DEMO_EMPTY": "",
                })
                self.assertEqual(read_environment(fixture.with_name("missing")), {})
            self.assertEqual(output.getvalue(), "")

    def test_powershell_runs_a_file_instead_of_inline_python(self):
        script = (ROOT / "run_app.ps1").read_text(encoding="utf-8")
        self.assertIn("& $python run_app.py @args", script)
        self.assertNotRegex(script, r"(?i)(?:python(?:\.exe)?\s+-c\b|@[\x22\x27])")
