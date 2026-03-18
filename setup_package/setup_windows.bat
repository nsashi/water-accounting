@echo off
REM Water Accounting Tools - Windows Setup Script
REM Run this script in Command Prompt or PowerShell

echo ============================================================
echo Water Accounting Tools - Windows Setup
echo ============================================================

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.9+ first.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo.
echo Python found. Starting setup...
echo.

REM Run the setup script
python setup_water_accounting.py

echo.
echo ============================================================
echo Setup complete!
echo.
echo Next steps:
echo 1. Edit config\accounts.yml with your credentials
echo 2. Run: jupyter lab Water_Accounting_Interface.ipynb
echo ============================================================
pause
