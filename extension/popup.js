document.addEventListener("DOMContentLoaded", () => {
  const langSelect = document.getElementById("langSelect");
  const btnExportPdf = document.getElementById("btnExportPdf");
  const statusEl = document.getElementById("status");

  // Muat bahasa yang terakhir dipilih
  chrome.storage.local.get(["targetLang"], (res) => {
    if (res.targetLang) {
      langSelect.value = res.targetLang;
    }
  });

  // Simpan pilihan bahasa saat diubah
  langSelect.addEventListener("change", () => {
    const selectedLang = langSelect.value;
    chrome.storage.local.set({ targetLang: selectedLang });
    chrome.storage.sync.set({ targetLang: selectedLang });

    statusEl.textContent = "Bahasa tersimpan!";
    setTimeout(() => {
      statusEl.textContent = "";
    }, 1500);
  });

  // Unduh 1 file PDF glosarium
  btnExportPdf.addEventListener("click", () => {
    chrome.downloads.download({
      url: "http://127.0.0.1:8000/export-glossary",
      filename: "glosarium_jurnal.pdf",
      saveAs: true,
    });
  });
});