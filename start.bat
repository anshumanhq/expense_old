@echo off
if not exist venv\Scripts\activate.bat (
    echo Virtual environment missing. Please run setup.bat first.
    pause
    exit /b 1
)
call venv\Scripts\activate.bat
if not exist instance (
    mkdir instance
)
python -m flask --app run.py db upgrade
python run.py
pause