@echo off
title PDF Enhancer
cd /d "%~dp0"

echo ====================================
echo PDF Enhancer - Starting Application
echo ====================================
echo.

REM Check for local poppler installation
if exist "%~dp0poppler\Library\bin" (
    echo Found local Poppler installation
    set "PATH=%~dp0poppler\Library\bin;%PATH%"
    echo Poppler added to PATH
    echo.
)

REM Check if virtual environment exists
if not exist "%~dp0venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first
    echo.
    pause
    exit /b 1
)

echo Virtual environment found
echo.
echo Starting PDF Enhancer...
echo.

REM Run the application
"%~dp0venv\Scripts\python.exe" "%~dp0pdf_enhancer.py"

echo.
echo Application closed.
pause
