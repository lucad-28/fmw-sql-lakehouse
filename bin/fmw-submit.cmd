@echo off
rem El modo agente de VS Code no aplica terminal.integrated.env de .vscode/settings.json: valores por defecto aqui.
if not defined FMW_APP_ID set "FMW_APP_ID=6094209"
if not defined FMW_APP_KEY set "FMW_APP_KEY=%USERPROFILE%\.secrets\fmw\github-app.pem"
set "PY=%~dp0..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" "%~dp0..\tools\submit.py" %*
