@echo off
setlocal
title OMS Frontend
cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
)

echo.
echo Frontend: http://localhost:5173
echo Note: start the backend first (start-backend.bat).
echo.
call npm run dev
pause
