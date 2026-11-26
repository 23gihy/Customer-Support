@echo off
cd /d "%USERPROFILE%\LevelUpAI"
call ".venv\Scripts\activate.bat"
python app.py
if errorlevel 1 pause
