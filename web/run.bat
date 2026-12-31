@echo off
setlocal
set "PY=%USERPROFILE%\.local\bin\python3.14.exe"
if not exist "%PY%" set "PY=python"
"%PY%" "%~dp0app.py" --host 127.0.0.1 --port 8000
pause
