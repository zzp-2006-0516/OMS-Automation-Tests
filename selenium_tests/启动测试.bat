@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Selenium+PO 自动化测试控制台

:menu
cls
echo ============================================================
echo        Selenium + PO 自动化测试控制台
echo ============================================================
echo   [1] 登录模块
echo   [2] 注册模块
echo   [3] 商品浏览模块
echo   [4] 购物车与下单模块
echo   [5] 后台商品管理模块
echo   [6] 后台订单管理模块
echo   [A] 运行全部模块
echo   [R] 生成/打开可视化报告
echo   [V] 打开可视化看板（带主动测试按钮）
echo   [Q] 退出
echo ------------------------------------------------------------
echo   提示：可输入多个数字如 "1 3 5" 同时启动多个模块
echo ============================================================
set /p choice=请选择: 

if "%choice%"=="1" python run.py 1 & goto :done
if "%choice%"=="2" python run.py 2 & goto :done
if "%choice%"=="3" python run.py 3 & goto :done
if "%choice%"=="4" python run.py 4 & goto :done
if "%choice%"=="5" python run.py 5 & goto :done
if "%choice%"=="6" python run.py 6 & goto :done
if /i "%choice%"=="A" python run.py all --report & goto done
if /i "%choice%"=="R" python run.py report & goto done
if /i "%choice%"=="V" python run.py serve & goto done
if /i "%choice%"=="Q" exit
python run.py %choice%

:done
echo.
pause
goto :eof
