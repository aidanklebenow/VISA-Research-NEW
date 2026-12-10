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

& $python run_app.py @args
exit $LASTEXITCODE
