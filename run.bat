@echo off
echo ====================================
echo PDF Enhancer - Starting Application
echo ====================================
echo.

REM Check for local poppler installation
if exist "%~dp0poppler\Library\bin" (
    echo Found local Poppler installation
    set PATH=%~dp0poppler\Library\bin;%PATH%
    echo Poppler added to PATH
    echo.
)

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

echo.
echo Starting PDF Enhancer...
echo.

REM Run the application
.\venv\Scripts\python.exe pdf_enhancer.py

REM Deactivate on exit
deactivate

pause
