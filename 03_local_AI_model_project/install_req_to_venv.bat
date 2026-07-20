@echo off
cd /d %~dp0

echo Installing requirements into .venv...
call ..\.venv\Scripts\activate.bat

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo Requirements installed successfully.
pause