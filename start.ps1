# PDF Enhancer Launcher
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "PDF Enhancer - Starting Application" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Add local Poppler to PATH if it exists
$popplerPath = Join-Path $PSScriptRoot "poppler\Library\bin"
if (Test-Path $popplerPath) {
    Write-Host "✓ Found local Poppler installation" -ForegroundColor Green
    $env:PATH = "$popplerPath;$env:PATH"
} else {
    Write-Host "⚠ Warning: Poppler not found in local folder" -ForegroundColor Yellow
    Write-Host "  Looking for system-wide installation..." -ForegroundColor Yellow
}

# Check if virtual environment exists
$venvPython = Join-Path $PSScriptRoot "venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "✗ ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "  Please run setup.bat first" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✓ Virtual environment found" -ForegroundColor Green
Write-Host ""
Write-Host "Starting PDF Enhancer..." -ForegroundColor Cyan
Write-Host ""

# Run the application
& $venvPython "pdf_enhancer.py"

Write-Host ""
Write-Host "Application closed." -ForegroundColor Cyan
Read-Host "Press Enter to exit"
