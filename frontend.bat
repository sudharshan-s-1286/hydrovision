@echo off
echo ============================================
echo   HydroVision - Starting React Frontend
echo ============================================

cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
)

echo Starting development server...
call npm run dev
pause
