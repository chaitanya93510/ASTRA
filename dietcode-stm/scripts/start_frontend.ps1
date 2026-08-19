# start_frontend.ps1
# Start the DietCode STM React Frontend
$ErrorActionPreference = "Stop"

Write-Host "Starting DietCode STM Frontend..." -ForegroundColor Cyan

Set-Location "..\frontend"
npm run dev
