@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 自动化测试看板服务（主动测试）
echo 正在启动可视化看板服务，浏览器将自动打开 ...
echo 服务地址：http://127.0.0.1:8900/
echo 停止服务：在本窗口按 Ctrl+C
echo.
python dashboard_server.py --open
pause
