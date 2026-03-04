@echo off
chcp 65001 >nul
echo Initializing database and menus...
pushd backend
python init_db.py
python init_menus.py
popd
echo Initialization completed.
pause
