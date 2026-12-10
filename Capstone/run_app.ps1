$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$capstoneVenv = Join-Path $env:LOCALAPPDATA "venvs\capstone"
$python = Join-Path $capstoneVenv "Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    py -3.14 -m venv $capstoneVenv
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $python -c @'
import os
import re
import sys
from pathlib import Path

import certifi

env_file = Path(".env")
if env_file.is_file():
    for line in env_file.read_text(encoding="utf-8-sig").splitlines():
        match = re.fullmatch(r"\s*(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.*?)\s*", line)
        if match:
            name, value = match.groups()
            if len(value) >= 2 and value[0] in "\042\047" and value[-1] == value[0]:
                value = value[1:-1]
            os.environ[name] = value

os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.execv(sys.executable, [sys.executable, "-m", "streamlit", "run", "app.py", *sys.argv[1:]])
'@ @args
exit $LASTEXITCODE
