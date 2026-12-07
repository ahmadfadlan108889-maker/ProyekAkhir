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
│   ├── glossary_service.py     # Manajemen database SQLite & generator ekspor PDF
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

---

## Cara Instalasi & Penggunaan

1. **Jalankan Server Backend Lokal:**
   - **Windows:** Klik dua kali file `jalankan_server.bat`.
   - **macOS / Linux:** Jalankan perintah `bash jalankan_server.sh` di terminal.
   - Tunggu hingga muncul pesan `Application startup complete.` di `http://127.0.0.1:8000`.
2. **Pasang Ekstensi di Google Chrome:**
   - Buka `chrome://extensions` dan aktifkan **Developer mode** di pojok kanan atas.
   - Klik **Load unpacked** dan pilih folder `extension/`.
   - **Wajib untuk Jurnal PDF Lokal:** Klik tombol **Details** pada kartu ekstensi *Asisten Literasi Jurnal Akademik*, lalu aktifkan sakelar **Allow access to file URLs** agar ekstensi dapat membaca nama file `.pdf` lokal sebagai judul jurnal di glosarium.
3. **Mulai Membaca Jurnal:**
   - Klik ikon ekstensi di toolbar Chrome untuk memilih bahasa tujuan terjemahan.
   - **Jurnal Web (HTML):** Blok tepat 1 kata untuk memunculkan kartu definisi melayang.
   - **Jurnal PDF Lokal:** Blok tepat 1 kata $\rightarrow$ klik kanan $\rightarrow$ pilih **Lihat Definisi Kata "..."** untuk membukanya di Chrome *Side Panel*.