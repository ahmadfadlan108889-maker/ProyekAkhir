import os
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
        # Cek apakah tabel lama belum memiliki kolom user_id
        columns = [
            row["name"]
            for row in conn.execute("PRAGMA table_info(glossary_history)").fetchall()
        ]
        if columns and "user_id" not in columns:
            conn.execute("DROP TABLE glossary_history")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS glossary_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL DEFAULT 'default',
                journal_title TEXT NOT NULL,
                word TEXT NOT NULL,
                meaning TEXT NOT NULL,
                context_sentence TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                UNIQUE(user_id, journal_title, word COLLATE NOCASE)
            )
            """
        )
        conn.commit()


def save_word_history(
    journal_title: str,
    word: str,
    meaning: str,
    context_sentence: str = "",
    user_id: str = "default",
):
    init_db()
    clean_user = (user_id or "default").strip()
    clean_journal = (journal_title or "Jurnal Tanpa Judul").strip()
    clean_word = word.strip()
    if not clean_word:
        return

    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        # Cek judul jurnal terakhir milik pengguna ini saja
        last_row = conn.execute(
            "SELECT journal_title FROM glossary_history WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (clean_user,),
        ).fetchone()

        # Reset otomatis khusus untuk pengguna ini jika membuka jurnal yang berbeda
        if last_row and last_row["journal_title"] != clean_journal:
            conn.execute(
                "DELETE FROM glossary_history WHERE user_id = ?",
                (clean_user,),
            )

        conn.execute(
            """
            INSERT OR REPLACE INTO glossary_history
                (user_id, journal_title, word, meaning, context_sentence, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (clean_user, clean_journal, clean_word, meaning, context_sentence, now),
        )
        conn.commit()


def get_all_glossary(
    journal_title: str | None = None,
    user_id: str = "default",
):
    init_db()
    clean_user = (user_id or "default").strip()
    with get_connection() as conn:
        if journal_title:
            rows = conn.execute(
                "SELECT * FROM glossary_history WHERE user_id = ? AND journal_title = ? ORDER BY id ASC",
                (clean_user, journal_title.strip()),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM glossary_history WHERE user_id = ? ORDER BY id ASC",
                (clean_user,),
            ).fetchall()
        return [dict(row) for row in rows]


def _setup_font(pdf: FPDF) -> tuple[str, bool]:
    """Memuat font Unicode yang tersedia di Windows (lokal) maupun Linux (server cloud)."""
    kandidat_font = [
        # Font lokal Windows
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\YuGothM.ttc",
        r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        # Font standar server Linux (Render / Ubuntu / Debian)
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in kandidat_font:
        if os.path.exists(path):
            try:
                pdf.add_font("UniFont", "", path)
                pdf.add_font("UniFont", "B", path)
                return "UniFont", True
            except Exception:
                continue
    return "Helvetica", False


def _clean_text(text: str, unicode_ready: bool) -> str:
    if unicode_ready:
        return text or ""
    return (text or "").encode("latin-1", "replace").decode("latin-1")


def export_as_pdf(
    journal_title: str | None = None,
    user_id: str = "default",
) -> bytes:
    rows = get_all_glossary(journal_title=journal_title, user_id=user_id)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(18, 18, 18)
    pdf.add_page()

    font_name, unicode_ready = _setup_font(pdf)

    # Header dokumen
    pdf.set_font(font_name, "B", 18)
    pdf.set_text_color(26, 115, 232)
    pdf.cell(
        0,
        10,
        _clean_text("Glosarium Kosakata Jurnal", unicode_ready),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    if not rows:
        pdf.ln(4)
        pdf.set_font(font_name, "", 11)
        pdf.set_text_color(95, 99, 104)
        pdf.cell(
            0,
            8,
            _clean_text("Belum ada kata yang disimpan untuk jurnal ini.", unicode_ready),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        return bytes(pdf.output())

    # Subjudul: Nama jurnal aktif
    nama_jurnal = rows[0]["journal_title"]
    pdf.set_font(font_name, "", 10)
    pdf.set_text_color(95, 99, 104)
    pdf.multi_cell(
        0,
        6,
        _clean_text(f"Sumber: {nama_jurnal}", unicode_ready),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    # Garis pemisah biru di bawah header
    pdf.ln(3)
    pdf.set_draw_color(26, 115, 232)
    pdf.set_line_width(0.6)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(6)

    # Daftar kata
    for idx, r in enumerate(rows, start=1):
        pdf.set_font(font_name, "B", 12)
        pdf.set_text_color(32, 33, 36)
        pdf.multi_cell(
            0,
            7,
            _clean_text(f"{idx}. {r['word']}", unicode_ready),
            new_x="LMARGIN",
            new_y="NEXT",
        )

        baris_arti = (r["meaning"] or "").splitlines()
        if baris_arti:
            pdf.set_font(font_name, "B", 10)
            pdf.set_text_color(26, 115, 232)
            pdf.multi_cell(
                0,
                6,
                _clean_text(f"   {baris_arti[0]}", unicode_ready),
                new_x="LMARGIN",
                new_y="NEXT",
            )

            pdf.set_font(font_name, "", 10)
            pdf.set_text_color(60, 64, 67)
            for def_line in baris_arti[1:]:
                pdf.multi_cell(
                    0,
                    5.5,
                    _clean_text(f"   {def_line}", unicode_ready),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )

        pdf.ln(3)
        pdf.set_draw_color(218, 220, 224)
        pdf.set_line_width(0.2)
        pdf.line(18, pdf.get_y(), 192, pdf.get_y())
        pdf.ln(4)

    return bytes(pdf.output())