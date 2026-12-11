@echo off
cd /d "%~dp0frontend"
call npm install
if errorlevel 1 goto fail
call npm run build
if errorlevel 1 goto fail
echo Aether v0.4 compilado. Execute iniciar.bat.
pause
exit /b 0
:fail
echo Falha na compilacao.
pause
exit /b 1
