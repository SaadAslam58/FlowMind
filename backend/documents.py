"""Reading and writing documents.

- pdf_text():   the text inside an uploaded PDF (pypdf), so the AI can turn it into notes.
                (PowerPoint files are read in the browser instead, see frontend/src/lib/read-slides.ts:
                that way big slide decks never have to be uploaded.)
- notes_pdf():  study notes as a clean A4 PDF to download or print.

The PDF uses the built-in Helvetica font, which only has Latin letters. Text is cleaned with pdf_safe()
first: curly quotes and dashes become plain ones, and characters the font cannot draw (for example Arabic
script) are left out. The AI is asked to write Arabic terms in Latin letters (e.g. "Tawhid") for this reason.
"""

import io
import re
import unicodedata
from datetime import date
from typing import Any

from fpdf import FPDF
from fpdf.enums import XPos, YPos
from pypdf import PdfReader
from pypdf.errors import PdfReadError

MAX_PAGES = 300

INK = (29, 27, 22)
MUTED = (110, 104, 92)
ACCENT = (232, 93, 47)     # the app's orange
LINE = (230, 225, 214)
MARKER = (255, 236, 150)   # highlighter yellow

_REPLACEMENTS = {
    "‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
    "…": "...", "•": "-", " ": " ", "→": "->", "←": "<-", "≤": "<=",
    "≥": ">=", "×": "x", "−": "-", "ﬁ": "fi", "ﬂ": "fl",
}


def pdf_safe(text: str) -> str:
    """Text the built-in PDF font can draw (Latin-1). Other characters are dropped."""
    for bad, good in _REPLACEMENTS.items():
        text = text.replace(bad, good)
    text = unicodedata.normalize("NFKC", text)
    text = text.encode("latin-1", "ignore").decode("latin-1")
    text = re.sub(r"\s*\(\s*\)", "", text)          # brackets that only held dropped characters
    return re.sub(r"[ \t]{2,}", " ", text)


def pdf_text(data: bytes) -> str:
    """All text in a PDF, page by page. Raises ValueError if it isn't a readable PDF."""
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise ValueError("This PDF is password-protected. Remove the password and try again.")
        pages = [page.extract_text() or "" for page in reader.pages[:MAX_PAGES]]
    except PdfReadError as error:
        raise ValueError("This file isn't a readable PDF.") from error
    return "\n\n".join(f"Page {n}:\n{p.strip()}" for n, p in enumerate(pages, start=1) if p.strip())


class _NotesPDF(FPDF):
    def __init__(self, course: str):
        super().__init__(format="A4")
        self.course = pdf_safe(course)
        self.set_margins(20, 20, 20)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*ACCENT)
        self.cell(0, 6, "FlowMind", new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f"{self.course}  |  {date.today().strftime('%d %b %Y')}", align="R",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(*LINE)
        self.line(self.l_margin, self.get_y() + 1, self.w - self.r_margin, self.get_y() + 1)
        self.ln(7)

    def footer(self):
        self.set_y(-13)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f"Page {self.page_no()} of {{nb}}", align="C")

    def write_block(self, text: str, size: float = 11, style: str = "", color=INK, height: float = 6):
        self.set_font("Helvetica", style, size)
        self.set_text_color(*color)
        self.multi_cell(0, height, pdf_safe(text), align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def heading(self, text: str):
        self.ln(3)
        self.write_block(text, size=13, style="B", color=ACCENT, height=8)

    def bullet(self, text: str, marker: str = "-"):
        self.set_font("Helvetica", "", 11)
        self.set_text_color(*INK)
        self.cell(6, 6, marker, new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.multi_cell(0, 6, pdf_safe(text), align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def notes_pdf(notes: dict[str, Any], course: str, source_name: str) -> bytes:
    """Study notes (title, summary, sections, key_terms, exam_tips) as an A4 PDF."""
    pdf = _NotesPDF(course)
    pdf.add_page()

    pdf.write_block(notes["title"], size=20, style="B", height=9)
    pdf.write_block(f"Study notes made by FlowMind from {source_name}", size=9, color=MUTED, height=5)
    pdf.ln(4)

    # Summary in a highlighted box
    pdf.set_fill_color(*MARKER)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*INK)
    pdf.multi_cell(0, 6, pdf_safe(notes["summary"]), align="L", fill=True, padding=3,
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    for section in notes.get("sections", []):
        pdf.heading(section["heading"])
        for point in section.get("points", []):
            pdf.bullet(point)

    if notes.get("key_terms"):
        pdf.heading("Key terms")
        for item in notes["key_terms"]:
            pdf.write_block(item["term"], style="B")
            pdf.write_block(item["definition"], color=MUTED)
            pdf.ln(1)

    if notes.get("exam_tips"):
        pdf.heading("Exam tips")
        for number, tip in enumerate(notes["exam_tips"], start=1):
            pdf.bullet(tip, marker=f"{number}.")

    return bytes(pdf.output())
