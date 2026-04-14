@echo off
cd /d "%~dp0"
echo Running with console so errors are visible.
echo.
python ai_status_hud.py
echo.
echo ======================================
echo Exit code: %ERRORLEVEL%
pause
