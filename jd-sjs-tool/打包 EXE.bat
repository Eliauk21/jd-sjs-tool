@echo off
echo Building EXE...
"C:\ProgramData\miniconda3\python.exe" -m PyInstaller --onefile --windowed --name "JDShopTool" main.py
echo Done! EXE is in dist folder.
pause
