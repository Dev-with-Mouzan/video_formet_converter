@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Install from https://www.python.org/downloads/
  echo (make sure to tick "Add Python to PATH" while installing)
  pause
  exit /b
)
for /f "delims=" %%i in ('where pythonw') do (set PYW=%%i& goto :found)
:found
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\Al-Hadi Mobile.lnk'); $s.TargetPath='%PYW%'; $s.Arguments='\"%~dp0video_converter.py\"'; $s.WorkingDirectory='%~dp0'; $s.Save()"
echo "Al-Hadi Mobile" icon created on Desktop. Now double-click to run.
echo Note: do not delete or move this folder.
pause
