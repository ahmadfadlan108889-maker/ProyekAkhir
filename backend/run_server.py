import uvicorn
from main import app

if __name__ == "__main__":
    print("==================================================")
    print("   Server Asisten Literasi Jurnal Akademik AKTIF  ")
    print("==================================================")
    print("Biarkan jendela ini tetap terbuka selama memakai ekstensi.")
    print("Tutup jendela ini jika sudah selesai.")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")