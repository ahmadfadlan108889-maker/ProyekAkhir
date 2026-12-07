# Asisten Literasi Jurnal Akademik

Ekstensi Google Chrome (Manifest V3) yang terintegrasi dengan backend lokal **Python FastAPI** untuk membantu mahasiswa dan peneliti membaca jurnal akademik lintas bahasa. Cukup blok 1 kata pada halaman web atau dokumen PDF, klik kanan, dan dapatkan arti kata, terjemahan, fonetik, pelafalan audio, serta fitur penyimpanan glosarium pribadi yang dapat diekspor ke PDF.

---

## Fitur Utama

1. **Kamus & Terjemahan 1 Kata Instan (`Side Panel`):**
   - Blok 1 kata di jurnal web atau file `.pdf` lokal, lalu klik kanan, lalu **Lihat Definisi Kata "..."**.
   - Menampilkan kata asli, transkripsi fonetik, terjemahan (mendukung bahasa Inggris, Indonesia, Jepang, Mandarin, Korea, Jerman, Prancis, Arab, dll.), kelas kata (*part of speech*), dan daftar definisi akademik bernomor.
2. **Pelafalan Audio (*Text-to-Speech*):**
   - Tombol speaker interaktif pada kartu definisi untuk mendengarkan pelafalan kata secara langsung.
3. **Glosarium Pribadi & Ekspor PDF:**
   - Menyimpan kosakata baru ke dalam database lokal SQLite beserta konteks kalimat/jurnalnya.
   - Ekspor daftar glosarium tersimpan ke dokumen **PDF** rapi yang mendukung karakter Latin maupun CJK.
4. **Skrip Peluncur Praktis (1-Klik):**
   - Dilengkapi `jalankan_server.bat` (Windows) dan `jalankan_server.sh` (macOS/Linux) untuk menyiapkan *virtual environment*, menginstal dependensi, dan menjalankan server backend secara otomatis.

---

## Struktur Direktori

```text
ProyekAkhir/
├── backend/
│   ├── main.py                 # Entry point FastAPI & endpoint REST API
│   ├── dictionary_service.py   # Layanan kamus, deteksi aksara & terjemahan multi-bahasa
│   ├── database.py             # Manajemen database SQLite untuk glosarium
│   ├── pdf_exporter.py         # Generator ekspor glosarium ke PDF
│   └── requirements.txt        # Daftar dependensi Python
├── extension/
│   ├── manifest.json           # Konfigurasi Chrome Extension (Manifest V3)
│   ├── background.js           # Service worker & context menu klik kanan
│   ├── content.js              # Script pembaca seleksi kata pada halaman/PDF
│   ├── sidepanel.html          # Struktur antarmuka Chrome Side Panel
│   ├── sidepanel.js            # Logika pengambilan definisi, audio TTS & glosarium
│   ├── popup.html              # Antarmuka pengaturan bahasa target
│   ├── popup.js                # Logika penyimpanan preferensi bahasa
│   └── style.css               # Styling kartu definisi & panel
├── jalankan_server.bat         # Skrip peluncur otomatis untuk Windows
├── jalankan_server.sh          # Skrip peluncur otomatis untuk macOS / Linux
└── README.md                   # Dokumentasi proyek
