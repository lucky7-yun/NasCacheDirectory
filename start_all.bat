@echo off
chcp 65001 >nul
echo ========================================
echo   RBAC Admin Startup Script
echo ========================================
echo.

echo [1/2] Starting backend service...
start "RBAC Backend" cmd /k "cd /d \"%~dp0backend\" && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 3 >nul

echo [2/2] Starting frontend service...
start "RBAC Frontend" cmd /k "cd /d \"%~dp0frontend\" && npm run dev"

timeout /t 2 >nul
start "" "http://localhost:5173"
timeout /t 1 >nul
start "" "http://127.0.0.1:8000/docs"

echo.
echo ========================================
echo   Startup completed!
echo ========================================
echo.
echo Backend URL: http://127.0.0.1:8000
echo Frontend URL: http://localhost:5173
echo API Docs:    http://127.0.0.1:8000/docs
echo.
echo Press any key to close this window (services keep running)
pause >nul
