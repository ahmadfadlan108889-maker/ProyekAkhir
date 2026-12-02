import sqlite3
from datetime import datetime
from pathlib import Path
from fpdf import FPDF

DB_PATH = Path(__file__).parent / "glossary.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS glossary_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                journal_title TEXT NOT NULL,
                word TEXT NOT NULL,
                meaning TEXT NOT NULL,
                context_sentence TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                UNIQUE(journal_title, word COLLATE NOCASE)
            )
            """
        )
        conn.commit()


def save_word_history(journal_title: str, word: str, meaning: str, context_sentence: str = ""):
    init_db()
    clean_journal = (journal_title or "Untitled Journal").strip()
    clean_word = word.strip()
    if not clean_word:
        return

    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO glossary_history (journal_title, word, meaning, context_sentence, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (clean_journal, clean_word, meaning, context_sentence, now),
        )
        conn.commit()


def get_all_glossary(journal_title: str | None = None):
    init_db()
    with get_connection() as conn:
        if journal_title:
            rows = conn.execute(
                "SELECT * FROM glossary_history WHERE journal_title = ? ORDER BY created_at DESC",
                (journal_title.strip(),),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM glossary_history ORDER BY journal_title ASC, created_at DESC"
            ).fetchall()
        return [dict(row) for row in rows]


def _safe_text(text: str) -> str:
    """Amankan karakter non-Latin agar font standar PDF tidak error."""
    return (text or "").encode("latin-1", "replace").decode("latin-1")


def export_as_pdf(journal_title: str | None = None) -> bytes:
    rows = get_all_glossary(journal_title)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Judul utama
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(32, 33, 36)
    pdf.cell(0, 10, "Glosarium & Catatan Kosakata Jurnal", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    if not rows:
        pdf.set_font("Helvetica", "I", 11)
        pdf.set_text_color(95, 99, 104)
        pdf.cell(0, 8, "Belum ada riwayat kata yang tersimpan.", new_x="LMARGIN", new_y="NEXT")
        return bytes(pdf.output())

    current_journal = None
    for r in rows:
        if r["journal_title"] != current_journal:
            current_journal = r["journal_title"]
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(26, 115, 232)
            pdf.multi_cell(0, 8, _safe_text(current_journal), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)

        # Kata dan arti
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(32, 33, 36)
        pdf.multi_cell(0, 6, _safe_text(f"- {r['word']}"), new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(60, 64, 67)
        pdf.multi_cell(0, 6, _safe_text(f"  {r['meaning']}"), new_x="LMARGIN", new_y="NEXT")

        # Konteks kalimat (jika ada)
        if r["context_sentence"]:
            pdf.set_font("Helvetica", "I", 9)
            pdf.set_text_color(95, 99, 104)
            pdf.multi_cell(
                0,
                5,
                _safe_text(f'  Konteks: "{r["context_sentence"]}"'),
                new_x="LMARGIN",
                new_y="NEXT",
            )

        pdf.ln(2)

    return bytes(pdf.output())