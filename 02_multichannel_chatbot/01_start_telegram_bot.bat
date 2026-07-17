@echo off
cd /d %~dp0..
if not exist .venv\Scripts\activate.bat (
  echo Virtuelle Umgebung nicht gefunden: .venv
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
if "%OPENWEATHER_API_KEY%"=="" (
  set /p OPENWEATHER_API_KEY=Bitte OPENWEATHER_API_KEY eingeben: 
)
if "%TELEGRAM_BOT_TOKEN%"=="" (
  set /p TELEGRAM_BOT_TOKEN=Bitte TELEGRAM_BOT_TOKEN eingeben: 
)

cd /d %~dp0
python telegram_bot.py
pause
