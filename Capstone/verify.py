"""Run the key-free suite and save its real result for Methods."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def main():
    for name in ("GENAI_API_KEY", "GENAI_MODEL", "OPENAI_API_KEY", "OPENAI_MODEL",
                 "GEMINI_API_KEY", "GEMINI_MODEL", "SEC_USER_AGENT", "PURDUE_EMAIL"):
        os.environ.pop(name, None)
    os.chdir(ROOT)
    suite = unittest.defaultTestLoader.discover("tests")
    independent = unittest.defaultTestLoader.discover("tests", pattern="test_independent_recalc.py")
    independent_count = independent.countTestCases()
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    unsuccessful = [test.id() for tests in (
        result.failures, result.errors, result.skipped, result.expectedFailures
    ) for test, _ in tests] + [test.id() for test in result.unexpectedSuccesses]
    excluded = len(result.failures) + len(result.errors) + len(result.skipped) + len(result.expectedFailures) + len(result.unexpectedSuccesses)
    now = datetime.now(timezone.utc)
    record = {
        "total": result.testsRun,
        "passed": result.testsRun - excluded,
        "failed": len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses),
        "skipped": len(result.skipped),
        "run_date": now.date().isoformat(),
        "run_at_utc": now.isoformat(timespec="seconds"),
        "command": "python verify.py",
        "provider_mode": "key-free",
        "independent_recalculation": {
            "total": independent_count,
            "passed": independent_count - sum(item.startswith("test_independent_recalc.") for item in unsuccessful),
        },
    }
    destination = ROOT / "evidence" / "test-results.json"
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    temporary.replace(destination)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
