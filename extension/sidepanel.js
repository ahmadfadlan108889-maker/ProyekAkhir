const API_URL = "http://127.0.0.1:8000/lookup";
const cardContainer = document.getElementById("cardContainer");

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text || "";
  return div.innerHTML;
}

function tampilkanPesan(pesan, isError = false) {
  cardContainer.innerHTML = `<div class="${isError ? "error-state" : "empty-state"}">${escapeHtml(pesan)}</div>`;
}

function putarAudio(kata, kodeBahasa = "en") {
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const ucapan = new SpeechSynthesisUtterance(kata);
  ucapan.lang = kodeBahasa;
  window.speechSynthesis.speak(ucapan);
}

async function ambilBahasaTujuan() {
  const keys = ["targetLang", "target_lang", "targetLanguage", "language"];
  const syncData = await chrome.storage.sync.get(keys);
  const localData = await chrome.storage.local.get(keys);

  return (
    syncData.targetLang ||
    syncData.target_lang ||
    syncData.targetLanguage ||
    syncData.language ||
    localData.targetLang ||
    localData.target_lang ||
    localData.targetLanguage ||
    localData.language ||
    "id"
  );
}

function renderHasil(data, kataAsli) {
  const kata = data.word || kataAsli;
  const terjemahan = data.translated_word || data.translated || data.translation || "-";
  const fonetik = data.phonetic || data.pronunciation || "";
  const kelasKata = data.part_of_speech || data.pos || "";
  const bahasaAsal = data.source_lang || "en";
  const daftarDefinisi = Array.isArray(data.definitions) ? data.definitions : [];

  let definisiHtml = "";
  if (daftarDefinisi.length > 0) {
    const items = daftarDefinisi
      .map((item) => {
        const teks = typeof item === "string" ? item : item.definition || item.meaning || "";
        return teks ? `<li>${escapeHtml(teks)}</li>` : "";
      })
      .join("");
    definisiHtml = `<ol class="def-list">${items}</ol>`;
  }

  cardContainer.innerHTML = `
    <div class="card-header">
      <span class="word-title">${escapeHtml(kata)}</span>
      <button id="btnAudio" class="audio-btn" title="Dengarkan pelafalan">🔊</button>
    </div>
    <div class="meta-row">
      <span class="translation-text">${escapeHtml(terjemahan)}</span>
      ${kelasKata ? `<span class="pos-badge">${escapeHtml(kelasKata)}</span>` : ""}
    </div>
    ${fonetik ? `<div class="phonetic-text">${escapeHtml(fonetik)}</div>` : ""}
    ${definisiHtml}
  `;

  const btnAudio = document.getElementById("btnAudio");
  if (btnAudio) {
    btnAudio.addEventListener("click", () => putarAudio(kata, bahasaAsal));
  }
}

async function prosesPencarian(request) {
  if (!request) return;

  if (!request.word) {
    tampilkanPesan("Pilih tepat 1 kata saja (tanpa spasi atau tanda baca berlebih).", true);
    return;
  }

  tampilkanPesan(`Mencari definisi "${request.word}"...`);

  const targetLang = await ambilBahasaTujuan();

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        word: request.word,
        target_lang: targetLang,
        journal_title: request.journalTitle || "Jurnal PDF Lokal",
      }),
    });

    if (!response.ok) {
      throw new Error(`Server merespons status ${response.status}`);
    }

    const data = await response.json();
    renderHasil(data, request.word);
  } catch (err) {
    console.error("Gagal mengambil definisi:", err);
    tampilkanPesan("Gagal terhubung ke server Python lokal (http://127.0.0.1:8000).", true);
  }
}

// Baca permintaan terakhir saat Side Panel baru dibuka
chrome.storage.local.get(["sidepanelLookupRequest"], (res) => {
  if (res.sidepanelLookupRequest) {
    prosesPencarian(res.sidepanelLookupRequest);
  }
});

// Dengarkan perubahan baru saat Side Panel sudah dalam keadaan terbuka
chrome.storage.onChanged.addListener((changes, area) => {
  if (area === "local" && changes.sidepanelLookupRequest?.newValue) {
    prosesPencarian(changes.sidepanelLookupRequest.newValue);
  }
});