@echo off
setlocal
cd /d "%~dp0" || exit /b 1
py -3.12-64 -m venv .venv || exit /b 1
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import tkinter,struct; assert struct.calcsize('P') == 8" || exit /b 1
"%PY%" -m pip install PyInstaller==6.14.2 || exit /b 1
"%PY%" -m unittest discover || exit /b 1
"%PY%" -m PyInstaller --clean --noconfirm --onefile --windowed --noupx --name X4_JCS_Converter_1.0.0 --add-data "*.png:." app.py || exit /b 1
certutil -hashfile dist\X4_JCS_Converter_1.0.0.exe SHA256
