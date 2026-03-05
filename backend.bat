@echo off
echo ============================================
echo   HydroVision - Starting Flask Backend
echo ============================================

cd /d "%~dp0backend"

if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt --quiet

echo Starting Flask server on port 5000...
python app.py
pause
