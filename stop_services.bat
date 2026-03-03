@echo off
chcp 65001 >nul
echo Stopping services...

taskkill /F /FI "WINDOWTITLE eq RBAC Backend*" 2>nul
taskkill /F /FI "WINDOWTITLE eq RBAC Frontend*" 2>nul

echo Services stopped.
pause
