# verify.ps1
# Verify the backend tests and frontend build for DietCode STM
$ErrorActionPreference = "Stop"

Write-Host "Verifying DietCode STM..." -ForegroundColor Cyan

# 1. Check Configuration
Write-Host "Checking basic configuration..."
if (-Not (Test-Path "..\.env")) {
    Write-Host "Warning: .env file not found. Falling back to .env.example defaults (DEMO mode)." -ForegroundColor Yellow
}

# 2. Run Backend Tests
Write-Host "Running Backend Tests..." -ForegroundColor Cyan
$env:PYTHONPATH = (Resolve-Path "..").Path
& "..\venv\Scripts\Activate.ps1"

# Run tests
pytest ..\backend\tests ..\spark\tests ..\ml\tests ..\simulation\tests
if ($LASTEXITCODE -ne 0) {
    Write-Host "Backend tests failed!" -ForegroundColor Red
    Exit 1
}
Write-Host "Backend tests passed." -ForegroundColor Green

# 3. Build Frontend
Write-Host "Building Frontend..." -ForegroundColor Cyan
Push-Location "..\frontend"
npm run build
if ($LASTEXITCODE -ne 0) {
    Write-Host "Frontend build failed!" -ForegroundColor Red
    Pop-Location
    Exit 1
}
Pop-Location
Write-Host "Frontend build passed." -ForegroundColor Green

Write-Host "All verifications passed. System is ready for DEMO." -ForegroundColor Green
