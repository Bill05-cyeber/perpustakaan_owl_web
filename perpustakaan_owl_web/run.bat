@echo off
cd /d "%~dp0"
if not exist .venv (
    echo Membuat virtual environment...
    py -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Menjalankan Website Perpustakaan Semantik...
python app.py
pause
