@echo off
chcp 65001 >nul
echo ========================================
echo   RBAC Admin 系统启动脚本
echo ========================================
echo.

echo [1/2] 启动后端服务...
start "后端服务" cmd /k "cd /d \"%~dp0backend\" && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 3 >nul

echo [2/2] 启动前端服务...
start "前端服务" cmd /k "cd /d \"%~dp0frontend\" && npm run dev"

timeout /t 2 >nul
start "" "http://localhost:5173"
timeout /t 1 >nul
start "" "http://127.0.0.1:8000/docs"

echo.
echo ========================================
echo   启动完成！
echo ========================================
echo.
echo 后端地址: http://127.0.0.1:8000
echo 前端地址: http://localhost:5173
echo API文档: http://127.0.0.1:8000/docs
echo.
echo 按任意键关闭此窗口（服务会继续运行）
pause >nul
