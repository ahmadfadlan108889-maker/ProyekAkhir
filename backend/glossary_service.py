import os
import sqlite3
from datetime import datetime
from pathlib import Path
from fpdf import FPDF

DB_PATH = Path(__file__).parent / "glossary.db"


class GlossaryPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.footer_font_name = "Helvetica"

    def footer(self):
        self.set_y(-15)
        self.set_font(self.footer_font_name, "", 8.5)
        self.set_text_color(168, 162, 158)  # Abu-abu lembut
        self.cell(0, 8, f"Halaman {self.page_no()}", align="R")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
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
        last_row = conn.execute(
            "SELECT journal_title FROM glossary_history WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (clean_user,),
        ).fetchone()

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


def _setup_font(pdf: GlossaryPDF) -> tuple[str, bool]:
    """Memuat font modern minimalis (Segoe UI / Calibri) + cadangan CJK."""
    pasangan_font = [
        (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\segoeuib.ttf"),
        (r"C:\Windows\Fonts\calibri.ttf", r"C:\Windows\Fonts\calibrib.ttf"),
        (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ),
    ]

    kandidat_cjk = [
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\YuGothM.ttc",
        r"C:\Windows\Fonts\malgun.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]

    font_utama = None
    for reg_path, bold_path in pasangan_font:
        if os.path.exists(reg_path):
            try:
                pdf.add_font("CleanFont", "", reg_path)
                pdf.add_font(
                    "CleanFont",
                    "B",
                    bold_path if os.path.exists(bold_path) else reg_path,
                )
                font_utama = "CleanFont"
                break
            except Exception:
                continue

    # Tambahkan fallback CJK agar huruf Jepang/Mandarin/Korea tetap tampil rapi
    for cjk_path in kandidat_cjk:
        if os.path.exists(cjk_path):
            try:
                pdf.add_font("CJKFallback", "", cjk_path)
                pdf.add_font("CJKFallback", "B", cjk_path)
                if font_utama:
                    pdf.set_fallback_fonts(["CJKFallback"])
                    return font_utama, True
                return "CJKFallback", True
            except Exception:
                continue

    if font_utama:
        return font_utama, True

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

    pdf = GlossaryPDF()
    pdf.set_auto_page_break(auto=True, margin=22)
    pdf.set_margins(20, 20, 20)
    pdf.add_page()

    font_name, unicode_ready = _setup_font(pdf)
    pdf.footer_font_name = font_name

    # --- KARTU HEADER KUNING-PUTIH MINIMALIS ---
    header_x = 20
    header_y = 20
    header_w = 170
    nama_jurnal = rows[0]["journal_title"] if rows else "Belum ada jurnal aktif"

    # Latar krem gading lembut + border kuning tipis
    pdf.set_fill_color(255, 253, 245)  # #FFFDF5
    pdf.set_draw_color(243, 232, 200)  # #F3E8C8
    pdf.set_line_width(0.35)
    pdf.rect(header_x, header_y, header_w, 29, style="DF")

    # Garis aksen kuning emas di sisi kiri header
    pdf.set_fill_color(234, 179, 8)  # #EAB308
    pdf.rect(header_x, header_y, 3.2, 29, style="F")

    # Label kecil di atas judul
    pdf.set_xy(header_x + 8, header_y + 4)
    pdf.set_font(font_name, "B", 8)
    pdf.set_text_color(161, 98, 7)  # #A16207
    pdf.cell(
        header_w - 12,
        4.5,
        _clean_text("ASISTEN LITERASI JURNAL", unicode_ready),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    # Judul utama
    pdf.set_x(header_x + 8)
    pdf.set_font(font_name, "B", 16)
    pdf.set_text_color(28, 25, 23)  # #1C1917
    pdf.cell(
        header_w - 12,
        8.5,
        _clean_text("Glosarium Kosakata", unicode_ready),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    # Subjudul sumber jurnal
    pdf.set_x(header_x + 8)
    pdf.set_font(font_name, "", 9.5)
    pdf.set_text_color(120, 113, 108)  # #78716C
    ringkas_jurnal = (
        nama_jurnal if len(nama_jurnal) <= 85 else nama_jurnal[:82] + "..."
    )
    pdf.cell(
        header_w - 12,
        6,
        _clean_text(f"Sumber: {ringkas_jurnal}", unicode_ready),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.set_y(header_y + 37)

    # --- JIKA BELUM ADA DATA ---
    if not rows:
        pdf.set_font(font_name, "", 10.5)
        pdf.set_text_color(120, 113, 108)
        pdf.cell(
            0,
            8,
            _clean_text("Belum ada kata yang disimpan untuk jurnal ini.", unicode_ready),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        return bytes(pdf.output())

    # --- DAFTAR KOSAKATA ---
    for idx, r in enumerate(rows, start=1):
        # Pastikan tidak terpotong aneh di akhir halaman
        if pdf.get_y() > 255:
            pdf.add_page()

        # Nomor bernuansa emas + Kata utama arang gelap
        pdf.set_font(font_name, "B", 12)
        pdf.set_text_color(202, 138, 4)  # #CA8A04
        nomor_txt = f"{idx:02d}. "
        lebar_nomor = pdf.get_string_width(nomor_txt) + 1
        pdf.cell(lebar_nomor, 7, nomor_txt)

        pdf.set_text_color(28, 25, 23)  # #1C1917
        pdf.multi_cell(
            0,
            7,
            _clean_text(r["word"], unicode_ready),
            new_x="LMARGIN",
            new_y="NEXT",
        )

        baris_arti = (r["meaning"] or "").splitlines()
        if baris_arti:
            # Baris terjemahan utama (kuning emas hangat)
            pdf.set_x(20 + lebar_nomor)
            pdf.set_font(font_name, "B", 10)
            pdf.set_text_color(161, 98, 7)  # #A16207
            pdf.multi_cell(
                0,
                6,
                _clean_text(baris_arti[0], unicode_ready),
                new_x="LMARGIN",
                new_y="NEXT",
            )

            # Daftar definisi (abu-abu gelap nyaman dibaca)
            if len(baris_arti) > 1:
                pdf.ln(1)
                pdf.set_font(font_name, "", 9.8)
                pdf.set_text_color(68, 64, 60)  # #44403C
                for def_line in baris_arti[1:]:
                    pdf.set_x(20 + lebar_nomor)
                    pdf.multi_cell(
                        0,
                        5.8,
                        _clean_text(def_line, unicode_ready),
                        new_x="LMARGIN",
                        new_y="NEXT",
                    )

        # Garis pemisah krem lembut antar kata
        pdf.ln(4)
        pdf.set_draw_color(243, 232, 200)  # #F3E8C8
        pdf.set_line_width(0.25)
        pdf.line(20, pdf.get_y(), 190, pdf.get_y())
        pdf.ln(5)

    return bytes(pdf.output())