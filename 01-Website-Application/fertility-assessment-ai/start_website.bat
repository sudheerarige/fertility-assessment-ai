@echo off
title Fertility Assessment AI — Single-Link Launcher
set ROOT=%~dp0

echo ==================================================
echo   Fertility Assessment AI - One-Click Launcher
echo ==================================================

if not exist "%ROOT%frontend\dist\index.html" (
    echo [1/2] Building production frontend (first-time setup)...
    cd /d "%ROOT%frontend"
    if not exist "node_modules" (
        call npm install
        if errorlevel 1 (
            echo ERROR: npm install failed. Make sure Node.js is installed.
            pause
            exit /b 1
        )
    )
    call npm run build
    if errorlevel 1 (
        echo ERROR: Frontend build failed.
        pause
        exit /b 1
    )
) else (
    echo [1/2] Frontend production build found. Skipping rebuild.
)

echo [2/2] Starting unified server at http://localhost:8000 ...
start "" http://localhost:8000
cd /d "%ROOT%backend"
python flask_app.py
pause
