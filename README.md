# Asisten Literasi Jurnal Akademik

Ekstensi Google Chrome (Manifest V3) yang terintegrasi dengan backend lokal **Python FastAPI** untuk membantu mahasiswa dan peneliti membaca jurnal akademik lintas bahasa. Cukup blok 1 kata pada halaman web atau dokumen PDF, klik kanan, dan dapatkan arti kata, terjemahan, fonetik, pelafalan audio, serta fitur penyimpanan glosarium pribadi yang dapat diekspor ke PDF.


## Fitur Utama

1. **Kamus & Terjemahan 1 Kata Instan (`Side Panel`):**
   - Blok tepat 1 kata di jurnal web atau file `.pdf` lokal, lalu klik kanan → **Lihat Definisi Kata "..."**.
   - Menampilkan kata asli, transkripsi fonetik, terjemahan multi-bahasa (Inggris, Indonesia, Jepang, Mandarin, Korea, Jerman, Prancis, dll.), kelas kata (*part of speech*), dan daftar definisi akademik bernomor dengan tampilan **kuning–putih minimalis**.
2. **Pelafalan Audio (*Text-to-Speech*):**
   - Tombol speaker interaktif pada kartu definisi untuk mendengarkan pelafalan kata secara langsung.
3. **Glosarium Pribadi & Ekspor PDF Elegan:**
   - Menyimpan kosakata baru ke dalam database lokal SQLite secara otomatis (dengan isolasi per pengguna dan *auto-reset* setiap kali berganti jurnal).
   - Ekspor daftar glosarium tersimpan ke dokumen **PDF** bernuansa kuning–putih yang rapi, nyaman dibaca, serta mendukung karakter Latin maupun CJK (Jepang, Mandarin, Korea).
4. **Portabel & Siap Pakai (Windows):**
   - Backend Python telah dibungkus menjadi `server.exe` melalui PyInstaller dan tersedia di halaman **GitHub Releases**, sehingga pengguna Windows cukup klik 2x tanpa perlu menginstal Python atau membuka terminal.



## Struktur Direktori

```text
ProyekAkhir/
├── backend/
│   ├── main.py                 # Entry point FastAPI & endpoint REST API
│   ├── run_server.py           # Peluncur server lokal (bahan build server.exe)
│   ├── dictionary_service.py   # Layanan kamus, deteksi aksara & terjemahan multi-bahasa
│   ├── glossary_service.py     # Manajemen database SQLite & generator ekspor PDF
│   └── requirements.txt        # Daftar dependensi Python
├── extension/
│   ├── manifest.json           # Konfigurasi Chrome Extension (Manifest V3)
│   ├── background.js           # Service worker & context menu klik kanan
│   ├── content.js              # Script pembaca seleksi kata pada halaman/PDF
│   ├── sidepanel.html          # Struktur antarmuka Chrome Side Panel
│   ├── sidepanel.js            # Logika pengambilan definisi, audio TTS & glosarium
│   ├── popup.html              # Antarmuka pengaturan bahasa target & unduh PDF
│   ├── popup.js                # Logika penyimpanan preferensi bahasa & ekspor PDF
│   └── style.css               # Styling kartu definisi & panel (tema kuning–putih)
├── jalankan_server.bat         # Skrip peluncur otomatis untuk Windows (dari source code)
└── README.md                   # Dokumentasi proyek
