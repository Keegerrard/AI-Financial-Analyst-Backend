# One-time setup: create .venv and install backend + frontend dependencies.
$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
Set-Location $Root

Write-Host "Project root: $Root"

if (-not (Test-Path "$Root\.venv\Scripts\python.exe")) {
    Write-Host "Creating virtual environment (.venv)..."
    python -m venv "$Root\.venv"
}

$Py = "$Root\.venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    Write-Error "Python venv failed. Is 'python' on PATH?"
    exit 1
}

Write-Host "Upgrading pip..."
& $Py -m pip install --upgrade pip

Write-Host "Installing backend requirements..."
& $Py -m pip install -r "$Root\backend\requirements.txt"

Write-Host "Installing frontend requirements..."
& $Py -m pip install -r "$Root\frontend\requirements.txt"

Write-Host ""
Write-Host "Done."
Write-Host "  Activate:  .\.venv\Scripts\Activate.ps1"
Write-Host "  Backend:   cd backend; python main.py"
Write-Host "  Frontend:  cd frontend; python -m streamlit run app.py"
Write-Host "Ensure backend\.env exists with GEMINI_API_KEY (see .env.example)."
