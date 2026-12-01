@echo off
cd /d "%~dp0personal_portfolio"
echo Loke iha browser: http://127.0.0.1:8000/
"%~dp0envi\Scripts\python.exe" manage.py runserver
pause
