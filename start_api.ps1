$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $projectRoot "backend\.venv\Scripts\python.exe"
$bundledPython = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

if (Test-Path $venvPython) {
  $python = $venvPython
} elseif (Test-Path $bundledPython) {
  $python = $bundledPython
} else {
  $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
  if (-not $pythonCommand) {
    throw "Python was not found. Install Python or run this from the Codex environment."
  }
  $python = $pythonCommand.Source
}

Write-Host "Starting StockT API at http://127.0.0.1:8000"
Write-Host "Press Ctrl+C to stop."
& $python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
