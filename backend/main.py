from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from dictionary_service import lookup_word
from glossary_service import (
    export_as_csv,
    export_as_markdown,
    init_db,
    save_word_history,
)

app = FastAPI(title="Asisten Literasi Jurnal Akademik API")

# Izinkan ekstensi Chrome menghubungi server lokal ini
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    init_db()


class LookupRequest(BaseModel):
    word: str
    target_lang: str = "id"
    journal_title: str = "Jurnal Tanpa Judul"
    context: str = ""


@app.get("/")
def root():
    return {"status": "Server Asisten Literasi Jurnal aktif!"}


@app.post("/lookup")
def lookup(req: LookupRequest):
    hasil = lookup_word(req.word, target_lang=req.target_lang)
    hasil["journal_title"] = req.journal_title

    # Susun arti yang rapi dari key milik dictionary_service.py
    terjemahan = hasil.get("translated_word", "")
    kelas_kata = hasil.get("part_of_speech", "")
    daftar_definisi = hasil.get("definitions", [])
    definisi_utama = daftar_definisi[0] if daftar_definisi else ""

    arti_lengkap = f"{terjemahan} ({kelas_kata}) - {definisi_utama}".strip(" -")

    # Simpan riwayat otomatis ke SQLite tanpa duplikasi per judul jurnal
    save_word_history(
        journal_title=req.journal_title,
        word=req.word,
        meaning=arti_lengkap,
        context_sentence=req.context,
    )

    return hasil


@app.get("/export-glossary")
def export_glossary(
    format: str = Query("csv", pattern="^(csv|md)$"),
    journal_title: str | None = Query(None),
):
    if format == "csv":
        content = export_as_csv(journal_title)
        return Response(
            content=content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="glosarium_jurnal.csv"'},
        )
    elif format == "md":
        content = export_as_markdown(journal_title)
        return Response(
            content=content,
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="catatan_glosarium.md"'},
        )
    raise HTTPException(status_code=400, detail="Format harus 'csv' atau 'md'")