const selectLang = document.getElementById("targetLang");
const statusText = document.getElementById("status");

// Muat bahasa yang terakhir disimpan saat popup dibuka
chrome.storage.local.get(["targetLang"], (result) => {
  if (result.targetLang) {
    selectLang.value = result.targetLang;
  }
});

// Simpan bahasa baru setiap kali pengguna mengubah pilihan
selectLang.addEventListener("change", () => {
  const bahasaDipilih = selectLang.value;
  chrome.storage.local.set({ targetLang: bahasaDipilih }, () => {
    statusText.textContent = "Bahasa tersimpan!";
    setTimeout(() => {
      statusText.textContent = "";
    }, 1500);
  });
});

// Fungsi untuk mengunduh glosarium (.csv atau .md) dari backend
function unduhGlosarium(format, namaFile) {
  statusText.style.color = "#1a73e8";
  statusText.textContent = "Mengunduh file...";

  const downloadUrl = `http://127.0.0.1:8000/export-glossary?format=${format}`;

  chrome.tabs.create({ url: downloadUrl, active: false }, () => {
    statusText.style.color = "#188038";
    statusText.textContent = `Berhasil mengunduh ${namaFile}!`;

    setTimeout(() => {
      statusText.textContent = "";
    }, 2500);
  });
}

btnExportCsv.addEventListener("click", () => {
  unduhGlosarium("csv", "glosarium_jurnal.csv");
});

btnExportMd.addEventListener("click", () => {
  unduhGlosarium("md", "catatan_glosarium.md");
});