const MENU_ID = "lihat-definisi-kata";

/**
 * Membersihkan teks yang diblok agar hanya valid jika tepat 1 kata.
 * Konsisten dengan aturan validasi di content.js.
 */
function ekstrakSatuKataValid(rawText) {
  if (!rawText || typeof rawText !== "string") return null;

  const trimmed = rawText.trim();
  if (!trimmed || /\s/.test(trimmed)) return null;
  if (/^(https?:\/\/|www\.|mailto:)/i.test(trimmed) || trimmed.includes("@")) {
    return null;
  }

  const cleaned = trimmed.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, "");
  if (!cleaned || cleaned.length > 45) return null;
  if (/[/\\|;:,.!?()[\]{}"“”‘’]/.test(cleaned)) return null;
  if (!/\p{L}/u.test(cleaned)) return null;

  return cleaned;
}

/**
 * Membuat menu klik kanan saat ekstensi dipasang atau diperbarui.
 */
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: MENU_ID,
      title: 'Lihat Definisi Kata "%s"',
      contexts: ["selection"],
    });
  });
});

/**
 * Menangani klik pada menu konteks dan membuka Chrome Side Panel (khususnya untuk PDF lokal).
 */
chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId !== MENU_ID || !tab?.id) return;

  // Buka Side Panel terlebih dahulu agar gesture pengguna tetap valid di Chrome
  chrome.sidePanel.open({ tabId: tab.id }).catch((err) => {
    console.error("Gagal membuka Side Panel:", err);
  });

  const kataValid = ekstrakSatuKataValid(info.selectionText);

  // Ekstrak nama file PDF/judul tab sebagai judul jurnal untuk riwayat database
  let journalTitle = tab.title?.trim() || "Jurnal PDF Lokal";
  if (tab.url && tab.url.startsWith("file://")) {
    const fileName = decodeURIComponent(tab.url.split("/").pop() || "");
    if (fileName) journalTitle = fileName;
  }

  // Simpan kata terpilih ke storage agar dibaca oleh sidepanel.js
  chrome.storage.local.set({
    sidepanelLookupRequest: {
      word: kataValid,
      rawText: info.selectionText || "",
      journalTitle: journalTitle,
      timestamp: Date.now(),
    },
  });
});