#!/usr/bin/env bash
set -e

echo "==================================================="
echo "  Menyiapkan Backend Asisten Literasi Jurnal"
echo "==================================================="

cd "$(dirname "$0")/backend"

if [ ! -d "venv" ]; then
    echo "[1/3] Membuat virtual environment..."
    python3 -m venv venv
fi

echo "[2/3] Mengaktifkan venv dan memeriksa dependensi..."
source venv/bin/activate
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt --quiet
else
    pip install fastapi uvicorn deep-translator requests fpdf2 --quiet
fi

echo "[3/3] Menjalankan server FastAPI di http://127.0.0.1:8000"
echo "Tekan Ctrl+C untuk menghentikan server."
python3 -m uvicorn main:app --reload
