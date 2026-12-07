from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from dictionary_service import lookup_word
from glossary_service import (
    export_as_pdf,
    get_all_glossary,
    init_db,
    save_word_history,
)

app = FastAPI(title="Asisten Literasi Jurnal Akademik API")

# Izinkan akses dari ekstensi Chrome di laptop mana pun
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


class LookupRequest(BaseModel):
    word: str
    target_lang: str = "id"
    journal_title: str = "Jurnal Tanpa Judul"
    context_sentence: str = ""
    user_id: str = "default"


@app.get("/")
def root():
    return {"status": "Server Asisten Literasi Jurnal aktif!"}


@app.post("/lookup")
def lookup(req: LookupRequest):
    result = lookup_word(req.word, target_lang=req.target_lang)

    # Susun teks arti untuk disimpan ke glosarium PDF
    header_arti = f"{result['translated_word']} ({result['part_of_speech']})"
    daftar_def = [
        f"{i}. {d}" for i, d in enumerate(result.get("definitions", []), start=1)
    ]
    meaning_text = "\n".join([header_arti] + daftar_def)

    save_word_history(
        journal_title=req.journal_title,
        word=result["original_word"],
        meaning=meaning_text,
        context_sentence=req.context_sentence,
        user_id=req.user_id,
    )

    return result


@app.get("/glossary")
def get_glossary(
    journal_title: str | None = Query(default=None),
    user_id: str = Query(default="default"),
):
    return get_all_glossary(journal_title=journal_title, user_id=user_id)


@app.get("/export-glossary")
def export_glossary(
    journal_title: str | None = Query(default=None),
    user_id: str = Query(default="default"),
):
    pdf_bytes = export_as_pdf(journal_title=journal_title, user_id=user_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="glosarium_jurnal.pdf"'
        },
    )