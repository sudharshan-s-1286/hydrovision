@echo off
echo ============================================
echo   HydroVision - Starting Full System
echo ============================================
echo.
echo Launching backend server...
start "HydroVision Backend" cmd /k call "%~dp0backend.bat"

echo Launching frontend server...
start "HydroVision Frontend" cmd /k call "%~dp0frontend.bat"

echo.
echo Both servers are starting in separate windows.
echo Frontend: http://localhost:5173
echo Backend:  http://localhost:5000
echo.
