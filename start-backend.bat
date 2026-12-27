@echo off
setlocal
title OMS Backend
cd /d "%~dp0backend"

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] python not found. Install Python 3.10+ and add it to PATH.
    pause
    exit /b 1
)

echo Checking backend dependencies...
python -c "import fastapi, uvicorn, sqlalchemy, jose, bcrypt" >nul 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    python -m pip install -r requirements.txt
)

if not exist "oms.db" (
    echo Initializing database and seed data...
    python init_db.py
    python seed.py
)

echo.
echo Backend: http://localhost:8000
echo Docs   : http://localhost:8000/docs
echo Press Ctrl+C to stop.
echo.
python main.py
pause
