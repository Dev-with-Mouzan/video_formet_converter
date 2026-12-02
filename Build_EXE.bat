@echo off
REM Creates a single .exe (runs without Python). Run only once.
cd /d "%~dp0"
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name VideoConverter --add-binary "bin\ffmpeg.exe;bin" video_converter.py
echo.
echo Ready! Keep dist\VideoConverter.exe anywhere and create a Desktop shortcut.
pause
