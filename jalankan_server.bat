@echo off
title Server Asisten Literasi Jurnal Akademik
echo ===================================================
echo   Menyiapkan Backend Asisten Literasi Jurnal
echo ===================================================

cd /d "%~dp0backend"

if not exist "venv" (
    echo [1/3] Membuat virtual environment...
    python -m venv venv
)

echo [2/3] Mengaktifkan venv dan memeriksa dependensi...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet

echo [3/3] Menjalankan server FastAPI di http://127.0.0.1:8000
echo Tekan Ctrl+C untuk menghentikan server.
python -m uvicorn main:app --reload
pause
