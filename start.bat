@echo off
setlocal
title OMS Launcher
cd /d "%~dp0"

echo ============================================
echo   OMS - One Click Launcher
echo ============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] python not found. Install Python 3.10+ and add it to PATH.
    pause
    exit /b 1
)

echo [1/5] Check backend dependencies...
cd /d "%~dp0backend"
python -c "import fastapi, uvicorn, sqlalchemy, jose, bcrypt" >nul 2>nul
if errorlevel 1 (
    echo Installing backend dependencies...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install backend dependencies.
        pause
        exit /b 1
    )
)

echo [2/5] Init database...
if not exist "oms.db" (
    python init_db.py
    python seed.py
)

echo [3/5] Start backend...
start "OMS-Backend" /D "%~dp0backend" cmd /k python main.py

echo [4/5] Waiting for backend...
timeout /t 6 /nobreak >nul

echo [5/5] Start frontend...
cd /d "%~dp0frontend"
if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
    if errorlevel 1 (
        echo [ERROR] Failed to install frontend dependencies.
        pause
        exit /b 1
    )
)
start "OMS-Frontend" /D "%~dp0frontend" cmd /k npm run dev

echo.
echo Done.
echo   Frontend: http://localhost:5173
echo   Backend : http://localhost:8000/docs
echo If login shows backend unreachable, check the OMS-Backend window.
echo.
pause
