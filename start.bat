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
if errorlevel 1 (
    echo Database migration failed. The application was not started.
    pause
    exit /b 1
)
python -m flask --app run.py seed-default-categories
if errorlevel 1 (
    echo Category initialization failed. The application was not started.
    pause
    exit /b 1
)
python run.py
pause