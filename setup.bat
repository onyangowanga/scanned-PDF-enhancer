@echo off
echo ====================================
echo PDF Enhancer - Setup Script
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python found!
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing required packages...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo IMPORTANT: You also need to install Poppler for PDF processing.
echo.
echo Download Poppler for Windows from:
echo https://github.com/oschwartz10612/poppler-windows/releases/
echo.
echo Extract it and add the 'bin' folder to your system PATH, or
echo place the poppler files in: C:\Program Files\poppler\bin
echo.
echo After installing Poppler, run: run.bat
echo.
pause
