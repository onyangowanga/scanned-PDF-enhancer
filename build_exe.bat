@echo off
title PDF Enhancer - Build Executable
cd /d "%~dp0"

echo ====================================
echo PDF Enhancer - Building Windows App
echo ====================================
echo.

REM Check if virtual environment exists
if not exist "%~dp0venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first
    echo.
    pause
    exit /b 1
)

echo Activating virtual environment...
echo.

REM Clean previous builds
if exist "build" (
    echo Cleaning previous build...
    rmdir /s /q "build"
)

if exist "dist" (
    echo Cleaning previous dist...
    rmdir /s /q "dist"
)

echo.
echo Building executable with PyInstaller...
echo This may take several minutes...
echo.

REM Build the executable
"%~dp0venv\Scripts\pyinstaller.exe" --clean --onefile --windowed --name "PDF_Enhancer" --add-data "poppler;poppler" pdf_enhancer.py

echo.
echo Checking build results...
timeout /t 2 /nobreak >nul

if exist "%~dp0dist\PDF_Enhancer.exe" (
    echo.
    echo ====================================
    echo BUILD SUCCESSFUL!
    echo ====================================
    echo.
    echo Your executable is located at:
    echo %~dp0dist\PDF_Enhancer.exe
    echo.
    echo You can now:
    echo 1. Run dist\PDF_Enhancer.exe directly
    echo 2. Copy it to any folder you want
    echo 3. Share it with others (they don't need Python installed!)
    echo.
    echo NOTE: Poppler files are included in the executable
    echo NOTE: For OCR, users need to install Tesseract-OCR separately
    echo.
) else (
    echo.
    echo ====================================
    echo BUILD FAILED!
    echo ====================================
    echo Please check the errors above.
    echo.
)

pause
