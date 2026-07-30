@echo off
cd /d "%~dp0"
python dna_reader.py
if errorlevel 1 (
    echo.
    echo Something went wrong. Make sure Python is installed and on your PATH.
)
pause
