@echo off
chcp 65001 >nul
setlocal
title 另一台电脑访问本系统 - 地址与启动向导
cd /d "%~dp0"

echo ============================================================
echo    商品订单管理系统 - 局域网访问向导
echo ============================================================
echo.

echo [1/3] 检测本机局域网地址 ...
python -c "
import socket
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
try:
    s.connect(('8.8.8.8',80)); ip=s.getsockname()[0]
except Exception:
    ip='127.0.0.1'
finally:
    s.close()
print(ip)
" > "%TEMP%\oms_lan_ip.txt"
set /p LANIP=<%TEMP%\oms_lan_ip.txt

echo   本机局域网 IP: %LANIP%
echo.

echo [2/3] 检查前后端服务是否运行 ...
python -c "import socket,sys; s=socket.socket(); s.settimeout(1); r=s.connect_ex(('127.0.0.1',5173)); s.close(); sys.exit(0 if r==0 else 1)"
if errorlevel 1 (
    echo   前端未启动，正在启动 ...
    start "OMS-Frontend" /D "%~dp0frontend" cmd /k npm run dev
) else (
    echo   前端已运行。
)
python -c "import socket,sys; s=socket.socket(); s.settimeout(1); r=s.connect_ex(('127.0.0.1',8000)); s.close(); sys.exit(0 if r==0 else 1)"
if errorlevel 1 (
    echo   后端未启动，正在启动 ...
    start "OMS-Backend" /D "%~dp0backend" cmd /k python main.py
) else (
    echo   后端已运行。
)
echo   等待服务就绪 ...
timeout /t 6 /nobreak >nul

echo.
echo [3/3] 访问地址（在另一台电脑的浏览器输入）:
echo.
echo   ★ 系统主页:  http://%LANIP%:5173
echo     后端文档:  http://%LANIP%:8000/docs
echo     接口地址:  http://%LANIP%:8000/api
echo.
echo ------------------------------------------------------------
echo 必要条件:
echo   1. 两台电脑连同一个路由器 / WiFi（同一局域网）
echo   2. 本机这个窗口和前后端窗口不要关闭
echo   3. 若打不开，检查本机防火墙是否放行 5173 / 8000 端口
echo ------------------------------------------------------------
echo.
set /p OPEN=是否在本机浏览器先打开系统首页测试？(y/n):
if /i "%OPEN%"=="y" start "" http://%LANIP%:5173
echo.
pause
