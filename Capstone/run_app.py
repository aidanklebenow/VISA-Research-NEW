"""Launch Capstone from PowerShell or another shell without inline Python."""
import os
from pathlib import Path
import re
import subprocess
import sys

import certifi

ROOT = Path(__file__).resolve().parent
ASSIGNMENT = re.compile(r"\s*(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.*?)\s*")


def read_environment(path):
    """Read simple dotenv assignments without evaluating or printing values."""
    if not path.is_file():
        return {}

    values = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if match := ASSIGNMENT.fullmatch(line):
            name, value = match.groups()
            if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
                value = value[1:-1]
            values[name] = value
    return values


def main():
    os.chdir(ROOT)
    if os.environ.get("CAPSTONE_SKIP_LOCAL_ENV") != "1":
        os.environ.update(read_environment(ROOT / ".env"))
    if not os.environ.get("SSL_CERT_FILE"):
        os.environ["SSL_CERT_FILE"] = certifi.where()

    argv = [sys.executable, "-m", "streamlit", "run", "app.py", *sys.argv[1:]]
    if os.name == "nt":
        # subprocess quotes arguments for Windows, including paths containing spaces.
        return subprocess.call(argv)
    os.execv(sys.executable, argv)


if __name__ == "__main__":
    sys.exit(main())
