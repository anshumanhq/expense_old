@echo off
echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo ========================================
echo  Setup complete!
echo  1) Edit .env to add your OPENROUTER_API_KEY (optional).
echo  2) Run start.bat to launch the app.
echo ========================================
pause