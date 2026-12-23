# Start Backend (FastAPI) + Web (Next.js) in separate windows — excludes mobile/
# Usage:
#   .\start-dev.ps1
#   .\start-dev.ps1 -Migrate   (runs Alembic migrations before starting servers)

param(
    [switch]$Migrate
)

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
$BackendDir = Join-Path $Root "backend"
$WebDir = Join-Path $Root "web"
$PythonExe = Join-Path $BackendDir ".venv\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    Write-Host "ERROR: Backend venv not found at $PythonExe" -ForegroundColor Red
    Write-Host "Create it first: cd backend; python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt" -ForegroundColor Yellow
    exit 1
}

if (-not (Test-Path (Join-Path $WebDir "node_modules"))) {
    Write-Host "ERROR: web\node_modules not found." -ForegroundColor Red
    Write-Host "Install dependencies first: cd web; npm install" -ForegroundColor Yellow
    exit 1
}

if ($Migrate) {
    Write-Host "Running Alembic migrations (upgrade head)..." -ForegroundColor Cyan
    & $PythonExe -m alembic -c (Join-Path $BackendDir "alembic.ini") upgrade head
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Database migration failed. Fix the error above and retry." -ForegroundColor Red
        exit 1
    }
}

Write-Host "Starting ApePura Backend (FastAPI) on http://localhost:8000 ..." -ForegroundColor Green
Start-Process powershell -WorkingDirectory $BackendDir -ArgumentList @(
    "-NoExit",
    "-Command",
    "`$Host.UI.RawUI.WindowTitle = 'ApePura Backend (FastAPI :8000)'; & '$PythonExe' -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
)

Write-Host "Starting ApePura Web (Next.js) on http://localhost:3000 ..." -ForegroundColor Green
Start-Process powershell -WorkingDirectory $WebDir -ArgumentList @(
    "-NoExit",
    "-Command",
    "`$Host.UI.RawUI.WindowTitle = 'ApePura Web (Next.js :3000)'; npm run dev"
)

Write-Host ""
Write-Host "All services launched (mobile excluded):" -ForegroundColor Cyan
Write-Host "  Web App:    http://localhost:3000"
Write-Host "  API Docs:   http://localhost:8000/docs"
Write-Host "  API Health: http://localhost:8000/api/v1/health"
Write-Host ""
Write-Host "Close the two opened terminal windows to stop the servers." -ForegroundColor DarkGray
