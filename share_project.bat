@echo off
setlocal

echo ===================================================
echo      AI Quiz Generator - Share Project Tool
echo ===================================================
echo.

:: Check for ngrok
where ngrok >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] ngrok is not found in your PATH.
    echo.
    echo Please install ngrok to share your project:
    echo 1. Go to https://ngrok.com/download
    echo 2. Download and install ngrok.
    echo 3. Sign up for a free account to get your Authtoken.
    echo 4. Run: ngrok config add-authtoken YOUR_TOKEN
    echo.
    echo Alternatively, if you have Winget installed:
    echo winget install ngrok.ngrok
    echo.
    pause
    exit /b
)

echo [1/3] Starting Backend Server...
start "AI Quiz Backend" cmd /k "cd backend && call venv\Scripts\activate && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo [2/3] Starting Frontend Server...
start "AI Quiz Frontend" cmd /k "cd frontend && python -m http.server 8080"

echo [3/3] Setting up ngrok tunnels...
echo.
echo ===================================================
echo                 INSTRUCTIONS
echo ===================================================
echo.
echo 1. The BACKEND is running on port 8000.
echo 2. The FRONTEND is running on port 8080.
echo.
echo To share your project, you need to expose BOTH ports.
echo.
echo If you have a free ngrok account, you might need to run two separate ngrok windows manually (or use a configuration file).
echo.
echo == OPTION A: Run manually (Open 2 new CMD windows) ==
echo Window 1: ngrok http 8000
echo Window 2: ngrok http 8080
echo.
echo == OPTION B: Use the configuration file helper below ==
echo.

set /p run_ngrok="Do you want to try starting ngrok for port 8000 now? (Y/N): "
if /i "%run_ngrok%"=="Y" (
    start "Ngrok Backend" cmd /k "ngrok http 8000"
    echo.
    echo Now, open another terminal and run: ngrok http 8080
    echo.
    echo AFTER NGROK STARTS:
    echo 1. Copy the 'Forwarding' URL for port 8000 (e.g., https://abc-123.ngrok-free.app)
    echo 2. Copy the 'Forwarding' URL for port 8080 (e.g., https://xyz-789.ngrok-free.app)
    echo 3. Send your friend the FRONTEND URL with the API parameter:
    echo.
    echo    YOUR_FRONTEND_URL/index.html?api=YOUR_BACKEND_URL
    echo.
    echo Example:
    echo https://xyz-789.ngrok-free.app/index.html?api=https://abc-123.ngrok-free.app
    echo.
)

pause
