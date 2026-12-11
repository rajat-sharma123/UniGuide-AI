# UniGuide AI — Windows PowerShell Startup Script
$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

Write-Host "Starting UniGuide AI Backend (FastAPI on http://127.0.0.1:8000)..." -ForegroundColor Cyan
$backend = Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $RootDir -PassThru

Start-Sleep -Seconds 2

Write-Host "Starting UniGuide AI Frontend (Vite on http://127.0.0.1:5173)..." -ForegroundColor Green
$frontendDir = Join-Path $RootDir "frontend"
$frontend = Start-Process -FilePath "npm.cmd" -ArgumentList "run", "dev", "--", "--host", "127.0.0.1", "--port", "5173" -WorkingDirectory $frontendDir -PassThru

Write-Host ""
Write-Host "UniGuide AI is running:" -ForegroundColor White
Write-Host "  Frontend UI : http://127.0.0.1:5173" -ForegroundColor Green
Write-Host "  Backend API : http://127.0.0.1:8000/docs" -ForegroundColor Cyan
Write-Host "Press Ctrl+C or close the spawned windows to stop."

try {
    Wait-Process -Id $backend.Id, $frontend.Id
} finally {
    if (!$backend.HasExited) { Stop-Process -Id $backend.Id -Force -ErrorAction SilentlyContinue }
    if (!$frontend.HasExited) { Stop-Process -Id $frontend.Id -Force -ErrorAction SilentlyContinue }
}
