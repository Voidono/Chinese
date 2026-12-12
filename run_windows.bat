@echo off
setlocal
cd /d "%~dp0"
title My Chinese Tutor - Local Server

echo ====================================================
echo   MY CHINESE TUTOR - WINDOWS STARTUP
echo ====================================================
echo.
echo Working folder: %CD%
echo.

if not exist "requirements.txt" (
  echo [ERROR] requirements.txt was not found.
  echo Please EXTRACT THE ENTIRE ZIP first. Do NOT run
  echo run_windows.bat directly from WinRAR or ZIP preview.
  goto fail
)
if not exist "app\main.py" (
  echo [ERROR] Application files are missing.
  echo Please extract the entire ZIP first.
  goto fail
)

set "PYTHON_CMD=py -3"
py -3 --version >nul 2>&1
if errorlevel 1 (
  set "PYTHON_CMD=python"
  python --version >nul 2>&1
  if errorlevel 1 (
    echo [ERROR] Python was not found.
    echo Install Python 3.10 or newer, then retry.
    echo https://www.python.org/downloads/
    goto fail
  )
)

echo [1/4] Checking Python...
%PYTHON_CMD% --version
if errorlevel 1 goto fail

echo.
echo [2/4] Preparing a local Python environment...
if not exist ".venv\Scripts\python.exe" (
  %PYTHON_CMD% -m venv .venv
  if errorlevel 1 (
    echo [ERROR] Could not create .venv environment.
    goto fail
  )
)
echo Environment ready.

echo.
echo [3/4] Installing required packages...
echo This may take a while the first time. Internet is required.
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo [ERROR] Package installation failed. Read the messages above.
  goto fail
)

if not exist ".env" copy /Y ".env.example" ".env" >nul

echo.
echo [4/4] Starting My Chinese Tutor...
echo.
echo Website: http://127.0.0.1:8000
echo Keep this window OPEN while using the app.
echo If the browser cannot connect, copy the ERROR text here.
echo ====================================================
echo.
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
if errorlevel 1 (
  echo.
  echo [ERROR] Web server stopped unexpectedly.
  echo Port 8000 may be in use; see error messages above.
  goto fail
)
echo.
echo Server stopped.
pause
exit /b 0

:fail
echo.
echo Startup was not completed. Take a screenshot of the
echo error above if you want help diagnosing it.
echo.
pause
exit /b 1
