@echo off
chcp 65001 >nul
echo 正在停止服务...

taskkill /F /FI "WINDOWTITLE eq 后端服务*" 2>nul
taskkill /F /FI "WINDOWTITLE eq 前端服务*" 2>nul

echo 服务已停止
pause
