@echo off
title JD Shop Tool
echo Starting JD Shop Tool...
"C:\ProgramData\miniconda3\python.exe" main.py
if errorlevel 1 (
    echo.
    echo Failed to start. Press any key to exit...
    pause
)
