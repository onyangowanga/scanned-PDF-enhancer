@echo off
echo ====================================
echo Poppler Installation Helper
echo ====================================
echo.
echo Poppler is required for PDF processing.
echo.
echo OPTION 1: Download and Install Manually (Recommended)
echo ========================================================
echo 1. Download from: https://github.com/oschwartz10612/poppler-windows/releases/
echo 2. Download the latest Release-XX.XX.X-0.zip file
echo 3. Extract the ZIP file
echo 4. Move the extracted folder to: C:\poppler
echo 5. Add to PATH: C:\poppler\Library\bin
echo.
echo OPTION 2: Quick Local Setup (Easier)
echo ========================================================
echo We can place poppler files in the project folder
echo.
pause
echo.
echo Opening download page in your browser...
start https://github.com/oschwartz10612/poppler-windows/releases/latest
echo.
echo After downloading:
echo 1. Extract the ZIP file
echo 2. Copy the entire extracted folder here: %~dp0poppler
echo 3. Run this script again to verify
echo.
echo Checking if Poppler is already available...
echo.

REM Check if poppler is in PATH
where pdfinfo >nul 2>&1
if %errorlevel% equ 0 (
    echo [SUCCESS] Poppler is installed and in PATH!
    pdfinfo -v
    pause
    exit /b 0
)

REM Check if poppler is in local folder
if exist "%~dp0poppler\Library\bin\pdfinfo.exe" (
    echo [FOUND] Poppler found in local folder!
    echo Adding to current session PATH...
    set PATH=%~dp0poppler\Library\bin;%PATH%
    echo.
    echo Poppler version:
    "%~dp0poppler\Library\bin\pdfinfo.exe" -v
    echo.
    echo NOTE: Poppler is available for this session only.
    echo To make it permanent, add this to your system PATH:
    echo %~dp0poppler\Library\bin
    pause
    exit /b 0
)

echo.
echo [NOT FOUND] Poppler is not installed yet.
echo Please follow the instructions above.
echo.
pause
