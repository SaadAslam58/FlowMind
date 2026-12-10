"""Small python-docx toolkit that copies the course template's look."""
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x17, 0x36, 0x5D)
BLUE = RGBColor(0x2F, 0x55, 0x97)
GREY = RGBColor(0x5B, 0x65, 0x73)
FONT = "Arial"


def _font(run, size=None, bold=None, color=None, italic=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    if size: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if italic is not None: run.font.italic = italic
    if color is not None: run.font.color.rgb = color
    return run


def shade(cell, hex_fill):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def borders(table, color="C9D3E0"):
    tblPr = table._element.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def field(paragraph, instr, placeholder="", size=None, bold=None, color=None):
    """Insert a Word field (PAGE, NUMPAGES, TOC ...)."""
    def r(tag, **attrs):
        run = paragraph.add_run()
        el = OxmlElement(tag)
        for k, v in attrs.items(): el.set(qn(k), v)
        run._element.append(el)
        _font(run, size, bold, color)
        return run
    r("w:fldChar", **{"w:fldCharType": "begin"})
    run = paragraph.add_run(); _font(run, size, bold, color)
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "
    run._element.append(it)
    r("w:fldChar", **{"w:fldCharType": "separate"})
    _font(paragraph.add_run(placeholder), size, bold, color)
    r("w:fldChar", **{"w:fldCharType": "end"})


class Report:
    def __init__(self):
        self.doc = Document()
        self.fig_n = {}
        self.tab_n = {}
        self.chapter = 0
        d = self.doc
        sec = d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(1.8)
        sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(1.9)
        sec.header_distance = sec.footer_distance = Cm(0.8)
        st = d.styles
        n = st["Normal"]; n.font.name = FONT; n.font.size = Pt(10)
        n.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        n.paragraph_format.space_after = Pt(6); n.paragraph_format.line_spacing = 1.15
        for name, size, color, before, after in (("Heading 1", 16, NAVY, 0, 10), ("Heading 2", 12, BLUE, 12, 4), ("Heading 3", 11, BLUE, 8, 3)):
            h = st[name]; h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = color
            h.font.italic = False
            h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT); h.element.rPr.rFonts.set(qn("w:ascii"), FONT); h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
            for t in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                h.element.rPr.rFonts.attrib.pop(qn(t), None)
            h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.keep_with_next = True
        for name in ("Figure Caption", "Table Caption"):
            s = st.add_style(name, 1); s.base_style = st["Normal"]
            s.font.size = Pt(9); s.font.bold = True; s.font.color.rgb = NAVY
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            s.paragraph_format.space_before = Pt(3); s.paragraph_format.space_after = Pt(9)
        st["Table Caption"].paragraph_format.keep_with_next = True
        # update fields (TOC, page numbers) when the file is opened in Word
        upd = OxmlElement("w:updateFields"); upd.set(qn("w:val"), "true")
        d.settings.element.append(upd)
        self._header_footer(sec)

    def _header_footer(self, sec):
        sec.different_first_page_header_footer = True
        hp = sec.header.paragraphs[0]
        _font(hp.add_run("SOFTWARE ENGINEERING PROJECT DOCUMENTATION"), 7.5, True, NAVY)
        self._rule(hp, "bottom")
        fp = sec.footer.paragraphs[0]
        fp.paragraph_format.tab_stops.add_tab_stop(Cm(17.4), 2)  # right tab
        _font(fp.add_run("FlowMind: Slides to Study Notes — Software Engineering Project Report"), 7.5, None, GREY)
        _font(fp.add_run("\tPage "), 7.5, None, GREY)
        field(fp, "PAGE", "1", 7.5, None, GREY)
        _font(fp.add_run(" of "), 7.5, None, GREY)
        field(fp, "NUMPAGES", "1", 7.5, None, GREY)
        self._rule(fp, "top")

    @staticmethod
    def _rule(p, side):
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "4"); e.set(qn("w:color"), "C9D3E0")
        bdr.append(e); pPr.append(bdr)

    # ---------------------------------------------------------- text
    def page_break(self):
        self._break = True        # the next heading starts on a new page (no empty break paragraphs)

    def chapter_title(self, text, intro=None, numbered=True):
        if numbered:
            self.chapter += 1
        h = self.doc.add_heading(text.upper(), level=1)
        h.paragraph_format.page_break_before = True
        self._break = False
        if intro:
            self.para(intro, italic=True, color=GREY)
        return h

    def front_title(self, text):
        """Front-matter heading: same look, but not in the TOC."""
        p = self.doc.add_paragraph()
        _font(p.add_run(text.upper()), 16, True, NAVY)
        if getattr(self, "_break", False):
            p.paragraph_format.page_break_before = True
            self._break = False
        p.paragraph_format.space_after = Pt(10)
        return p

    def h2(self, text):
        return self.doc.add_heading(text, level=2)

    def h3(self, text):
        return self.doc.add_heading(text, level=3)

    def para(self, text, bold=False, italic=False, color=None, align=None, size=None, after=None):
        p = self.doc.add_paragraph()
        self._rich(p, text, bold, italic, color, size)
        if align == "center": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if align == "justify": p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if after is not None: p.paragraph_format.space_after = Pt(after)
        return p

    def _rich(self, p, text, bold=False, italic=False, color=None, size=None):
        # **bold** segments inside text
        parts = text.split("**")
        for i, part in enumerate(parts):
            if part:
                _font(p.add_run(part), size, bold or (i % 2 == 1), color, italic)

    def bullets(self, items, style="List Bullet"):
        for it in items:
            p = self.doc.add_paragraph(style=style)
            self._rich(p, it)
            p.paragraph_format.space_after = Pt(2)
        self.doc.paragraphs[-1].paragraph_format.space_after = Pt(6)

    def numbered(self, items):
        self.bullets(items, "List Number")

    # ---------------------------------------------------------- tables & figures
    def table(self, caption, headers, rows, widths=None, size=8.5):
        ch = self.chapter
        self.tab_n[ch] = self.tab_n.get(ch, 0) + 1
        label = f"Table {ch}.{self.tab_n[ch]}" if ch else f"Table {self.tab_n[ch]}"
        if caption:
            self.doc.add_paragraph(f"{label}: {caption}", style="Table Caption")
        t = self.doc.add_table(rows=1, cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        borders(t)
        for i, h in enumerate(headers):
            c = t.rows[0].cells[i]; shade(c, "17365D")
            p = c.paragraphs[0]; _font(p.add_run(h), size, True, RGBColor(255, 255, 255))
        trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        for r_i, row in enumerate(rows):
            cells = t.add_row().cells
            for i, val in enumerate(row):
                c = cells[i]
                if r_i % 2 == 1: shade(c, "F3F6FA")
                lines = str(val).split("\n")
                p = c.paragraphs[0]
                for j, line in enumerate(lines):
                    if j: p = c.add_paragraph()
                    self._rich(p, line, size=size)
                    p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.05
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return label

    def figure(self, path, caption, width_cm=17.0):
        ch = self.chapter
        self.fig_n[ch] = self.fig_n.get(ch, 0) + 1
        label = f"Figure {ch}.{self.fig_n[ch]}"
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(path, width=Cm(width_cm))
        self.doc.add_paragraph(f"{label}: {caption}", style="Figure Caption")
        return label

    def appendix_figure(self, path, caption, letter, width_cm=17.0):
        key = "A" + letter
        self.fig_n[key] = self.fig_n.get(key, 0) + 1
        label = f"Figure {letter}.{self.fig_n[key]}"
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(path, width=Cm(width_cm))
        self.doc.add_paragraph(f"{label}: {caption}", style="Figure Caption")
        return label

    def toc(self, instr, placeholder):
        p = self.doc.add_paragraph()
        field(p, instr, placeholder, 10)

    def note_box(self, text):
        t = self.doc.add_table(rows=1, cols=1); borders(t, "C9D3E0")
        c = t.rows[0].cells[0]; shade(c, "F3F6FA")
        self._rich(c.paragraphs[0], text, italic=True, color=GREY, size=9)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def save(self, path):
        self.doc.save(path)
