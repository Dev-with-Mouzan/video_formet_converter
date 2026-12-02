AL-HADI MOBILE - Video Converter
=================================

A simple, fast desktop video converter built with Python, tkinter, and ffmpeg.
Convert video/audio files between popular formats, reduce resolution and file size,
and extract audio - all from an easy-to-use graphical interface.

Features
--------
- Change video format: MP4, MKV, WebM, AVI, MOV, GIF
- Reduce resolution (downscale only - never upscale): 1080p / 720p / 480p / 360p / 240p / 144p
- Reduce file size via quality levels: High / Medium / Low / Very Low
- Selectable conversion speed: Fast / Medium / Slow
- Extract audio from video: MP3, M4A (AAC), WAV, OGG
- Batch convert multiple files at once
- Choose output folder or save next to the original file
- Progress bar and conversion log
- ffmpeg included (no separate installation required)

System Requirements
-------------------
- Windows 7 / 8 / 10 / 11
- Python 3.6+ (for running the .py script directly)
- ffmpeg (already included in the `bin` folder)

Quick Start
-----------
Option A - Run with Python (easiest)
1. Install Python from https://www.python.org/downloads/
   (Important: tick "Add Python to PATH" during installation)
2. Extract this folder to your Desktop or Documents
3. Double-click `Run_Video_Converter.bat` to launch the app

Option B - Create a desktop shortcut
1. Double-click `Create_Desktop_Icon.bat`
2. A shortcut named "Al-Hadi Mobile" will appear on your Desktop
3. Double-click the shortcut to run the app

Option C - Build a standalone .exe (no Python needed on other PCs)
1. Double-click `Build_EXE.bat` (runs once, takes 1-2 minutes)
2. The `.exe` will be created in the `dist` folder
3. Copy `dist\VideoConverter.exe` anywhere and create a shortcut

How to Use
----------
1. Click "Add files..." and select one or more video/audio files
2. Choose "Video → Video" or "Video → Audio (audio only)"
3. Pick your output format, resolution, quality, and conversion speed
4. Choose where to save (same folder as original, or custom folder)
5. Click "▶  Convert" to start
6. Watch progress in the bar and log below

Notes
-----
- ffmpeg.exe is already included in the `bin` folder - you do not need to install it separately.
- This software only reduces resolution and file size. It never increases quality beyond the source.
- Do not move or delete the folder after creating the desktop shortcut.

Support
-------
For issues or feature requests, contact the Al-Hadi Mobile team.
