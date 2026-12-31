@echo off
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if exist "%PY%" goto install
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto install
py -3 -m venv .venv || python -m venv .venv
if not exist "%PY%" (echo Khong tim thay Python. Hay cai Python 3.12 tu python.org & pause & exit /b 1)
:install
"%PY%" -m pip install -q -r requirements.txt || (pause & exit /b 1)
"%PY%" memo.py || pause
