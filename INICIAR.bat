@echo off
cd /d %~dp0
where python >nul 2>nul || (echo Instale Python 3.11 ou 3.12 e marque Add to PATH. & pause & exit /b)
where ffmpeg >nul 2>nul || (echo Instale FFmpeg e adicione ao PATH. & pause & exit /b)
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if errorlevel 1 pause & if errorlevel 1 exit /b
start http://127.0.0.1:8000
python -m uvicorn app:app
pause
