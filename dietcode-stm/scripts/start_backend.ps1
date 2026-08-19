# start_backend.ps1
# Start the DietCode STM FastAPI backend
$ErrorActionPreference = "Stop"

Write-Host "Starting DietCode STM Backend..." -ForegroundColor Cyan

# Check for virtual environment
if (-Not (Test-Path "..\venv\Scripts\activate.ps1")) {
    Write-Host "Virtual environment not found at ..\venv. Please create one and install requirements." -ForegroundColor Red
    Exit 1
}

# Set PYTHONPATH and activate
$env:PYTHONPATH = (Resolve-Path "..").Path
& "..\venv\Scripts\Activate.ps1"

# Run Uvicorn
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
