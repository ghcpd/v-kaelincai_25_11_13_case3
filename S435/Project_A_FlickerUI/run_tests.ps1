# PowerShell version of run tests
$ErrorActionPreference = 'Stop'
cd $PSScriptRoot
if (-not (Test-Path -Path .venv)) {
  python -m venv .venv
}
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install
Start-Process -NoNewWindow -FilePath python -ArgumentList "-m uvicorn src.server:app --host 127.0.0.1 --port 8000" -PassThru | Out-Null
Start-Sleep -Seconds 1
pytest -q tests/test_pre_flicker.py tests/test_pre_overlap.py
# Killing background uvicorn is non-trivial; leave running.
