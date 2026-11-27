@echo off
chcp 65001 >nul
title JanSetu Civic Portal - Server & Dashboard
color 0B

echo ======================================================================
echo    JanSetu (जनसेतु) — Rajasthan Unified Civic Operations Portal
echo ======================================================================
echo  [+] Initializing JanSetu REST API & Shaurya AI Engine...
echo  [+] Directory: C:\Users\Gaurav\OneDrive\Desktop\NSP\LNMIIT_GovtTech_Central
echo.

cd /d "C:\Users\Gaurav\OneDrive\Desktop\NSP\LNMIIT_GovtTech_Central"

:: Check Python Executable
set "PY_CMD=C:\Users\Gaurav\AppData\Local\Programs\Python\Python315\python.exe"
if not exist "%PY_CMD%" (
    set "PY_CMD=python"
)

echo  [+] Starting JanSetu Server on port 8000...
echo  [+] Opening browser at: http://localhost:8000
echo.
echo  Press Ctrl+C to stop the server at any time.
echo ======================================================================

:: Launch default web browser after 2-second background delay
start "" powershell -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://localhost:8000'"

:: Run Python server
"%PY_CMD%" server.py

pause
