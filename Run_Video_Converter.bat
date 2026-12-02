@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Install from https://www.python.org/downloads/
  echo (make sure to tick "Add Python to PATH" while installing)
  pause
  exit /b
)
start "" pythonw video_converter.py
