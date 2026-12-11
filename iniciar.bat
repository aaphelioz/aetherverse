@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe goto instalar
if not exist .env goto instalar
if not exist frontend\dist\index.html goto instalar
set "COOKIE_SECURE=0"
set "DATABASE_URL="
start "" "http://127.0.0.1:8004"
.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8004
pause
exit /b
:instalar
echo Execute instalar.bat primeiro.
pause
