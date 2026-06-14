@echo off
title MELOTONIS CLICKER
color 0A

cd /d C:\Users\Admin\Desktop\clicker_new

echo ================================================
echo    MELOTONIS CLICKER - START
echo ================================================
echo.

echo [1/4] Starting Flask API server (port 5001)...
start "API_SERVER" cmd /k "cd /d C:\Users\Admin\Desktop\clicker_new && python server.py"
timeout /t 3 /nobreak > nul

echo [2/4] Starting Web server (port 8000)...
start "WEB_SERVER" cmd /k "cd /d C:\Users\Admin\Desktop\clicker_new && python -m http.server 8000"
timeout /t 2 /nobreak > nul

echo [3/4] Starting tunnel (port 8000)...
start "TUNNEL" cmd /k "cd /d C:\Users\Admin\Desktop\clicker_new && lt --port 8000"

echo.
echo ================================================
echo    WAITING FOR TUNNEL...
echo ================================================
echo.
echo 1. Look at the "TUNNEL" window
echo 2. Copy the URL (looks like: https://something.loca.lt)
echo 3. Paste it here and press Enter
echo.
set /p TUNNEL_URL="Enter tunnel URL: "

if "%TUNNEL_URL%"=="" (
    echo [ERROR] No URL entered!
    pause
    exit /b
)

echo.
echo [OK] Tunnel URL: %TUNNEL_URL%
echo.

echo [4/4] Updating GAME_URL in webapp_bot.py...
powershell -Command "(Get-Content webapp_bot.py) -replace 'GAME_URL = \".*\"', 'GAME_URL = \"%TUNNEL_URL%\"' | Set-Content webapp_bot.py"

echo [OK] GAME_URL updated!
echo.

echo Starting Telegram bot...
start "BOT" cmd /k "cd /d C:\Users\Admin\Desktop\clicker_new && python webapp_bot.py"

echo.
echo ================================================
echo    ALL SYSTEMS STARTED!
echo ================================================
echo.
echo Game URL: %TUNNEL_URL%
echo.
echo Send /start to @melotonisbot in Telegram
echo.
pause