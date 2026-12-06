const API_URL = "http://127.0.0.1:8000/lookup";
const container = document.getElementById("cardContainer");

/**
 * Mengamankan teks dari karakter HTML berbahaya
 */
function escapeHtml(text) {
  if (text === null || text === undefined) return "";
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

/**
 * Mendeteksi kode bahasa suara (TTS) berdasarkan aksara kata asli
 */
function deteksiKodeSuara(kata) {
  if (/[\u3040-\u30ff]/.test(kata)) return "ja-JP";
  if (/[\uac00-\ud7af]/.test(kata)) return "ko-KR";
  if (/[\u4e00-\u9fff]/.test(kata)) return "zh-CN";
  return "en-US";
}

/**
 * Memutar pelafalan audio menggunakan Web Speech API (window.speechSynthesis)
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
 * Menampilkan keadaan awal jika belum ada kata yang dipilih
 */
function tampilkanKosong() {
  container.innerHTML = `
    <div class="gdocs-card">
      <div class="empty-state">
        Blok 1 kata pada PDF lalu klik kanan lalu pilih <strong>"Lihat Definisi Kata"</strong>.
      </div>
    </div>
  `;
}

/**
 * Menampilkan indikator loading saat mengambil data dari backend
 */
function tampilkanLoading(kata) {
  container.innerHTML = `
    <div class="gdocs-card">
      <div class="header">
        <span class="original-word">${escapeHtml(kata)}</span>
      </div>
      <div class="status-text">Mencari arti &amp; definisi...</div>
    </div>
  `;
}

/**
 * Menampilkan pesan error jika pilihan tidak valid atau server mati
 */
function tampilkanError(judul, pesan) {
  container.innerHTML = `
    <div class="gdocs-card">
      <div class="header">
        <span class="original-word">${escapeHtml(judul)}</span>
      </div>
      <div class="error-text">${escapeHtml(pesan)}</div>
    </div>
  `;
}

/**
 * Merender kartu definisi lengkap (kata asli, fonetik, speaker, terjemahan, kelas kata, arti bernomor)
 */
function tampilkanHasil(data) {
  const daftarDefinisi =
    Array.isArray(data.definitions) && data.definitions.length > 0
      ? data.definitions.map((def) => `<li>${escapeHtml(def)}</li>`).join("")
      : `<li>${escapeHtml(data.translated_word)}</li>`;

  const teksFonetik =
    data.phonetic && data.phonetic !== "-"
      ? `<span class="phonetic">${escapeHtml(data.phonetic)}</span>`
      : "";

  container.innerHTML = `
    <div class="gdocs-card">
      <div class="header">
        <div class="word-group">
          <span class="original-word">${escapeHtml(data.original_word)}</span>
          ${teksFonetik}
          <button class="icon-btn" id="speak-btn" title="Dengarkan pelafalan">🔊</button>
        </div>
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

  const speakBtn = document.getElementById("speak-btn");
  if (speakBtn) {
    speakBtn.addEventListener("click", () => {
      putarPelafalan(data.original_word);
    });
  }
}

/**
 * Memproses permintaan definisi dari chrome.storage.local ke backend Python
 */
async function prosesPermintaanPencarian(requestData) {
  if (!requestData) {
    tampilkanKosong();
    return;
  }

  if (!requestData.word) {
    tampilkanError(
      "Pilihan Tidak Valid",
      "Harap blok tepat 1 kata saja (tanpa spasi, angka saja, atau tautan)."
    );
    return;
  }

  const kata = requestData.word;
  tampilkanLoading(kata);

  try {
    const settings = await chrome.storage.local.get(["targetLanguage"]);
    const targetLang = settings.targetLanguage || "id";

    const response = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        word: kata,
        target_lang: targetLang,
        journal_title: requestData.journalTitle || "Jurnal PDF Lokal",
      }),
    });

    if (!response.ok) {
      throw new Error(`Server merespons dengan status ${response.status}`);
    }

    const data = await response.json();
    tampilkanHasil(data);
  } catch (error) {
    console.error("Gagal menghubungi backend:", error);
    tampilkanError(
      "Gagal Terhubung",
      "Pastikan server backend Python (uvicorn) sudah berjalan di http://127.0.0.1:8000."
    );
  }
}

// 1. Jalankan saat Side Panel pertama kali dibuka
document.addEventListener("DOMContentLoaded", () => {
  chrome.storage.local.get(["sidepanelLookupRequest"], (result) => {
    if (result.sidepanelLookupRequest) {
      prosesPermintaanPencarian(result.sidepanelLookupRequest);
    }
  });
});

// 2. Perbarui otomatis saat Side Panel sudah terbuka dan user klik kanan kata lain
chrome.storage.onChanged.addListener((changes, areaName) => {
  if (areaName === "local" && changes.sidepanelLookupRequest) {
    prosesPermintaanPencarian(changes.sidepanelLookupRequest.newValue);
  }
});