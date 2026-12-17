@echo off
setlocal
cd /d "%~dp0"
set "APP_PYTHON=python"
if exist ".venv\Scripts\python.exe" set "APP_PYTHON=.venv\Scripts\python.exe"
"%APP_PYTHON%" -c "import streamlit, librosa, scipy, numpy, soundfile" >nul 2>&1
if errorlevel 1 (
    echo Complete the Windows setup in README.md before starting the app.
    pause
    exit /b 1
)
set "STREAMLIT_BROWSER_GATHER_USAGE_STATS=false"
echo Keep this window open. Press Ctrl+C here to stop the app.
"%APP_PYTHON%" -m streamlit run app.py --server.address 127.0.0.1
if errorlevel 1 pause
