@echo off
cd /d "%~dp0"
if not exist .env (
  echo Copie .env.example a .env y configure MySQL y SECRET_KEY antes de continuar.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (pause & exit /b 1)
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
