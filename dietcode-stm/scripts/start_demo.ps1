# start_demo.ps1
# Start the DietCode STM System (Backend + Frontend) in separate windows
$ErrorActionPreference = "Stop"

Write-Host "Starting DietCode STM System..." -ForegroundColor Green

Start-Process powershell -ArgumentList "-NoExit", "-File", ".\start_backend.ps1" -WindowStyle Normal
Write-Host "Backend started in a new window." -ForegroundColor Cyan

Start-Sleep -Seconds 3

Start-Process powershell -ArgumentList "-NoExit", "-File", ".\start_frontend.ps1" -WindowStyle Normal
Write-Host "Frontend started in a new window." -ForegroundColor Cyan

Write-Host "Both systems should now be running. Wait for Vite to log the localhost URL." -ForegroundColor Yellow
