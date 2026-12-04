@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run setup_windows.bat first.& pause & exit /b 1)
start "ScoutIQ API" cmd /k ".venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
.venv\Scripts\python.exe wait_for_api.py
if errorlevel 1 (echo API did not start. Check the API window.& pause & exit /b 1)
.venv\Scripts\python.exe -m streamlit run frontend/app.py
pause
