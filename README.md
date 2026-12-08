# Asisten Literasi Jurnal Akademik

Ekstensi Google Chrome (Manifest V3) yang terintegrasi dengan backend lokal **Python FastAPI** untuk membantu mahasiswa dan peneliti membaca jurnal akademik lintas bahasa. Cukup blok 1 kata pada halaman jurnal web atau dokumen PDF lokal untuk mendapatkan terjemahan, transkripsi fonetik, pelafalan audio, kelas kata, definisi akademik bernomor, serta pencatatan glosarium otomatis yang dapat diekspor ke dokumen PDF.

---

## Fitur Utama

1. **Kamus & Terjemahan Tepat 1 Kata (*Active Reading*):**
   - **Jurnal Web (HTML):** Blok tepat 1 kata pada halaman web untuk memunculkan kartu definisi melayang secara otomatis tepat di bawah kata terpilih.
   - **Jurnal PDF Lokal (`Side Panel`):** Blok tepat 1 kata pada file `.pdf` lokal yang dibuka di Chrome, lalu klik kanan → **Lihat Definisi Kata "..."** untuk menampilkannya di panel samping kanan Chrome tanpa menutupi teks jurnal.
   - Menampilkan kata asli, transkripsi fonetik, terjemahan multi-bahasa (Bahasa Indonesia, Inggris, Jepang, Mandarin, Korea, Jerman, dan Prancis), kelas kata (*part of speech*), dan daftar definisi akademik bernomor.
2. **Pelafalan Audio (*Text-to-Speech*):**
   - Tombol speaker interaktif (`🔊`) pada kartu definisi untuk mendengarkan pelafalan kata secara langsung.
3. **Glosarium Pribadi & Ekspor PDF Elegan:**
   - Menyimpan kosakata baru ke dalam database lokal SQLite secara otomatis (dengan isolasi per pengguna dan *auto-reset* setiap kali berganti judul jurnal).
   - Ekspor daftar glosarium tersimpan ke dokumen **PDF** bernuansa kuning–putih yang rapi, nyaman dibaca, serta mendukung karakter Latin maupun CJK (Jepang, Mandarin, Korea).
4. **Portabel & Siap Pakai (Windows):**
   - Backend Python telah dibungkus menjadi `server.exe` melalui PyInstaller dan tersedia di halaman **GitHub Releases**, sehingga pengguna Windows cukup klik 2x tanpa perlu menginstal Python atau membuka terminal.

---

## Struktur Direktori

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
    │   ├── content.js              # Script pembaca seleksi 1 kata pada halaman web
    │   ├── sidepanel.html          # Struktur antarmuka Chrome Side Panel
    │   ├── sidepanel.js            # Logika pengambilan definisi, audio TTS & glosarium
    │   ├── popup.html              # Antarmuka pengaturan bahasa target & unduh PDF
    │   ├── popup.js                # Logika penyimpanan preferensi bahasa & ekspor PDF
    │   └── style.css               # Styling kartu definisi & panel (tema kuning–putih)
    ├── jalankan_server.bat         # Skrip peluncur otomatis untuk Windows (dari source code)
    └── README.md                   # Dokumentasi proyek

---

## Cara Instalasi

### Langkah 1: Menjalankan Server Backend Lokal

Pilih salah satu metode berikut sesuai paket yang digunakan:

#### Opsi A: Menggunakan Paket Rilis Windows (`server.exe`) — Tanpa Instal Python
1. Unduh paket rilis terbaru dari halaman **Releases** repositori GitHub ini, lalu ekstrak file `.zip`.
2. Klik dua kali file **`server.exe`**.
3. Tunggu hingga muncul pesan **`Server Asisten Literasi Jurnal Akademik AKTIF`** pada jendela terminal. Biarkan jendela ini tetap terbuka selama ekstensi digunakan.

#### Opsi B: Menjalankan dari *Source Code* (Windows)
1. Pastikan **Python 3.10+** sudah terinstal di komputer.
2. Unduh atau *clone* repositori ini:

       git clone https://github.com/ahmadfadlan108889-maker/ProyekAkhir.git
       cd ProyekAkhir

3. Klik dua kali file **`jalankan_server.bat`**. Skrip akan otomatis membuat *virtual environment* (`backend/venv`), menginstal seluruh pustaka di `requirements.txt`, dan menjalankan server FastAPI di `http://127.0.0.1:8000`.
4. Tunggu hingga muncul pesan **`Application startup complete.`**. Biarkan jendela terminal tetap terbuka selama ekstensi digunakan.

---

### Langkah 2: Memasang Ekstensi di Google Chrome

1. Buka Google Chrome, ketik **`chrome://extensions`** pada bilah alamat, lalu tekan **Enter**.
2. Aktifkan sakelar **Developer mode** di pojok kanan atas halaman.
3. Klik tombol **Load unpacked** di pojok kiri atas, lalu pilih folder **`extension/`** dari dalam folder proyek.
4. **Wajib untuk Jurnal PDF Lokal:** Klik tombol **Details** pada kartu ekstensi **Asisten Literasi Jurnal Akademik**, gulir ke bawah, lalu aktifkan sakelar **Allow access to file URLs** agar ekstensi dapat membaca nama file `.pdf` lokal sebagai judul jurnal di glosarium.
5. Klik ikon *puzzle* (**Extensions**) di pojok kanan atas toolbar Chrome, lalu sematkan (**Pin**) ikon **Asisten Literasi Jurnal Akademik** agar mudah diakses.

---

## Cara Penggunaan

1. **Atur Bahasa Tujuan:** Klik ikon ekstensi di toolbar Chrome, pilih bahasa tujuan terjemahan (misalnya *Bahasa Indonesia*), hingga muncul notifikasi **`Bahasa tersimpan!`**.
2. **Membaca Jurnal Web (HTML):** Buka artikel atau jurnal ilmiah di tab Chrome, lalu blok **tepat 1 kata** yang ingin dicari artinya. Kartu definisi akan langsung muncul di bawah kata tersebut beserta tombol speaker (`🔊`) untuk mendengarkan pelafalan. *(Blok lebih dari 1 kata atau angka saja otomatis diabaikan).*
3. **Membaca File PDF Lokal:** Seret file `.pdf` ke tab Chrome, blok **tepat 1 kata**, klik kanan → pilih **`Lihat Definisi Kata "..."`**. Panel samping (*Side Panel*) Chrome akan terbuka di sisi kanan layar menampilkan arti kata dan tombol pelafalan.
4. **Unduh Glosarium PDF:** Setelah selesai membaca jurnal, klik ikon ekstensi di toolbar Chrome lalu tekan tombol **`Unduh Glosarium (.pdf)`** untuk menyimpan daftar kosakata jurnal tersebut dalam format `.pdf`.