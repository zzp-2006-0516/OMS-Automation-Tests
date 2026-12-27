@echo off
chcp 65001 >nul
title 商品订单管理系统 - 自动化测试
cd /d "%~dp0"

echo ============================================
echo   商品订单管理系统 - 自动化测试入口
echo ============================================
echo.
echo   [1] 单元测试（Service / DAO 业务规则）
echo   [2] 接口测试（FastAPI TestClient）
echo   [3] UI 自动化测试（Playwright端到端）
echo   [4] 全部测试（单元 + 接口，生成 HTML 报告）
echo   [0] 退出
echo.
set /p choice=请选择 [0-4]:

if "%choice%"=="1" goto unit
if "%choice%"=="2" goto api
if "%choice%"=="3" goto ui
if "%choice%"=="4" goto all
if "%choice%"=="0" goto end
echo 无效选择
goto end

:unit
echo.
echo >>> 运行单元测试...
python -m pytest tests/test_unit_services.py -v
goto pause

:api
echo.
echo >>> 运行接口测试...
python -m pytest tests/test_api.py -v
goto pause

:ui
echo.
echo >>> 运行 UI 自动化测试（将自动拉起前后端服务）...
echo     首次运行请先执行: playwright install chromium
echo     若下载缓慢/失败，可改用系统 Edge: set UI_CHANNEL=msedge
python -m pytest tests_ui -v
goto pause

:all
echo.
echo >>> 运行全部测试（单元 + 接口）并生成 HTML 报告...
if not exist reports mkdir reports
python -m pytest tests -v --html=reports/test-report.html --self-contained-html
echo.
echo 报告已生成: reports\test-report.html
goto pause

:pause
echo.
echo ============================================
pause
:end
