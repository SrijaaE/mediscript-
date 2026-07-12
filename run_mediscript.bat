@echo off
title MediScript AI Launcher
echo =========================================
echo       Starting MediScript AI
echo =========================================

:: Get the absolute path of the directory containing this batch file
set "ROOT_DIR=%~dp0"

:: --- 1. BACKEND SETUP ---
echo.
echo [1/2] Initializing FastAPI Backend...
cd /d "%ROOT_DIR%backend"

if not exist venv (
    echo Virtual environment not found. Creating 'venv'...
    python -m venv venv
)

echo Activating venv and ensuring requirements are installed...
call venv\Scripts\activate.bat
pip install -r requirements.txt

:: Start the backend in a new command window
echo Starting Uvicorn Server...
start "MediScript Backend (FastAPI)" cmd /k "cd /d ""%ROOT_DIR%backend"" && call venv\Scripts\activate.bat && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

:: --- 2. FRONTEND SETUP ---
echo.
echo [2/2] Initializing React Frontend...
cd /d "%ROOT_DIR%frontend"

if not exist node_modules (
    echo node_modules not found. Running npm install...
    call npm install
) else (
    echo node_modules found.
)

:: Start the frontend in a new command window
echo Starting Vite Server...
start "MediScript Frontend (React)" cmd /k "cd /d ""%ROOT_DIR%frontend"" && npm run dev"

echo.
echo =========================================
echo Both servers are launching in separate windows!
echo - Backend API: http://localhost:8000/docs
echo - Frontend UI: See the Vite terminal for the localhost URL
echo =========================================
echo You can close this launcher window now.
pause
