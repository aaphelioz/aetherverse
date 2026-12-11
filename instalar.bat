@echo off
cd /d "%~dp0"
python -m venv .venv || goto erro
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt || goto erro
pushd frontend
call npm install || (popd & goto erro)
call npm run build || (popd & goto erro)
popd
if not exist .env .venv\Scripts\python.exe configurar.py || goto erro
echo Instalacao concluida. Execute iniciar.bat.
pause
exit /b 0
:erro
echo Falha na instalacao. Confira a mensagem acima.
pause
exit /b 1
