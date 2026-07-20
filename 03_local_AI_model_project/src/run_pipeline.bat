@echo off
cd /d %~dp0
call ..\..\.venv\Scripts\activate.bat
python 00_main.py
pause