@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在安装依赖（只需一次）...
python -m pip install -r requirements.txt
echo.
echo 安装结束
pause
