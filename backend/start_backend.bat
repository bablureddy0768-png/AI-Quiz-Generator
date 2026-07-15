@echo off
title AI Quiz Generator - Backend
cd /d "%~dp0"

echo ============================================
echo   AI Quiz Generator Backend Starting...
echo ============================================
echo.

REM Try virtual environment first, fall back to global Python
if exist venv\Scripts\activate (
    echo [INFO] Using virtual environment...
    call venv\Scripts\activate
) else (
    echo [INFO] No virtual environment found, using global Python...
)

REM Check if uvicorn is installed
python -m uvicorn --version >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing required packages...
    pip install -r requirements.txt
    echo.
)

echo [INFO] Starting server at http://127.0.0.1:8000
echo [INFO] Press CTRL+C to stop the server.
echo.
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause
