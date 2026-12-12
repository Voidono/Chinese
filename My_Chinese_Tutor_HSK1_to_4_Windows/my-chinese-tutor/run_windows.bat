@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title My Chinese Tutor - Local Server

echo ====================================================
echo   MY CHINESE TUTOR - WINDOWS STARTUP
echo ====================================================
echo.
echo Working folder: !CD!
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

echo [1/4] Checking Python (preferring Python 3.12 if installed)...
set "PYTHON_CMD="
for %%V in (3.12 3.13 3.14 3.11 3.10) do (
  if not defined PYTHON_CMD (
    py -%%V --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=py -%%V"
  )
)
if not defined PYTHON_CMD (
  py -3 --version >nul 2>&1
  if not errorlevel 1 set "PYTHON_CMD=py -3"
)
if not defined PYTHON_CMD (
  python --version >nul 2>&1
  if not errorlevel 1 set "PYTHON_CMD=python"
)
if not defined PYTHON_CMD (
  echo [ERROR] Python was not found.
  echo Install Python 3.10 - 3.12 ^(recommended 3.12^), then retry.
  echo https://www.python.org/downloads/
  goto fail
)
%PYTHON_CMD% --version
if errorlevel 1 goto fail

echo.
echo [2/4] Preparing local Python environment...
set "VENV_DIR=.venv"
set "VENV_PY=.venv\Scripts\python.exe"
set "LOCAL_VENV_OK=0"

if exist "!VENV_PY!" (
  "!VENV_PY!" -c "import pip._vendor.urllib3.util, fastapi, uvicorn, python_multipart, argon2, itsdangerous, fitz, docx, pptx, PIL, pytesseract, openai, google.genai, dotenv, pydantic" >nul 2>&1
  if not errorlevel 1 set "LOCAL_VENV_OK=1"
)

if "!LOCAL_VENV_OK!"=="1" goto venv_ready

%PYTHON_CMD% -c "import os, sys; sys.exit(0 if len(os.getcwd()) <= 105 else 1)" >nul 2>&1
if errorlevel 1 (
  echo [INFO] Folder path is long ^(^>105 chars^). Using short venv path to avoid Windows MAX_PATH errors.
  set "VENV_DIR=%LOCALAPPDATA%\MyChineseTutorVenv"
  set "VENV_PY=!VENV_DIR!\Scripts\python.exe"
)

if exist "!VENV_PY!" (
  "!VENV_PY!" -c "import pip._vendor.urllib3.util" >nul 2>&1
  if errorlevel 1 (
    echo [INFO] Repairing pip inside virtual environment...
    "!VENV_PY!" -m ensurepip --upgrade >nul 2>&1
    "!VENV_PY!" -c "import pip._vendor.urllib3.util" >nul 2>&1
    if errorlevel 1 (
      echo [INFO] Recreating broken virtual environment at !VENV_DIR!...
      rmdir /s /q "!VENV_DIR!" >nul 2>&1
    )
  )
)

if not exist "!VENV_PY!" (
  %PYTHON_CMD% -m venv "!VENV_DIR!"
  if errorlevel 1 (
    echo [ERROR] Could not create Python virtual environment at !VENV_DIR!.
    goto fail
  )
)

"!VENV_PY!" -c "import pip._vendor.urllib3.util" >nul 2>&1
if errorlevel 1 (
  "!VENV_PY!" -m ensurepip --upgrade
  if errorlevel 1 goto fail
)

:venv_ready
echo Environment ready: !VENV_DIR!

echo.
echo [3/4] Checking required packages...
"!VENV_PY!" -c "import fastapi, uvicorn, python_multipart, argon2, itsdangerous, fitz, docx, pptx, PIL, pytesseract, openai, google.genai, dotenv, pydantic" >nul 2>&1
if errorlevel 1 (
  echo Installing required packages... This may take a while the first time.
  "!VENV_PY!" -m pip install --disable-pip-version-check -r requirements.txt
  if errorlevel 1 (
    echo [ERROR] Package installation failed. Read the messages above.
    goto fail
  )
) else (
  echo All required packages are already installed.
)

if not exist ".env" copy /Y ".env.example" ".env" >nul

if /I "%~1"=="--check-only" (
  echo [CHECK] Environment and dependencies verified cleanly.
  exit /b 0
)

echo.
echo [4/4] Starting My Chinese Tutor...
echo.
echo Website: http://127.0.0.1:8000
echo Keep this window OPEN while using the app.
echo If the browser cannot connect, copy the ERROR text here.
echo ====================================================
echo.
"!VENV_PY!" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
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
