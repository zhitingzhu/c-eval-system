@echo off
chcp 65001 >nul
title C-Eval System

echo.
echo =========================================
echo   C-Eval System Startup
echo =========================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found
    pause
    exit /b 1
)

:: Start backend
echo [1/2] Starting backend...
start "Backend" cmd /k "python d:\workplace\c-eval-system\backend\main.py"

:: Wait for backend
timeout /t 3 /nobreak >nul

:: Start frontend
echo [2/2] Starting frontend...
start "Frontend" cmd /k "cd /d d:\workplace\c-eval-system\frontend && npm run dev"

echo.
echo =========================================
echo   Services started!
echo   Frontend:  http://localhost:5173
echo   Backend:   http://localhost:8765
echo =========================================
echo.
echo   Account: admin / 123456
echo.
pause
