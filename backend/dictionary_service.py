import requests
from deep_translator import GoogleTranslator


def _translate_google(teks: str, target_lang: str, source_lang: str) -> str | None:
    try:
        hasil = GoogleTranslator(source=source_lang, target=target_lang).translate(teks)
        if hasil:
            return hasil
    except Exception:
        pass

    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": source_lang,
            "tl": target_lang,
            "dt": "t",
            "q": teks,
        }
        res = requests.get(url, params=params, timeout=5)
        if res.status_code == 200:
            hasil = "".join([item[0] for item in res.json()[0] if item[0]])
            if hasil:
                return hasil
    except Exception:
        pass

    return None


def _deteksi_bahasa_sumber(teks: str, target_lang: str) -> str:
    """Mendeteksi bahasa sumber dasar untuk cadangan MyMemory (yang tidak mendukung 'auto')."""
    for ch in teks:
        kode = ord(ch)
        if 0x3040 <= kode <= 0x30FF:
            return "ja"
        if 0xAC00 <= kode <= 0xD7AF:
            return "ko"
        if 0x4E00 <= kode <= 0x9FFF:
            return "zh-CN"
    return "id" if target_lang != "id" else "en"


def _translate_mymemory(teks: str, target_lang: str, source_lang: str) -> str | None:
    """Penerjemah cadangan non-Google agar tetap jalan saat Google terkena TooManyRequests."""
    src = source_lang
    if src == "auto":
        src = _deteksi_bahasa_sumber(teks, target_lang)

    try:
        url = "https://api.mymemory.translated.net/get"
        params = {"q": teks, "langpair": f"{src}|{target_lang}"}
        res = requests.get(url, params=params, timeout=6)
        if res.status_code == 200:
            data = res.json()
            hasil = data.get("responseData", {}).get("translatedText")
            if hasil and "MYMEMORY WARNING" not in hasil.upper():
                return hasil
    except Exception:
        pass

    return None


def _translate_once(teks: str, target_lang: str, source_lang: str) -> str:
    # 1. Coba Google dulu
    hasil = _translate_google(teks, target_lang, source_lang)
    if hasil:
        return hasil

    # 2. Jika Google kena TooManyRequests, otomatis pindah ke MyMemory
    hasil_mm = _translate_mymemory(teks, target_lang, source_lang)
    if hasil_mm:
        return hasil_mm

    return teks


def terjemahkan_aman(teks: str, target_lang: str = "id", source_lang: str = "auto") -> str:
    if not teks or not teks.strip():
        return ""

    hasil = _translate_once(teks, target_lang=target_lang, source_lang=source_lang)

    # Jika hasil masih sama persis padahal target bukan Indonesia, paksa dari bahasa Indonesia
    if (
        source_lang == "auto"
        and target_lang != "id"
        and hasil.strip().lower() == teks.strip().lower()
    ):
        hasil_id = _translate_once(teks, target_lang=target_lang, source_lang="id")
        if hasil_id and hasil_id.strip().lower() != teks.strip().lower():
            return hasil_id

    return hasil


def lookup_word(word: str, target_lang: str = "id") -> dict:
    kata_bersih = word.strip()
    print(f"[LOOKUP] kata='{kata_bersih}' | target_lang='{target_lang}'")

    # 1. Terjemahkan 1 kata ke bahasa tujuan
    translated_word = terjemahkan_aman(kata_bersih, target_lang=target_lang)

    # 2. Cari kata bahasa Inggrisnya untuk mengambil detail kamus
    english_word = (
        translated_word.lower()
        if target_lang == "en"
        else terjemahkan_aman(kata_bersih, target_lang="en").lower()
    )

    phonetic = "-"
    part_of_speech = "istilah"
    definitions = []

    # 3. Ambil data fonetik, kelas kata, & definisi dari Free Dictionary API
    try:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{english_word}"
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            data = response.json()[0]

            if data.get("phonetic"):
                phonetic = data["phonetic"]
            elif data.get("phonetics"):
                for p in data["phonetics"]:
                    if p.get("text"):
                        phonetic = p["text"]
                        break

            if data.get("meanings"):
                meaning = data["meanings"][0]
                raw_pos = meaning.get("partOfSpeech", "istilah")
                raw_defs = [d["definition"] for d in meaning.get("definitions", [])[:3]]

                if target_lang != "en":
                    gabungan = "\n".join([raw_pos] + raw_defs)
                    hasil_terjemahan = terjemahkan_aman(gabungan, target_lang=target_lang, source_lang="en")
                    baris = [b.strip() for b in hasil_terjemahan.split("\n") if b.strip()]
                    if baris:
                        part_of_speech = baris[0]
                        definitions = baris[1:] if len(baris) > 1 else raw_defs
                else:
                    part_of_speech = raw_pos
                    definitions = raw_defs
    except Exception:
        pass

    if not definitions:
        definitions = [f"Terjemahan langsung: {translated_word}"]

    return {
        "original_word": kata_bersih,
        "translated_word": translated_word,
        "target_lang": target_lang,
        "phonetic": phonetic,
        "part_of_speech": part_of_speech,
        "definitions": definitions,
    }


if __name__ == "__main__":
    hasil = lookup_word("bentuk", target_lang="en")
    print("Kata Asli   :", hasil["original_word"])
    print("Terjemahan  :", hasil["translated_word"])
    print("Fonetik     :", hasil["phonetic"])
    print("Kelas Kata  :", hasil["part_of_speech"])
    print("Definisi    :")
    for i, d in enumerate(hasil["definitions"], start=1):
        print(f"  {i}. {d}")