@echo off
REM ============================================
REM  start_all.bat - One-click launcher for the
REM  Flask + Redis + WebSocket distributed demo
REM  Usage: double-click this file
REM ============================================

setlocal
set PYTHON=D:\python_demo\.venv\Scripts\python.exe
set APPDIR=D:\python_demo\project_src
set REDISDIR=D:\python_demo\Redis-x64-5.0.14.1

echo [1/4] Checking Redis (port 6379)...
netstat -ano | findstr /C:":6379" | findstr /C:"LISTENING" >nul
if %errorlevel%==0 (
    echo       Redis already running, skip.
) else (
    echo       Starting Redis...
    start "Redis-6379" cmd /k "cd /d %REDISDIR% && redis-server.exe redis.windows.conf"
    timeout /t 2 /nobreak >nul
)

echo [2/4] Starting http_server (port 8000, news data service)...
netstat -ano | findstr /C:":8000" | findstr /C:"LISTENING" >nul
if %errorlevel%==0 (
    echo       Port 8000 already in use, skip.
) else (
    start "http_server-8000" cmd /k "cd /d %APPDIR% && %PYTHON% http_server.py"
    timeout /t 2 /nobreak >nul
)

echo [3/4] Starting websocket_server (port 8888)...
netstat -ano | findstr /C:":8888" | findstr /C:"LISTENING" >nul
if %errorlevel%==0 (
    echo       Port 8888 already in use, skip.
) else (
    start "websocket-8888" cmd /k "cd /d %APPDIR% && %PYTHON% websocket_server.py"
    timeout /t 2 /nobreak >nul
)

echo [4/4] Starting Flask app (port 5000)...
netstat -ano | findstr /C:":5000 " | findstr /C:"LISTENING" >nul
if %errorlevel%==0 (
    echo       Port 5000 already in use, skip.
) else (
    start "flask-5000" cmd /k "cd /d %APPDIR% && %PYTHON% app.py"
    timeout /t 2 /nobreak >nul
)

echo.
echo ============================================
echo  All services launched. Browser:
echo  http://127.0.0.1:5000
echo  (news page needs http_server on 8000,
echo   chat page needs websocket on 8888)
echo ============================================
pause
