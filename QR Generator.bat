@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    py -m venv .venv || goto failed
)
".venv\Scripts\python.exe" -c "import qrcode, PIL" 2>nul || (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
)
start "" ".venv\Scripts\pythonw.exe" main.py
exit /b
:failed
pause
