@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -W ignore app.py
pause
