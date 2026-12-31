@echo off
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (echo Hay chay run.bat truoc. & pause & exit /b 1)
if not exist engine\Release\whisper-server.exe if not exist engine\whisper-server.exe (echo Thieu whisper-server.exe trong engine & pause & exit /b 1)
if not exist models\*.onnx (echo Thieu model giong trong models. Hay tao thu mot bien ban truoc. & pause & exit /b 1)
"%PY%" -m pip install -q -r requirements.txt pyinstaller || (pause & exit /b 1)
"%PY%" -m PyInstaller memo.spec --noconfirm || (pause & exit /b 1)
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (echo Chua cai Inno Setup 6: https://jrsoftware.org/isdl.php & pause & exit /b 1)
"%ISCC%" memo.iss || (pause & exit /b 1)
certutil -hashfile installer\Memo_Setup.exe SHA256
echo Xong: installer\Memo_Setup.exe
pause
