@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv
if errorlevel 1 py -3.13 -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pytest -q
if errorlevel 1 goto fail
echo Setup complete. Run start_windows.bat.
pause
exit /b 0
:fail
echo Setup failed. Read the error above. Install Python 3.12 or 3.13 if necessary.
pause
exit /b 1
