@echo off
chcp 65001 >nul
REM 启动后端（从工作区根目录运行）
cd /d "%~dp0\backend"
if exist "%~dp0\.venv\Scripts\python.exe" (
    "%~dp0\.venv\Scripts\python.exe" run_dev.py
) else (
    python run_dev.py
)
