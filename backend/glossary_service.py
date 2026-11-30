import csv
import io
import sqlite3
from datetime import datetime
from pathlib import Path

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


def export_as_csv(journal_title: str | None = None) -> str:
    rows = get_all_glossary(journal_title)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Judul Jurnal", "Kata / Istilah", "Arti / Penjelasan", "Konteks Kalimat", "Waktu Dicatat"])
    for r in rows:
        writer.writerow([
            r["journal_title"],
            r["word"],
            r["meaning"],
            r["context_sentence"],
            r["created_at"],
        ])
    return output.getvalue()


def export_as_markdown(journal_title: str | None = None) -> str:
    rows = get_all_glossary(journal_title)
    if not rows:
        return "# Glosarium Jurnal\n\n*Belum ada riwayat kata yang tersimpan.*"

    lines = ["# Glosarium & Catatan Kosakata Jurnal\n"]
    current_journal = None

    for r in rows:
        if r["journal_title"] != current_journal:
            current_journal = r["journal_title"]
            lines.append(f"\n## {current_journal}\n")
        lines.append(f"- **{r['word']}**: {r['meaning']}")
        if r["context_sentence"]:
            lines.append(f"  - *Konteks:* \"{r['context_sentence']}\"")

    return "\n".join(lines) + "\n"