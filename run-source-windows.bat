@echo off
setlocal enabledelayedexpansion

echo === Running LightCHAT from source (Windows) ===

REM Check if venv exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate

REM Install dependencies if needed
if not exist "venv\.installed" (
    echo Installing dependencies...
    pip install -r requirements.txt -q
    if exist "requirements_csm.txt" pip install -r requirements_csm.txt -q
    type nul > venv\.installed
)

REM Run the application
python src\main.py %*
