"""DThU slide builder - Truong Dai hoc Dong Thap (Dong Thap University).

  python3 dthu_deck.py spec.json out.pptx [logo.png]

Logo: 3rd arg, else ./dthu_logo.png, else decoded from ./dthu_logo.b64.
spec.json = {"footer": "www.dthu.edu.vn", "page_numbers": true, "slides": [ {...}, ... ]}
Each slide has "type" + fields (see SLIDE TYPES in SKILL.md). Text fields accept
"\n" for line breaks and **bold** markup. Every slide may carry "notes".
"""
import base64, json, os, re, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

# ---------- brand tokens ----------
BLUE = "0E7FC3"      # DThU primary blue (frame, bars, titles)
SKY = "049DE0"       # light brand blue (gradient, highlights)
NAVY = "0B4F7C"      # deep blue for strong text / badges
RED = "DB2927"       # DThU red (logo, "DONG THAP UNIVERSITY") - accent only
INK = "1B1B27"       # big headings on cover
TEXT = "3C3939"      # body text
MUTED = "6B7280"     # captions
LINE = "E2E8F0"      # divider under title
CARD = "EEF3F9"      # soft card fill
CARD2 = "E1E7F0"     # stronger card fill
STROKE = "C6D3E3"    # card outline
WHITE = "FFFFFF"
SERIF = "Times New Roman"
SANS = "Arial"

W, H = 13.333, 7.5


def rgb(h):
    return RGBColor.from_string(h)


# ---------- low-level helpers ----------
def box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=0.75, radius=None, shadow=False):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
    else:
        s.line.fill.background()
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    st = s._element.find(qn("p:style"))  # drop theme style: no inherited shadow/outline
    if st is not None:
        s._element.remove(st)
    sp = s._element.spPr
    ef = etree.SubElement(sp, qn("a:effectLst"))
    if shadow:
        sh = etree.SubElement(ef, qn("a:outerShdw"), blurRad="76200", dist="25400", dir="5400000", algn="t", rotWithShape="0")
        c = etree.SubElement(sh, qn("a:srgbClr"), val="0B4F7C")
        etree.SubElement(c, qn("a:alpha"), val="16000")
    s.text_frame.text = ""
    return s


def add_runs(p, line, size, color, bold=False, italic=False, font=SERIF):
    parts = re.split(r"\*\*", line)
    for j, chunk in enumerate(parts):
        if not chunk:
            continue
        r = p.add_run(); r.text = chunk
        f = r.font; f.size = Pt(size); f.name = font; f.color.rgb = rgb(color)
        f.bold = bold or (j % 2 == 1); f.italic = italic
        rpr = r._r.get_or_add_rPr()
        for tag in ("a:ea", "a:cs"):
            e = rpr.find(qn(tag))
            if e is None:
                e = etree.SubElement(rpr, qn(tag))
            e.set("typeface", font)


def text(slide, x, y, w, h, content, size=16, color=TEXT, bold=False, italic=False, align="l",
         anchor="t", font=SERIF, spacing=1.15, bullet=None, gap=4, inset=0.05):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(inset))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    lines = content if isinstance(content, list) else str(content).split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT, "j": PP_ALIGN.JUSTIFY}[align]
        p.line_spacing = spacing
        if i:
            p.space_before = Pt(gap)
        if bullet:
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.28)))); pPr.set("indent", str(int(-Inches(0.28))))
            bc = etree.SubElement(pPr, qn("a:buClr")); etree.SubElement(bc, qn("a:srgbClr"), val=BLUE)
            etree.SubElement(pPr, qn("a:buFont"), typeface="Arial")
            etree.SubElement(pPr, qn("a:buChar"), char=bullet)
        add_runs(p, line, size, color, bold, italic, font)
    return tb


def picture(slide, path, x, y, w, h, mode="contain"):
    iw, ih = Image.open(path).size
    if mode == "contain":
        r = min(w / iw, h / ih); pw, ph = iw * r, ih * r
        return slide.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    fr, ir = w / h, iw / ih
    if ir > fr:
        c = (1 - fr / ir) / 2; pic.crop_left = pic.crop_right = c
    else:
        c = (1 - ir / fr) / 2; pic.crop_top = pic.crop_bottom = c
    return pic


def gradient(shape, c1, c2, angle=45):
    shape.fill.gradient(); shape.fill.gradient_angle = angle
    st = shape.fill.gradient_stops
    st[0].color.rgb = rgb(c1); st[0].position = 0
    st[1].color.rgb = rgb(c2); st[1].position = 1.0


# ---------- frames ----------
class Deck:
    def __init__(self, spec, logo):
        self.spec = spec; self.logo = logo
        self.prs = Presentation(); self.prs.slide_width = Inches(W); self.prs.slide_height = Inches(H)
        self.blank = self.prs.slide_layouts[6]; self.n = 0

    def new(self):
        self.n += 1
        return self.prs.slides.add_slide(self.blank)

    def page_no(self, s, dark=False):
        if self.spec.get("page_numbers", True):
            text(s, 12.05, 6.62, 0.75, 0.4, str(self.n), 15, INK, bold=True, align="r", anchor="m")

    def cover_frame(self, s, with_name=True):
        """Blue gradient frame + white card + building-window dot motif + logo + school name."""
        bg = box(s, 0, 0, W, H); gradient(bg, BLUE, SKY, 35)
        # lighter blue blocks in frame (echo of the patterned original)
        for (x, y, w, h) in [(0, 0, 2.2, 0.42), (9.6, 7.08, 3.73, 0.42), (12.98, 0.8, 0.35, 2.4), (0, 4.6, 0.42, 2.9)]:
            box(s, x, y, w, h, fill="1592D3")
        box(s, 0.42, 0.42, 12.53, 6.66, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.02, shadow=True)
        for x0 in ((0.75, 11.55) if with_name else (11.55,)):  # pale "building window" motif
            for r in range(8):
                for c in range(5):
                    box(s, x0 + c * 0.2, 2.2 + r * 0.5, 0.1, 0.22, fill="EEF4FB", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        if with_name:
            s.shapes.add_picture(self.logo, Inches(W / 2 - 0.62), Inches(0.55), Inches(1.24), Inches(1.24))
            text(s, 3.2, 1.83, 6.93, 0.36, "TRƯỜNG ĐẠI HỌC ĐỒNG THÁP", 17, BLUE, bold=True, align="c", font=SANS, inset=0)
            text(s, 3.2, 2.16, 6.93, 0.34, "DONG THAP UNIVERSITY", 16, RED, bold=True, align="c", font=SANS, inset=0)
            box(s, W / 2 - 0.75, 2.5, 1.5, 0.03, fill=RED)

    def content_frame(self, s, title):
        """White slide: left/right blue bars, footer bar with URL, logo top-right, title + divider."""
        box(s, 0, 0, 0.16, 2.02, fill=BLUE)
        box(s, 13.04, 1.69, 0.29, 5.81, fill=BLUE)
        f = box(s, 0, 7.2, 11.31, 0.3); gradient(f, BLUE, "1592D3", 0)
        text(s, 0.25, 7.2, 4, 0.3, self.spec.get("footer", "www.dthu.edu.vn"), 11, WHITE, font=SANS, anchor="m", inset=0)
        s.shapes.add_picture(self.logo, Inches(11.68), Inches(0.14), Inches(1.36), Inches(1.36))
        if title is not None:
            text(s, 0.52, 0.5, 10.9, 0.8, title, 29, BLUE, bold=True, anchor="b", spacing=1.0)
            box(s, 0.56, 1.36, 10.75, 0.02, fill=LINE)
            box(s, 0.56, 1.335, 0.9, 0.06, fill=BLUE)  # short accent on the divider
        self.page_no(s)

    # ---------- slide types ----------
    def cover(self, d):
        s = self.new(); self.cover_frame(s)
        y = 2.75
        if d.get("kicker"):
            text(s, 2.2, y, 8.93, 0.45, d["kicker"], 20, INK, bold=True, align="c"); y += 0.5
        text(s, 1.6, y, 10.13, 0.95, d["title"], 32, INK, bold=True, align="c", anchor="m", spacing=1.0); y += 1.0
        if d.get("subtitle"):
            text(s, 1.6, y, 10.13, 0.7, d["subtitle"], 16, NAVY, bold=True, align="c", spacing=1.05); y += 0.8
        if d.get("info"):
            text(s, 2.2, max(y, 5.05), 8.93, 1.6, d["info"], 18, TEXT, align="c", gap=6)
        self.page_no(s)
        return s

    def members(self, d):
        s = self.new(); self.cover_frame(s)
        has_img = bool(d.get("image"))
        cx, cw = (1.9, 7.6) if has_img else (2.2, 8.93)
        text(s, cx, 2.7, cw, 0.5, d.get("title", "THÀNH VIÊN NHÓM"), 20, INK, bold=True, align="c")
        rows = d["members"]
        y = 3.35; step = min(0.62, 3.3 / max(len(rows), 1))
        for i, m in enumerate(rows):
            box(s, cx + 0.3, y + 0.08, 0.36, 0.36, fill=BLUE if i else RED, shape=MSO_SHAPE.OVAL)
            text(s, cx + 0.3, y + 0.08, 0.36, 0.36, str(i + 1), 12, WHITE, bold=True, align="c", anchor="m", font=SANS, inset=0)
            text(s, cx + 0.85, y, cw - 1.0, 0.52, m, 18, TEXT, anchor="m")
            y += step
        if has_img:
            picture(s, d["image"], 9.55, 2.0, 3.1, 4.8)
        self.page_no(s)
        return s

    def section(self, d):
        s = self.new(); self.cover_frame(s, with_name=False)
        s.shapes.add_picture(self.logo, Inches(0.95), Inches(0.85), Inches(1.0), Inches(1.0))
        text(s, 2.1, 2.2, 3.2, 2.2, d.get("number", ""), 110, BLUE, bold=True, align="r", anchor="m", spacing=0.9)
        box(s, 5.55, 2.45, 0.06, 1.75, fill=RED)
        text(s, 5.85, 2.3, 6.2, 1.2, d["title"], 34, INK, bold=True, anchor="b", spacing=1.0)
        if d.get("subtitle"):
            text(s, 5.85, 3.55, 6.2, 0.8, d["subtitle"], 18, TEXT)
        self.page_no(s)
        return s

    def bullets(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        has_img = bool(d.get("image"))
        w = 7.0 if has_img else 10.6
        y = 1.65
        if d.get("lead"):
            text(s, 0.6, y, w, 0.9, d["lead"], 18, NAVY, italic=True); y += 0.85
        text(s, 0.6, y, w, 5.4 - (y - 1.65), d["items"], d.get("size", 19), TEXT, bullet="➢", gap=8)
        if has_img:
            picture(s, d["image"], 7.9, 1.65, 4.95, 5.3)
        return s

    def two_columns(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        has_img = bool(d.get("image"))
        cw = 3.75 if has_img else 5.2
        for i, col in enumerate(d["columns"][:2]):
            x = 0.6 + i * (cw + 0.35)
            text(s, x, 1.65, cw, 0.45, col["heading"], 18, NAVY, bold=True)
            box(s, x + 0.05, 2.1, 0.6, 0.04, fill=BLUE)
            text(s, x, 2.25, cw, 4.7, col["items"], d.get("size", 16), TEXT, bullet="➢", gap=6)
        if has_img:
            picture(s, d["image"], 8.95, 1.7, 3.95, 5.2)
        return s

    def cards(self, d):
        """Stacked cards with blue left bar: [{"title","body"}], 2-4 items; optional image right."""
        s = self.new(); self.content_frame(s, d["title"])
        items = d["items"]; has_img = bool(d.get("image"))
        w = 8.1 if has_img else 11.0
        gap = 0.2; h = min(1.6, (5.35 - gap * (len(items) - 1)) / len(items))
        y = 1.68
        for it in items:
            box(s, 0.56, y, w, h, fill=WHITE, line=STROKE, shadow=True)
            box(s, 0.56, y, 0.09, h, fill=BLUE)
            text(s, 0.85, y + 0.12, w - 0.45, 0.4, it["title"], 17, INK, bold=True)
            text(s, 0.85, y + 0.52, w - 0.45, h - 0.6, it["body"], 14.5, TEXT, spacing=1.2)
            y += h + gap
        if has_img:
            picture(s, d["image"], 8.95, 1.7, 3.95, 5.2)
        return s

    def grid(self, d):
        """Grid of soft cards: 2-6 items {"title","body","icon"?}; cols default 2 (<=4 items) or 3."""
        s = self.new(); self.content_frame(s, d["title"])
        items = d["items"]; n = len(items)
        cols = d.get("cols", 2 if n <= 4 else 3); rows = -(-n // cols)
        gx, gy = 0.3, 0.3; top = 1.7
        bottom = 6.95 - (0.6 if d.get("note") else 0)
        cw = (11.9 - 0.56 - gx * (cols - 1)) / cols; ch = (bottom - top - gy * (rows - 1)) / rows
        for i, it in enumerate(items):
            x = 0.56 + (i % cols) * (cw + gx); y = top + (i // cols) * (ch + gy)
            box(s, x, y, cw, ch, fill=CARD, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
            tx = x + 0.25
            if it.get("icon"):
                box(s, x + 0.22, y + 0.2, 0.5, 0.5, fill=BLUE, shape=MSO_SHAPE.OVAL)
                text(s, x + 0.22, y + 0.2, 0.5, 0.5, it["icon"], 15, WHITE, bold=True, align="c", anchor="m", font=SANS, inset=0)
                tx = x + 0.88
            text(s, tx, y + 0.18, cw - (tx - x) - 0.15, 0.55, it["title"], 17, NAVY, bold=True, anchor="m")
            text(s, x + 0.25, y + 0.8, cw - 0.45, ch - 0.9, it["body"], d.get("size", 15), TEXT, spacing=1.2,
                 bullet="➢" if "\n" in it["body"] or d.get("bullets") else None)
        if d.get("note"):
            text(s, 0.56, 6.45, 11.3, 0.45, d["note"], 17, TEXT, italic=True, align="c")
        return s

    def steps(self, d):
        """Numbered process columns: 2-5 items {"title","body"}; optional image left."""
        s = self.new(); self.content_frame(s, d["title"])
        items = d["items"]; n = len(items); has_img = bool(d.get("image"))
        x0 = 4.4 if has_img else 0.7; span = 12.55 - x0
        gap = 0.22; w = (span - gap * (n - 1)) / n
        cpl = max(8, w * 7.5)  # rough chars per line at 15pt
        est = max(len(it["title"]) // int(cpl) + 1 for it in items) * 0.35 + \
              max(sum(len(l) // int(cpl) + 1 for l in it["body"].split("\n")) for it in items) * 0.32
        ch = min(4.55, max(2.6, 1.55 + est))
        for i, it in enumerate(items):
            x = x0 + i * (w + gap)
            box(s, x, 2.25, w, ch, fill=WHITE, line=STROKE, shadow=True)
            box(s, x, 2.25, w, 0.09, fill=NAVY if i % 2 else BLUE)
            box(s, x + w / 2 - 0.34, 1.86, 0.68, 0.68, fill=BLUE, shape=MSO_SHAPE.OVAL, line=WHITE, lw=2)
            text(s, x + w / 2 - 0.34, 1.86, 0.68, 0.68, str(i + 1), 20, WHITE, bold=True, align="c", anchor="m", font=SANS, inset=0)
            text(s, x + 0.15, 2.7, w - 0.3, 0.75, it["title"], 16, INK, bold=True, align="c", anchor="m")
            text(s, x + 0.2, 3.5, w - 0.35, ch - 1.3, it["body"], d.get("size", 15), TEXT, spacing=1.2,
                 bullet="➢" if d.get("bullets", True) else None)
        if has_img:
            picture(s, d["image"], 0.6, 1.8, 3.5, 4.9)
        return s

    def table(self, d):
        """{"title","header":[...],"rows":[[...]],"widths":[in...]?, "image"?: left diagram}."""
        s = self.new(); self.content_frame(s, d["title"])
        has_img = bool(d.get("image"))
        x = 5.0 if has_img else 0.6; w = 12.75 - x
        rows = [d["header"]] + d["rows"]
        rh = min(0.75, 5.2 / len(rows))
        shp = s.shapes.add_table(len(rows), len(d["header"]), Inches(x), Inches(1.7), Inches(w), Inches(rh * len(rows)))
        tbl = shp.table
        tblPr = tbl._tbl.tblPr
        sid = tblPr.find(qn("a:tableStyleId"))
        if sid is not None:
            sid.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # No Style, Table Grid
        widths = d.get("widths") or [w / len(d["header"])] * len(d["header"])
        for j, cw in enumerate(widths):
            tbl.columns[j].width = Inches(cw)
        for i, row in enumerate(rows):
            tbl.rows[i].height = Inches(rh)
            for j, val in enumerate(row):
                c = tbl.cell(i, j); c.fill.solid()
                c.fill.fore_color.rgb = rgb(BLUE if i == 0 else ("F3F6FB" if i % 2 else "E4ECF6"))
                c.margin_left = c.margin_right = Inches(0.1); c.margin_top = c.margin_bottom = Inches(0.05)
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = c.text_frame; tf.word_wrap = True
                tf.paragraphs[0].text = ""
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER if i == 0 else PP_ALIGN.LEFT
                add_runs(p, str(val), 16 if i == 0 else d.get("size", 14), WHITE if i == 0 else TEXT, bold=(i == 0 or (j == 0 and d.get("bold_first_col", True))))
        if has_img:
            picture(s, d["image"], 0.55, 1.7, 4.2, 5.2)
        return s

    def image(self, d):
        """Full-width figure (diagram/ERD/screenshot) + optional caption."""
        s = self.new(); self.content_frame(s, d["title"])
        cap = d.get("caption")
        picture(s, d["image"], 0.6, 1.6, 12.2, 5.0 if cap else 5.45)
        if cap:
            text(s, 0.6, 6.68, 11.2, 0.4, cap, 13, MUTED, italic=True, align="c")
        return s

    def image_text(self, d):
        """Diagram/illustration on one side + labelled points on the other. side: left|right."""
        s = self.new(); self.content_frame(s, d["title"])
        left = d.get("side", "left") == "left"
        ix, tx = (0.6, 7.05) if left else (7.0, 0.6)
        picture(s, d["image"], ix, 1.65, 5.95, 5.3)
        y = 1.8; pts = d["points"]; step = min(1.35, 5.1 / len(pts))
        for p in pts:
            box(s, tx, y + 0.08, 0.14, 0.14, fill=RED if p is pts[0] else BLUE, shape=MSO_SHAPE.OVAL)
            text(s, tx + 0.3, y - 0.05, 5.3, 0.45, p["title"], 17, INK, bold=True)
            text(s, tx + 0.3, y + 0.38, 5.3, step - 0.45, p["body"], 15, TEXT, spacing=1.15)
            y += step
        return s

    def stats(self, d):
        """2-4 big numbers {"value","label"}."""
        s = self.new(); self.content_frame(s, d["title"])
        items = d["items"]; n = len(items); gap = 0.3
        w = (11.9 - 0.56 - gap * (n - 1)) / n
        for i, it in enumerate(items):
            x = 0.56 + i * (w + gap)
            box(s, x, 2.0, w, 3.6, fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
            box(s, x + w / 2 - 0.5, 2.0, 1.0, 0.07, fill=RED if i == 0 else BLUE)
            text(s, x + 0.1, 2.45, w - 0.2, 1.4, it["value"], 54, BLUE, bold=True, align="c", anchor="m", spacing=0.9)
            text(s, x + 0.25, 3.95, w - 0.5, 1.5, it["label"], 16, TEXT, align="c")
        if d.get("note"):
            text(s, 0.56, 6.0, 11.3, 0.6, d["note"], 16, TEXT, italic=True, align="c")
        return s

    def references(self, d):
        """{"title","groups":[{"heading","items":[...]}]} - IEEE style lines, *italic* not parsed."""
        s = self.new(); self.content_frame(s, d.get("title", "Tài liệu tham khảo"))
        lines = []
        for g in d["groups"]:
            lines.append(f"**{g['heading']}**")
            lines += g["items"]
        text(s, 0.65, 1.6, 11.2, 5.45, lines, d.get("size", 14), "1F1F1F", spacing=1.2, gap=5)
        return s

    def thanks(self, d):
        s = self.new(); self.content_frame(s, None)
        has_img = bool(d.get("image"))
        x = 4.6 if has_img else 1.6; w = 7.2 if has_img else 10.1
        text(s, x, 0.95, w, 0.9, d.get("title", "Cảm ơn Thầy Cô và các bạn!"), 34, INK, bold=True, align="c", anchor="m")
        box(s, x + w / 2 - 0.6, 1.9, 1.2, 0.05, fill=RED)
        if d.get("message"):
            text(s, x, 2.05, w, 1.0, d["message"], 18, TEXT, align="c")
        links = d.get("links", [])
        cols = 2 if len(links) > 1 else 1; cw = (w - 0.3 * (cols - 1)) / cols
        for i, l in enumerate(links):
            cx = x + (i % cols) * (cw + 0.3); cy = 3.35 + (i // cols) * 1.2
            box(s, cx, cy, cw, 1.0, fill=CARD, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
            box(s, cx, cy + 0.15, 0.07, 0.7, fill=BLUE)
            text(s, cx + 0.25, cy + 0.08, cw - 0.4, 0.42, l["label"], 16, NAVY, bold=True)
            text(s, cx + 0.25, cy + 0.5, cw - 0.4, 0.42, l["value"], 13, TEXT)
        if has_img:
            picture(s, d["image"], 0.45, 1.55, 3.95, 5.4)
        return s

    def build(self, out):
        for i, sd in enumerate(self.spec["slides"], 1):
            fn = getattr(self, sd["type"], None)
            if fn is None or sd["type"].startswith("_") or sd["type"] in ("build", "new", "page_no"):
                sys.exit(f"slide {i}: unknown type {sd['type']!r}")
            s = fn(sd)
            if sd.get("notes"):
                s.notes_slide.notes_text_frame.text = sd["notes"]
        self.prs.save(out)
        print(f"saved {out}: {self.n} slides")


def find_logo(arg):
    if arg and os.path.exists(arg):
        return arg
    if os.path.exists("dthu_logo.png"):
        return "dthu_logo.png"
    if os.path.exists("dthu_logo.b64"):
        data = base64.b64decode("".join(open("dthu_logo.b64").read().split()))
        open("dthu_logo.png", "wb").write(data)
        return "dthu_logo.png"
    sys.exit("Logo not found: pass logo.png or put dthu_logo.b64 next to the script")


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    Deck(spec, find_logo(sys.argv[3] if len(sys.argv) > 3 else None)).build(sys.argv[2])
