(() => {
    const API_URL = "http://127.0.0.1:8000/lookup";
    const HOST_ID = "al-jurnal-floating-host";

    let cardHost = null;
    let shadowRoot = null;

    /**
     * Membersihkan tanda baca dan memvalidasi ketat agar hanya lolos TEPAT 1 KATA.
     * Mengembalikan string kata yang sudah bersih, atau null jika tidak valid.
     */
    function ekstrakSatuKataValid(rawText) {
        if (!rawText || typeof rawText !== "string") return null;

        // 1. Hapus spasi/enter berlebih di awal dan akhir blok
        const trimmed = rawText.trim();
        if (!trimmed) return null;

        // 2. Tolak langsung jika terdapat spasi di tengah (artinya lebih dari 1 kata)
        if (/\s/.test(trimmed)) return null;

        // 3. Tolak jika berupa tautan URL atau alamat email
        if (/^(https?:\/\/|www\.|mailto:)/i.test(trimmed) || trimmed.includes("@")) {
            return null;
        }

        // 4. Bersihkan tanda baca/simbol di ujung awal dan akhir kata
        // Mendukung huruf Unicode (Latin, Jepang, Mandarin, Korea, dll.)
        // Tanda hubung (-) atau apostrof (') di tengah kata tetap dipertahankan
        const cleaned = trimmed.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, "");

        // 5. Pastikan tidak kosong dan panjang wajar untuk 1 kata
        if (!cleaned || cleaned.length > 45) return null;

        // 6. Tolak jika masih ada tanda baca pemisah kata di tengah (contoh: "kata1/kata2" atau "kata1,kata2")
        if (/[/\\|;:,.!?()[\]{}"“”‘’]/.test(cleaned)) return null;

        // 7. Pastikan mengandung minimal 1 huruf (menolak blok yang hanya berisi angka seperti "2026")
        if (!/\p{L}/u.test(cleaned)) return null;

        return cleaned;
    }

    /**
     * Menebak kode bahasa suara (TTS) sederhana berdasarkan aksara kata asli
     */
    function deteksiKodeSuara(kata) {
        if (/[\u3040-\u30ff]/.test(kata)) return "ja-JP";
        if (/[\uac00-\ud7af]/.test(kata)) return "ko-KR";
        if (/[\u4e00-\u9fff]/.test(kata)) return "zh-CN";
        return "en-US";
    }

    /**
     * Memutar pelafalan audio menggunakan Web Speech API bawaan browser
     */
    function putarPelafalan(teks) {
        if (!("speechSynthesis" in window)) {
            alert("Browser ini tidak mendukung fitur pelafalan audio.");
            return;
        }
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(teks);
        utterance.lang = deteksiKodeSuara(teks);
        utterance.rate = 0.95;
        window.speechSynthesis.speak(utterance);
    }

    /**
     * Menghapus kartu melayang dari layar
     */
    function hapusKartu() {
        if (cardHost) {
            cardHost.remove();
            cardHost = null;
            shadowRoot = null;
        }
    }

    /**
     * Membuat wadah Shadow DOM untuk kartu komentar ala Google Docs
     */
    function buatWadahKartu(rect) {
        hapusKartu();

        cardHost = document.createElement("div");
        cardHost.id = HOST_ID;

        // Hitung posisi kartu tepat di bawah kata yang diblok agar tidak keluar layar
        const cardWidth = 310;
        const scrollX = window.scrollX || window.pageXOffset;
        const scrollY = window.scrollY || window.pageYOffset;

        let left = rect.left + scrollX;
        const maxLeft = scrollX + document.documentElement.clientWidth - cardWidth - 16;
        if (left > maxLeft) left = Math.max(scrollX + 12, maxLeft);
        if (left < scrollX + 12) left = scrollX + 12;

        const top = rect.bottom + scrollY + 8;

        cardHost.style.position = "absolute";
        cardHost.style.left = `${left}px`;
        cardHost.style.top = `${top}px`;
        cardHost.style.zIndex = "2147483647";

        shadowRoot = cardHost.attachShadow({ mode: "open" });
        document.body.appendChild(cardHost);

        return shadowRoot;
    }

    /**
     * Gaya CSS terisolasi menyerupai kartu komentar Google Docs
     */
    function getCardStyles() {
        return `
      <style>
        .gdocs-card {
          width: 310px;
          background: #ffffff;
          border: 1px solid #dadce0;
          border-left: 4px solid #1a73e8;
          border-radius: 8px;
          box-shadow: 0 4px 16px rgba(32, 33, 36, 0.18);
          padding: 12px 14px;
          font-family: 'Segoe UI', Roboto, Arial, sans-serif;
          color: #202124;
          font-size: 13px;
          line-height: 1.45;
          box-sizing: border-box;
        }
        .header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: 8px;
          margin-bottom: 6px;
        }
        .word-group {
          display: flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 6px;
        }
        .original-word {
          font-size: 15px;
          font-weight: 700;
          color: #202124;
        }
        .phonetic {
          font-size: 12px;
          color: #5f6368;
          font-style: italic;
        }
        .icon-btn {
          background: transparent;
          border: none;
          cursor: pointer;
          border-radius: 50%;
          width: 26px;
          height: 26px;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          color: #5f6368;
          font-size: 14px;
          transition: background 0.15s;
          padding: 0;
        }
        .icon-btn:hover {
          background: #f1f3f4;
          color: #1a73e8;
        }
        .translation-row {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 8px;
          padding-bottom: 8px;
          border-bottom: 1px solid #f1f3f4;
        }
        .translated-word {
          font-size: 14px;
          font-weight: 600;
          color: #1a73e8;
        }
        .pos-badge {
          background: #e8f0fe;
          color: #1967d2;
          font-size: 11px;
          font-weight: 600;
          padding: 2px 7px;
          border-radius: 12px;
        }
        .definitions {
          margin: 0;
          padding-left: 18px;
          color: #3c4043;
        }
        .definitions li {
          margin-bottom: 4px;
        }
        .status-text {
          color: #5f6368;
          font-size: 12.5px;
        }
        .error-text {
          color: #d93025;
          font-size: 12.5px;
        }
      </style>
    `;
    }

    /**
     * Menampilkan indikator loading saat meminta data ke server Python
     */
    function tampilkanLoading(root, kata) {
        root.innerHTML = `
      ${getCardStyles()}
      <div class="gdocs-card">
        <div class="header">
          <span class="original-word">${escapeHtml(kata)}</span>
          <button class="icon-btn" id="close-btn" title="Tutup">✕</button>
        </div>
        <div class="status-text">Mencari arti & definisi...</div>
      </div>
    `;
        root.getElementById("close-btn")?.addEventListener("click", hapusKartu);
    }

    /**
     * Merender hasil lengkap terjemahan dan kamus ke dalam kartu melayang
     */
    function tampilkanHasil(root, data) {
        const daftarDefinisi = Array.isArray(data.definitions) && data.definitions.length > 0
            ? data.definitions.map((def) => `<li>${escapeHtml(def)}</li>`).join("")
            : `<li>${escapeHtml(data.translated_word)}</li>`;

        const teksFonetik = data.phonetic && data.phonetic !== "-"
            ? `<span class="phonetic">${escapeHtml(data.phonetic)}</span>`
            : "";

        root.innerHTML = `
      ${getCardStyles()}
      <div class="gdocs-card">
        <div class="header">
          <div class="word-group">
            <span class="original-word">${escapeHtml(data.original_word)}</span>
            ${teksFonetik}
            <button class="icon-btn" id="speak-btn" title="Dengarkan pelafalan">🔊</button>
          </div>
          <button class="icon-btn" id="close-btn" title="Tutup">✕</button>
        </div>
        <div class="translation-row">
          <span class="translated-word">${escapeHtml(data.translated_word)}</span>
          <span class="pos-badge">${escapeHtml(data.part_of_speech || "istilah")}</span>
        </div>
        <ol class="definitions">
          ${daftarDefinisi}
        </ol>
      </div>
    `;

        root.getElementById("close-btn")?.addEventListener("click", hapusKartu);
        root.getElementById("speak-btn")?.addEventListener("click", () => {
            putarPelafalan(data.original_word);
        });
    }

    /**
     * Menampilkan pesan jika server Python lokal belum dinyalakan
     */
    function tampilkanError(root, pesan) {
        root.innerHTML = `
      ${getCardStyles()}
      <div class="gdocs-card">
        <div class="header">
          <span class="original-word">Gagal Terhubung</span>
          <button class="icon-btn" id="close-btn" title="Tutup">✕</button>
        </div>
        <div class="error-text">${escapeHtml(pesan)}</div>
      </div>
    `;
        root.getElementById("close-btn")?.addEventListener("click", hapusKartu);
    }

    /**
     * Mencegah injeksi HTML berbahaya dari teks halaman web
     */
    function escapeHtml(text) {
        const div = document.createElement("div");
        div.textContent = text ?? "";
        return div.innerHTML;
    }

    /**
     * Mengambil bahasa tujuan dari storage ekstensi lalu memanggil backend /lookup
     */
    async function prosesKataTerpilih(kataValid, rect) {
        const root = buatWadahKartu(rect);
        tampilkanLoading(root, kataValid);

        chrome.storage.local.get(["targetLang"], async (result) => {
            const targetLang = result.targetLang || "id";
            const journalTitle = document.title?.trim() || "Jurnal Web Tanpa Judul";

            try {
                const response = await fetch(API_URL, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        word: kataValid,
                        target_lang: targetLang,
                        journal_title: journalTitle,
                    }),
                });

                if (!response.ok) {
                    throw new Error(`Server merespons dengan status ${response.status}`);
                }

                const data = await response.json();
                tampilkanHasil(root, data);
            } catch (err) {
                tampilkanError(
                    root,
                    "Pastikan server Python lokal (uvicorn) sudah berjalan di http://127.0.0.1:8000."
                );
            }
        });
    }

    // Event utama: mendeteksi teks yang selesai diblok (mouseup)
    document.addEventListener("mouseup", (event) => {
        // Abaikan klik yang terjadi di dalam kartu melayang itu sendiri
        if (cardHost && (event.target === cardHost || cardHost.contains(event.target))) {
            return;
        }

        // Abaikan blok teks di dalam kolom input atau textarea
        const tagAktif = event.target?.tagName;
        if (tagAktif === "INPUT" || tagAktif === "TEXTAREA" || event.target?.isContentEditable) {
            return;
        }

        // Beri jeda singkat 10ms agar window.getSelection() selesai diperbarui browser
        setTimeout(() => {
            const selection = window.getSelection();
            if (!selection || selection.rangeCount === 0 || selection.isCollapsed) {
                return;
            }

            const rawText = selection.toString();
            const kataValid = ekstrakSatuKataValid(rawText);

            // Jika bukan tepat 1 kata valid, tutup kartu lama (jika ada) dan hentikan proses
            if (!kataValid) {
                hapusKartu();
                return;
            }

            const range = selection.getRangeAt(0);
            const rect = range.getBoundingClientRect();
            if (rect.width === 0 && rect.height === 0) return;

            prosesKataTerpilih(kataValid, rect);
        }, 10);
    });

    // Tutup kartu saat pengguna mengklik area kosong di luar kartu
    document.addEventListener("mousedown", (event) => {
        if (cardHost && event.target !== cardHost && !cardHost.contains(event.target)) {
            hapusKartu();
        }
    });

    // Tutup kartu saat tombol Escape ditekan
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            hapusKartu();
        }
    });
})();