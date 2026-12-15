@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在更新行情数据并生成简报...
python run_update.py
echo.
pause
