import os, re, datetime as dt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak,
                                Table, TableStyle, Image, KeepTogether, Flowable, NextPageTemplate,
                                CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
from PIL import Image as PILImage

import content1, content2, content3, content4  # noqa: registers weeks
from content1 import UNITS, WEEKS
import appendices as AP

# ------------------------------------------------------------------ fonts
GF = os.environ.get("FONTS_DIR", "/usr/share/fonts/truetype/google-fonts/").rstrip("/") + "/"
CR = GF + "ofl/crimsontext/"
pdfmetrics.registerFont(TTFont("Crimson", CR + "CrimsonText-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Crimson-I", CR + "CrimsonText-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Crimson-B", CR + "CrimsonText-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Crimson-BI", CR + "CrimsonText-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Pop", GF + "Poppins-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Pop-B", GF + "Poppins-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Pop-I", GF + "Poppins-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Pop-M", GF + "Poppins-Medium.ttf"))
pdfmetrics.registerFont(TTFont("Pop-BI", GF + "Poppins-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu", os.environ.get("DEJAVU_TTF", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")))
for fam, r, b, i, bi in [("Crimson", "Crimson", "Crimson-B", "Crimson-I", "Crimson-BI"),
                         ("Pop", "Pop", "Pop-B", "Pop-I", "Pop-BI")]:
    addMapping(fam, 0, 0, r); addMapping(fam, 1, 0, b); addMapping(fam, 0, 1, i); addMapping(fam, 1, 1, bi)

NAVY = colors.HexColor("#1F3A5F"); GOLD = colors.HexColor("#C9A227"); WINE = colors.HexColor("#8C2F39")
OLIVE = colors.HexColor("#5E7F3E"); CREAM = colors.HexColor("#FBF6EC"); SAND = colors.HexColor("#F3E9D2")
INK = colors.HexColor("#2B2B2B"); GREY = colors.HexColor("#7A7A7A"); LIGHT = colors.HexColor("#EEF2F7")
TEAL = colors.HexColor("#2E7D7A"); PLUM = colors.HexColor("#6A4C7D"); PALEGOLD = colors.HexColor("#FBF3DC")
PALEWINE = colors.HexColor("#F7ECEC"); PALEOLIVE = colors.HexColor("#EEF3E8")
UNIT_COL = [NAVY, TEAL, WINE, GOLD, OLIVE, PLUM, colors.HexColor("#4F6D8C"), colors.HexColor("#C46A2B"), WINE]

PW, PH = A4
ML, MR, MT, MB = 20 * mm, 20 * mm, 22 * mm, 20 * mm
FW = PW - ML - MR

# ------------------------------------------------------------------ styles
def S(name, **kw):
    base = dict(fontName="Crimson", fontSize=11.5, leading=15.5, textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)

body = S("body", alignment=TA_JUSTIFY, spaceAfter=6)
body_l = S("body_l")
small = S("small", fontSize=10, leading=13)
smallc = S("smallc", fontSize=9.5, leading=12, alignment=TA_CENTER, textColor=GREY)
cell = S("cell", fontSize=9.8, leading=12.4)
cellb = S("cellb", fontName="Crimson-B", fontSize=9.8, leading=12.4)
cellh = S("cellh", fontName="Pop-B", fontSize=8, leading=10, textColor=colors.white)
h_week_kicker = S("hk", fontName="Pop-B", fontSize=9, leading=12, textColor=GOLD)
h_week = S("H_week", fontName="Pop-B", fontSize=24, leading=28, textColor=NAVY, spaceAfter=2)
h_sub = S("hsub", fontName="Crimson-I", fontSize=15, leading=19, textColor=GREY, spaceAfter=8)
h2 = S("h2", fontName="Pop-B", fontSize=12, leading=16, textColor=NAVY, spaceBefore=10, spaceAfter=5)
h_unit = S("H_unit", fontName="Pop-B", fontSize=30, leading=36, textColor=colors.white, alignment=TA_LEFT)
h_app = S("H_app", fontName="Pop-B", fontSize=20, leading=25, textColor=NAVY, spaceAfter=8)
h_front = S("H_front", fontName="Pop-B", fontSize=22, leading=27, textColor=NAVY, spaceAfter=10)
verse = S("verse", fontName="Crimson-I", fontSize=13.5, leading=18, textColor=INK, alignment=TA_CENTER)
verse_ref = S("vref", fontName="Pop-B", fontSize=9, leading=12, textColor=WINE, alignment=TA_CENTER)
boxt = S("boxt", fontName="Pop-B", fontSize=9.5, leading=12, textColor=NAVY)
quest = S("quest", leftIndent=14, bulletIndent=0, spaceAfter=3)

def arrows(t):
    return (t.replace("→", '<font name="DejaVu" size="8">→</font>')
             .replace("↔", '<font name="DejaVu" size="8">↔</font>')
             .replace("☐", '<font name="DejaVu">☐</font>'))

def P(t, st=body):
    return Paragraph(arrows(t), st)

# ------------------------------------------------------------------ bible links
BOOKS = {
 "Sofonias": "ZEP", "Naum": "NAM", "Ageu": "HAG",
 "2 João": "2JN", "3 João": "3JN", "2Jo": "2JN", "3Jo": "3JN", "2 Tessalonicenses": "2TH", "Obadias": "OBA",
 "Gênesis": "GEN", "Gn": "GEN", "Êxodo": "EXO", "Êx": "EXO", "Levítico": "LEV", "Lv": "LEV", "Números": "NUM", "Nm": "NUM",
 "Deuteronômio": "DEU", "Dt": "DEU", "Josué": "JOS", "Js": "JOS", "Juízes": "JDG", "Jz": "JDG", "Rute": "RUT", "Rt": "RUT",
 "1 Samuel": "1SA", "1Sm": "1SA", "2 Samuel": "2SA", "2Sm": "2SA", "1 Reis": "1KI", "1Rs": "1KI", "2 Reis": "2KI", "2Rs": "2KI",
 "1 Crônicas": "1CH", "2 Crônicas": "2CH", "Esdras": "EZR", "Neemias": "NEH", "Ester": "EST", "Jó": "JOB",
 "Salmo": "PSA", "Salmos": "PSA", "Sl": "PSA", "Provérbios": "PRO", "Pv": "PRO", "Eclesiastes": "ECC", "Ec": "ECC",
 "Cantares": "SNG", "Ct": "SNG", "Isaías": "ISA", "Is": "ISA", "Jeremias": "JER", "Jr": "JER", "Lamentações": "LAM", "Lm": "LAM",
 "Ezequiel": "EZK", "Ez": "EZK", "Daniel": "DAN", "Dn": "DAN", "Oseias": "HOS", "Os": "HOS", "Joel": "JOL", "Jl": "JOL",
 "Amós": "AMO", "Am": "AMO", "Jonas": "JON", "Jn": "JON", "Miqueias": "MIC", "Mq": "MIC", "Habacuque": "HAB",
 "Zacarias": "ZEC", "Zc": "ZEC", "Malaquias": "MAL", "Ml": "MAL",
 "Mateus": "MAT", "Mt": "MAT", "Marcos": "MRK", "Mc": "MRK", "Lucas": "LUK", "Lc": "LUK", "João": "JHN", "Jo": "JHN",
 "Atos": "ACT", "At": "ACT", "Romanos": "ROM", "Rm": "ROM", "1 Coríntios": "1CO", "1Co": "1CO", "2 Coríntios": "2CO", "2Co": "2CO",
 "Gálatas": "GAL", "Gl": "GAL", "Efésios": "EPH", "Ef": "EPH", "Filipenses": "PHP", "Fp": "PHP", "Colossenses": "COL", "Cl": "COL",
 "1 Tessalonicenses": "1TH", "1Ts": "1TH", "2 Tessalonicenses": "2TH", "1 Timóteo": "1TI", "1Tm": "1TI", "2 Timóteo": "2TI", "2Tm": "2TI",
 "Tito": "TIT", "Tt": "TIT", "Filemom": "PHM", "Fm": "PHM", "Hebreus": "HEB", "Hb": "HEB", "Tiago": "JAS", "Tg": "JAS",
 "1 Pedro": "1PE", "1Pe": "1PE", "2 Pedro": "2PE", "2Pe": "2PE", "1 João": "1JN", "1Jo": "1JN", "Judas": "JUD", "Jd": "JUD",
 "Apocalipse": "REV", "Ap": "REV",
}
_book_re = "|".join(sorted((re.escape(b) for b in BOOKS), key=len, reverse=True))
REF_RE = re.compile(r"^\s*(" + _book_re + r")\s+(\d+)")
UNLINKED = []

def url_for(ref):
    m = REF_RE.match(ref)
    if not m:
        UNLINKED.append(ref); return None
    code = BOOKS[m.group(1)]
    ch = m.group(2)
    if code in ("PHM", "JUD", "2JN", "3JN", "OBA"): ch = "1"
    return f"https://www.bible.com/pt/bible/129/{code}.{ch}.NVI"

def linkref(ref, color="#1F3A5F"):
    """Link every reference in a string separated by ';'."""
    out = []
    last_book = None
    for part in ref.split(";"):
        p = part.strip()
        m = REF_RE.match(p)
        u = None
        if m:
            last_book = m.group(1); u = url_for(p)
        elif last_book and re.match(r"^\d+", p):
            u = url_for(f"{last_book} {p}")
        else:
            u = url_for(p)
        if u:
            out.append(f'<a href="{u}" color="{color}"><u>{p}</u></a>')
        else:
            out.append(p)
    return "; ".join(out)

# ------------------------------------------------------------------ dates
START = dt.date(2026, 12, 18)
WD = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
MES = ["", "jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
def wk_start(n): return START + dt.timedelta(days=7 * (n - 1))
def dfmt(d): return f"{d.day:02d}/{d.month:02d}"
def dlong(d): return f"{d.day} {MES[d.month]} {d.year}"

# ------------------------------------------------------------------ flowables
class Anchor(Flowable):
    """Invisible flowable that creates a bookmark, outline entry and TOC entry."""
    def __init__(self, key, title, level=0, toc=True, outline=True):
        super().__init__(); self.key, self.title, self.level, self.toc, self.outline = key, title, level, toc, outline
        self.width = self.height = 0
    def draw(self):
        c = self.canv
        c.bookmarkPage(self.key)
        if self.outline:
            c.addOutlineEntry(self.title, self.key, level=self.level, closed=self.level == 0)

class SetHeader(Flowable):
    def __init__(self, text, color=NAVY):
        super().__init__(); self.text, self.color = text, color; self.width = self.height = 0
    def draw(self):
        self.canv._doctemplate_header = (self.text, self.color)

class UnitBanner(Flowable):
    def __init__(self, unit, color):
        super().__init__(); self.u, self.col = unit, color
        self.width, self.height = FW, 205 * mm
    def draw(self):
        c = self.canv; n, title, sub, a, b, desc = self.u
        c.setFillColor(self.col); c.roundRect(0, 70 * mm, FW, 135 * mm, 6 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white); c.setFont("Pop-B", 13)
        c.drawString(12 * mm, 190 * mm, f"UNIDADE {n}")
        c.setFont("Pop-B", 30); c.drawString(12 * mm, 175 * mm, title)
        c.setFont("Crimson-I", 17); c.drawString(12 * mm, 164 * mm, sub)
        c.setFont("Pop-B", 90); c.setFillColor(colors.Color(1, 1, 1, alpha=0.18))
        c.drawRightString(FW - 10 * mm, 76 * mm, str(n))
        c.setFillColor(colors.white)
        p = Paragraph(desc, S("ud", fontName="Crimson", fontSize=14, leading=19, textColor=colors.white))
        w, h = p.wrap(FW - 24 * mm, 80 * mm); p.drawOn(c, 12 * mm, 150 * mm - h)
        s0, s1 = wk_start(a), wk_start(b) + dt.timedelta(days=7)
        c.setFont("Pop", 10.5)
        c.drawString(12 * mm, 82 * mm, f"Semanas {a} a {b}  ·  {dlong(s0)} a {dlong(s1)}")
        # list of weeks below
        y = 60 * mm
        c.setFillColor(INK)
        for w in WEEKS:
            if a <= w["n"] <= b:
                c.setFont("Pop-B", 10); c.setFillColor(self.col)
                c.drawString(4 * mm, y, f"Semana {w['n']:>2}")
                c.setFont("Crimson", 12.5); c.setFillColor(INK)
                c.drawString(28 * mm, y, f"{w['title']} — {w['sub']}")
                c.linkRect("", f"wk{w['n']}", (0, y - 2, FW, y + 10), relative=1, thickness=0)
                c.setFont("Pop", 8.5); c.setFillColor(GREY)
                c.drawRightString(FW, y, f"encontro {dfmt(wk_start(w['n']) + dt.timedelta(days=7))}")
                y -= 7.3 * mm

class NotesFill(Flowable):
    """Heading + ruled lines filling the rest of the page (nothing if little room)."""
    def __init__(self, title="Anotações da semana", gap=8 * mm, maxh=150 * mm):
        super().__init__(); self.title, self.gap, self.maxh = title, gap, maxh
    def wrap(self, aw, ah):
        self.width = aw
        self.height = min(ah, self.maxh) if ah >= 38 * mm else 0
        return aw, self.height
    def draw(self):
        if self.height <= 0: return
        c = self.canv
        c.setFont("Pop-B", 12); c.setFillColor(NAVY)
        c.drawString(0, self.height - 14, self.title)
        c.setStrokeColor(colors.HexColor("#CFC6B4")); c.setLineWidth(0.5)
        y = self.height - 14 - self.gap
        while y > 4:
            c.line(0, y, self.width, y); y -= self.gap

class Lines(Flowable):
    def __init__(self, n, gap=8 * mm):
        super().__init__(); self.n, self.gap = n, gap; self.width = FW; self.height = n * gap
    def draw(self):
        c = self.canv; c.setStrokeColor(colors.HexColor("#CFC6B4")); c.setLineWidth(0.5)
        for i in range(self.n):
            y = self.height - (i + 1) * self.gap + 2
            c.line(0, y, FW, y)

def fig(name, width=FW, caption=None):
    path = f"fig/{name}.png"
    w, h = PILImage.open(path).size
    img = Image(path, width=width, height=width * h / w)
    items = [img]
    if caption: items.append(P(caption, smallc))
    return KeepTogether(items)

def box(content, bg, border, title=None, title_color=NAVY, pad=8):
    inner = []
    if title: inner.append(Paragraph(title, S("bt", fontName="Pop-B", fontSize=9.5, leading=12, textColor=title_color, spaceAfter=4)))
    inner += content
    t = Table([[inner]], colWidths=[FW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 0.8, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), pad + 2), ("RIGHTPADDING", (0, 0), (-1, -1), pad + 2),
                           ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]))
    return t

def grid(header, rows, widths, head_bg=NAVY, zebra=True, link_cols=(), bold_first=False, fs=None):
    st = cell if fs is None else S("c2", fontSize=fs, leading=fs * 1.27)
    data = [[Paragraph(h, cellh) for h in header]]
    for r in rows:
        line = []
        for j, v in enumerate(r):
            txt = linkref(v) if j in link_cols else v
            line.append(Paragraph(arrows(txt), cellb if (bold_first and j == 0) else st))
        data.append(line)
    t = Table(data, colWidths=widths, repeatRows=1)
    sty = [("BACKGROUND", (0, 0), (-1, 0), head_bg), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#D8CFBE")),
           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if zebra:
        for i in range(1, len(data)):
            if i % 2 == 0: sty.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F8F3E8")))
    t.setStyle(TableStyle(sty))
    return t

# ------------------------------------------------------------------ doc
class Book(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=A4, leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
                         title="Conhecendo Jesus: 52 semanas a dois",
                         author="Plano de discipulado", subject="Plano de leitura bíblica e discipulado para casais",
                         creator="Conhecendo Jesus")
        fr = Frame(ML, MB, FW, PH - MT - MB, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [fr], onPage=self.cover),
                               PageTemplate("normal", [fr], onPage=self.plain, onPageEnd=self.deco),
                               PageTemplate("plain", [fr], onPage=self.plain)])
    def afterFlowable(self, f):
        if isinstance(f, Anchor) and f.toc:
            self.notify("TOCEntry", (f.level, f.title, self.page, f.key))
    def plain(self, c, d):
        c.saveState(); c.setFillColor(CREAM); c.rect(0, 0, PW, PH, fill=1, stroke=0); c.restoreState()
    def deco(self, c, d):
        c.saveState()
        hdr = getattr(c, "_doctemplate_header", ("Conhecendo Jesus", NAVY))
        c.setFillColor(hdr[1]); c.rect(0, PH - 8 * mm, PW, 8 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white); c.setFont("Pop-M", 8)
        c.drawString(ML, PH - 5.4 * mm, hdr[0])
        c.drawRightString(PW - MR, PH - 5.4 * mm, "Conhecendo Jesus · 52 semanas a dois")
        c.setFillColor(GREY); c.setFont("Pop", 8.5)
        c.drawCentredString(PW / 2, 10 * mm, str(d.page))
        c.setFont("Pop", 7.5)
        c.drawRightString(PW - MR, 10 * mm, "Sumário")
        c.linkRect("", "sumario", (PW - MR - 15 * mm, 8 * mm, PW - MR, 13 * mm), relative=0, thickness=0)
        c.drawString(ML, 10 * mm, "Calendário")
        c.linkRect("", "calendario", (ML, 8 * mm, ML + 17 * mm, 13 * mm), relative=0, thickness=0)
        c.restoreState()
    def cover(self, c, d):
        c.saveState()
        c.setFillColor(NAVY); c.rect(0, 0, PW, PH, fill=1, stroke=0)
        c.setStrokeColor(GOLD); c.setLineWidth(1.2)
        c.rect(12 * mm, 12 * mm, PW - 24 * mm, PH - 24 * mm, fill=0, stroke=1)
        c.setLineWidth(0.4); c.rect(14 * mm, 14 * mm, PW - 28 * mm, PH - 28 * mm, fill=0, stroke=1)
        # cross
        cx, cy = PW / 2, PH - 85 * mm
        c.setFillColor(GOLD)
        c.rect(cx - 3 * mm, cy - 30 * mm, 6 * mm, 50 * mm, fill=1, stroke=0)
        c.rect(cx - 16 * mm, cy + 4 * mm, 32 * mm, 6 * mm, fill=1, stroke=0)
        # rays
        c.setStrokeColor(colors.Color(0.79, 0.64, 0.15, alpha=0.35)); c.setLineWidth(0.6)
        import math
        for k in range(36):
            a = math.radians(k * 10)
            c.line(cx + math.cos(a) * 30 * mm, cy + 7 * mm + math.sin(a) * 30 * mm,
                   cx + math.cos(a) * 45 * mm, cy + 7 * mm + math.sin(a) * 45 * mm)
        c.setFillColor(colors.white); c.setFont("Pop-B", 40)
        c.drawCentredString(PW / 2, PH - 150 * mm, "Conhecendo Jesus")
        c.setFont("Crimson-I", 20); c.setFillColor(GOLD)
        c.drawCentredString(PW / 2, PH - 162 * mm, "52 semanas de leitura, meditação e conversa a dois")
        c.setFillColor(colors.white); c.setFont("Pop", 11)
        c.drawCentredString(PW / 2, PH - 180 * mm, "Um plano de discipulado para quem está começando a caminhar com Cristo")
        c.drawCentredString(PW / 2, PH - 187 * mm, "e para quem deseja caminhar ao seu lado")
        c.setFont("Pop-B", 12); c.setFillColor(GOLD)
        c.drawCentredString(PW / 2, PH - 207 * mm, "18 de dezembro de 2026  —  17 de dezembro de 2027")
        if getattr(d, "edition", None):
            c.setFont("Pop", 10.5); c.setFillColor(colors.white)
            c.drawCentredString(PW / 2, PH - 217 * mm, d.edition)
        c.setFont("Crimson-I", 13); c.setFillColor(colors.white)
        c.drawCentredString(PW / 2, 62 * mm, "“E o Verbo se fez carne, e habitou entre nós.”  João 1.14")
        c.setFont("Pop", 10)
        c.drawCentredString(PW / 2, 40 * mm, "Este livro pertence a  ______________________  e  ______________________")
        c.restoreState()

story = []
A = story.append

# ------------------------------------------------------------------ cover
A(NextPageTemplate("normal")); A(Spacer(1, 1)); A(PageBreak())

# ------------------------------------------------------------------ carta
A(SetHeader("Uma palavra antes de começar")); A(Anchor("carta", "Carta pastoral", 0))
A(P("Uma palavra antes de começar", h_front))
carta = [
"Querido irmão, querida irmã,",
"Que alegria saber que vocês decidiram caminhar juntos com a Palavra de Deus! Poucas coisas são tão bonitas quanto ver alguém conhecendo Jesus pela primeira vez, e poucas coisas são tão sábias quanto um casal decidir colocar Cristo no centro desde cedo.",
"Este livro foi preparado como um caminho de um ano inteiro. Ele começa no Natal, quando celebramos que Deus veio até nós, passa pela Páscoa exatamente na semana da cruz e da ressurreição, chega a Pentecostes no domingo em que a Igreja lembra a descida do Espírito, e termina às portas do Natal seguinte. Não por acaso: a fé cristã é uma história, e queremos que vocês a vivam no ritmo do calendário cristão.",
"O objetivo não é apenas acumular informações sobre a Bíblia. Jesus disse que a vida eterna é <i>conhecer</i> o Pai e o Filho (João 17.3), e na Bíblia conhecer é sempre relacional: envolve a mente, o coração e a vida. Por isso cada semana tem doutrina sólida (para a mente), meditação e oração (para o coração) e desafios práticos e situações reais (para a vida). Vocês vão aprender o que Jesus ensinou, o que Ele fez por nós e o que Ele faria no nosso lugar.",
"Este livro segue a fé cristã histórica na sua expressão reformada, a mesma confessada pelas igrejas presbiterianas (Confissão de Fé de Westminster, 1647) e batistas reformadas (Confissão Batista de Londres, 1689): a autoridade suprema das Escrituras, a soberania de Deus, a salvação somente pela graça, somente pela fé, somente em Cristo, para a glória somente de Deus. Ao longo do texto, há referências a essas confissões e ao Breve Catecismo, e o apêndice J mostra onde cada tema aparece nelas. No único ponto em que presbiterianos e batistas reformados divergem de forma clara (quem deve ser batizado e de que forma), as duas posições são apresentadas com respeito, na semana 20. Em temas como os detalhes do fim dos tempos, apresentamos o que é comum a todos e deixamos o restante para o ensino da sua igreja.",
"Algumas orientações pastorais: leiam com paciência e sem pressa; anotem as dúvidas, elas são bem-vindas; não se comparem um com o outro, porque cada um tem o seu ritmo; e, por favor, não façam esta caminhada isolados. Este livro não substitui a igreja local, o pastor, o pequeno grupo e um casal mais maduro que possa acompanhá-los.",
"Oro para que, daqui a um ano, vocês possam dizer como os discípulos de Emaús: “Porventura não ardia em nós o nosso coração quando, pelo caminho, nos falava, e quando nos abria as Escrituras?” (Lucas 24.32).",
"Com carinho pastoral e em oração por vocês,",
"<i>Seu pastor e companheiro de caminhada</i>",
]
for t in carta: A(P(t))
A(PageBreak())

# ------------------------------------------------------------------ como usar
A(SetHeader("Como usar este livro")); A(Anchor("comousar", "Como usar este livro", 0))
A(P("Como usar este livro", h_front))
A(P("Cada semana tem o mesmo ritmo: <b>sete dias de leitura pessoal</b>, de <b>sexta a quinta-feira</b>, e um <b>encontro a dois</b> na <b>sexta-feira seguinte</b>. A semana 1 começa hoje, sexta-feira, 18 de dezembro de 2026, e o primeiro encontro é na sexta-feira de Natal, 25 de dezembro. No mesmo dia do encontro já começa a leitura da semana seguinte."))
A(fig("ritmo", width=FW * 0.62))
A(P("O que você encontra em cada semana", h2))
for t in [
 "<b>Versículo-chave:</b> para memorizar, citado no texto clássico de João Ferreira de Almeida. Todos aparecem reunidos no apêndice G.",
 "<b>Para começar:</b> um texto de ensino, com a doutrina explicada de forma simples e com referências bíblicas. Leiam no primeiro dia (sexta).",
 "<b>Conexões Antigo ↔ Novo Testamento:</b> como a promessa e o cumprimento se encaixam. Toda referência é um link: toque nela para abrir o texto na Bíblia (bible.com, tradução NVI; dá para trocar a tradução lá).",
 "<b>Leitura diária:</b> sete textos, um por dia, com data, título e uma pergunta para meditar. Marque o quadradinho ao concluir.",
 "<b>O que Jesus faria?</b> uma situação real e como Jesus agiria, a partir do que Ele fez e ensinou nos Evangelhos.",
 "<b>Doutrina em uma frase:</b> o resumo da semana para guardar na mente.",
 "<b>Para o encontro de sexta:</b> perguntas para a conversa a dois, um desafio prático e uma oração.",
 "<b>Mapas, gráficos e tabelas</b> aparecem nas semanas em que ajudam a entender o tema. Há um índice deles no sumário."]:
    A(P("• " + t, S("li", leftIndent=10, firstLineIndent=-8, spaceAfter=3)))
A(P("O método diário em 4 passos (de 15 a 20 minutos)", h2))
A(grid(["Passo", "O que fazer", "Pergunta-guia"], [
 ["1. Ler", "Leia o texto do dia devagar, de preferência duas vezes e, se possível, em voz alta.", "O que o texto diz?"],
 ["2. Entender", "Observe quem fala, para quem, por quê. O que o texto revela sobre Deus? Sobre o ser humano? Sobre Jesus?", "O que o texto significa?"],
 ["3. Aplicar", "Responda à pergunta do dia por escrito, em uma ou duas frases.", "O que devo crer, mudar ou fazer?"],
 ["4. Orar", "Transforme o que você leu em oração: louvor, confissão, gratidão, pedido.", "O que vou dizer a Deus?"]],
 [26 * mm, 100 * mm, FW - 126 * mm], bold_first=True))
A(Spacer(1, 6))
A(P("Roteiro sugerido para o encontro de sexta (cerca de 1 hora)", h2))
A(grid(["Tempo", "Momento", "Como fazer"], [
 ["5 min", "Abertura", "Uma oração curta pedindo que o Espírito Santo ilumine a conversa."],
 ["5 min", "Versículo-chave", "Cada um recita o versículo da semana de memória (ajudem-se!)."],
 ["15 min", "O que Deus me mostrou", "Cada um compartilha uma ou duas anotações da semana."],
 ["20 min", "Perguntas do encontro", "Conversem a partir das perguntas. Não é prova: é diálogo."],
 ["5 min", "O que Jesus faria?", "Leiam a situação e pensem em situações parecidas da vida de vocês."],
 ["10 min", "Desafio e oração", "Combinem o desafio prático e orem um pelo outro usando a oração da semana."]],
 [20 * mm, 42 * mm, FW - 62 * mm], bold_first=True))
A(Spacer(1, 8))
A(box([P("Se perderem um dia, não desanimem: retomem no dia seguinte. Se perderem uma semana inteira, sigam com a semana do calendário e recuperem a outra quando puderem. O objetivo é constância, não perfeição. A graça de Deus vale também para planos de leitura!", body_l)],
      PALEGOLD, GOLD, title="Uma palavra de graça"))
A(PageBreak())

# ------------------------------------------------------------------ sumario
A(SetHeader("Sumário")); A(Anchor("sumario", "Sumário", 0, toc=False))
A(P("Sumário", h_front))
toc = TableOfContents()
toc.levelStyles = [S("t0", fontName="Pop-B", fontSize=10.5, leading=15, textColor=NAVY, spaceBefore=6),
                   S("t1", fontName="Crimson", fontSize=11, leading=14, leftIndent=14)]
toc.dotsMinLevel = 0
A(toc)
A(PageBreak())

# ------------------------------------------------------------------ calendario
A(SetHeader("Calendário do ano")); A(Anchor("calendario", "Calendário das 52 semanas", 0))
A(P("Calendário das 52 semanas", h_front))
A(P("Toque no número da semana para ir direto a ela. As datas especiais do ano cristão estão marcadas.", small))
A(Spacer(1, 4))
special = {1: "Natal (25/12)", 2: "Ano Novo (01/01)", 14: "Domingo de Ramos (21/03)", 15: "Sexta da Paixão (26/03) e Páscoa (28/03)",
           21: "Ascensão (06/05)", 22: "Pentecostes (16/05)", 52: "Natal logo depois (25/12/2027)"}
rows = []
for w in WEEKS:
    n = w["n"]; s0 = wk_start(n); s1 = s0 + dt.timedelta(days=6); enc = s0 + dt.timedelta(days=7)
    unit = next(u for u in UNITS if u[3] <= n <= u[4])
    rows.append([f'<a href="#wk{n}" color="#1F3A5F"><b>{n}</b></a>', f"{unit[0]}",
                 f'<a href="#wk{n}" color="#2B2B2B">{w["title"]}</a>', f"{dfmt(s0)} a {dfmt(s1)}",
                 f"{dfmt(enc)}/{enc.year % 100}", special.get(n, "")])
A(grid(["Sem.", "Un.", "Tema", "Leitura (sex–qui)", "Encontro (sex)", "Data especial"], rows,
       [12 * mm, 10 * mm, 62 * mm, 30 * mm, 25 * mm, FW - 139 * mm], fs=9.4))
A(PageBreak())

# ------------------------------------------------------------------ weeks
FIGCAP = {"mapa": "Mapa esquemático da terra de Israel no tempo de Jesus. Veja também o mapa da Galileia na semana 12.",
          "biblioteca": "Os 66 livros da Bíblia agrupados por tipo. As abreviações são as usadas nas Bíblias em português.",
          "trindade": "A Trindade: o mesmo Deus em três Pessoas.",
          "grande_historia": "A Grande História: Criação, Queda, Redenção, Consumação.",
          "linha_tempo": "Onde cada personagem se encaixa na história. Veja também o apêndice A (profecias).",
          "tabernaculo": "Planta simplificada do Tabernáculo.",
          "mapa_galileia": "A região onde Jesus passou a maior parte do seu ministério.",
          "semana_santa": "A última semana de Jesus, dia a dia.",
          "ponte": "Use este desenho para explicar o Evangelho em uma folha de papel ou num guardanapo.",
          "fruto": "O fruto do Espírito, com um texto bíblico ligado a cada aspecto."}
FIG_TITLES = {"mapa": "Mapa: Israel no tempo de Jesus", "biblioteca": "Gráfico: a biblioteca bíblica",
              "trindade": "Diagrama: a Trindade", "grande_historia": "Diagrama: a Grande História",
              "linha_tempo": "Linha do tempo da Bíblia", "tabernaculo": "Planta do Tabernáculo",
              "mapa_galileia": "Mapa: a Galileia", "semana_santa": "Quadro: a Semana Santa",
              "ponte": "Diagrama: a Ponte (o Evangelho)", "fruto": "Diagrama: o fruto do Espírito"}
FIG_INDEX = []

def week_pages(w):
    n = w["n"]; unit = next(u for u in UNITS if u[3] <= n <= u[4]); col = UNIT_COL[unit[0] - 1]
    s0 = wk_start(n); enc = s0 + dt.timedelta(days=7)
    out = []
    out.append(SetHeader(f"Semana {n} · Unidade {unit[0]}: {unit[1]}", col))
    out.append(Anchor(f"wk{n}", f"Semana {n} — {w['title']}", 1))
    out.append(P(f"SEMANA {n}  ·  UNIDADE {unit[0]}: {unit[1].upper()}", S("k", fontName="Pop-B", fontSize=9, leading=12, textColor=col)))
    out.append(P(w["title"], h_week))
    out.append(P(w["sub"], h_sub))
    info = Table([[P(f"<b>Leitura:</b> sexta {dfmt(s0)} a quinta {dfmt(s0 + dt.timedelta(days=6))}/{(s0 + dt.timedelta(days=6)).year}", S("i1", fontName="Pop", fontSize=8.6, leading=11, textColor=INK)),
                   P(f"<b>Encontro a dois:</b> sexta-feira, {dlong(enc)}", S("i2", fontName="Pop", fontSize=8.6, leading=11, textColor=INK, alignment=2))]],
                 colWidths=[FW / 2, FW / 2])
    info.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.2, col), ("LINEBELOW", (0, 0), (-1, 0), 0.4, col),
                              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    out.append(info); out.append(Spacer(1, 8))
    out.append(box([P(f"“{w['key_text']}”", verse), Spacer(1, 4),
                    P(linkref(w["key_ref"], "#8C2F39") + "  ·  VERSÍCULO PARA MEMORIZAR", verse_ref)],
                   PALEGOLD, GOLD, pad=10))
    out.append(Spacer(1, 4))
    out.append(P("Para começar", h2))
    for para in w["intro"]:
        out.append(P(para))
    if w.get("fig"):
        out.append(Spacer(1, 4))
        out.append(Anchor(f"fig_{w['fig']}", FIG_TITLES[w["fig"]], 2, toc=False, outline=False))
        FIG_INDEX.append((w["fig"], n))
        wid = FW * (0.72 if w["fig"] in ("mapa", "trindade", "fruto") else 1.0)
        out.append(fig(w["fig"], width=wid, caption=FIGCAP[w["fig"]]))
    if w.get("table"):
        title, header, rows = w["table"]
        ncol = len(header)
        if ncol == 4 and header[0] == "Nº":
            widths = [9 * mm, 52 * mm, 42 * mm, FW - 103 * mm]
        elif ncol == 3:
            widths = [FW * 0.30, FW * 0.33, FW * 0.37]
        elif ncol == 5:
            widths = [18 * mm, 34 * mm, 36 * mm, 34 * mm, FW - 122 * mm]
        elif ncol == 4:
            widths = [34 * mm, 34 * mm, FW - 98 * mm, 30 * mm]
        else:
            widths = [FW / 2, FW / 2]
        lc = (ncol - 1,) if header[-1] in ("Texto", "Texto ligado") else ()
        out.append(Spacer(1, 4))
        out.append(KeepTogether([P(title, h2), grid(header, rows, widths, head_bg=col, bold_first=True, link_cols=lc)]))
    # connections
    rows = [[linkref(a), linkref(b), c] for a, b, c in w["links"]]
    out.append(KeepTogether([P("Conexões Antigo ↔ Novo Testamento", h2),
                             grid(["Antigo Testamento", "Novo Testamento", "A conexão"], rows,
                                  [38 * mm, 40 * mm, FW - 78 * mm], head_bg=col)]))
    # daily
    drows = []
    for i, (ref, ttl, q) in enumerate(w["days"]):
        d = s0 + dt.timedelta(days=i)
        drows.append([f'<font name="DejaVu" size="11">☐</font>', f"<b>Dia {i+1}</b><br/>{WD[d.weekday()]} {dfmt(d)}",
                      f"<b>{linkref(ref)}</b>", f"<b>{ttl}{'' if ttl[-1] in '?!' else '.'}</b> {q}"])
    tbl = Table([[Paragraph(h, cellh) for h in ["", "Dia", "Leitura", "Tema e pergunta para meditar"]]] +
                [[Paragraph(arrows(c), cell) for c in r] for r in drows],
                colWidths=[7 * mm, 20 * mm, 36 * mm, FW - 63 * mm], repeatRows=1)
    sty = [("BACKGROUND", (0, 0), (-1, 0), col), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#D8CFBE")),
           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    for i in range(1, 8):
        if i % 2 == 0: sty.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F8F3E8")))
    tbl.setStyle(TableStyle(sty))
    out.append(KeepTogether([P("Leitura diária", h2), tbl]))
    out.append(Spacer(1, 8))
    sit, resp = w["jesus"]
    out.append(KeepTogether(box([P(f"<b>Situação:</b> {sit}", body_l), Spacer(1, 3), P(resp, body)],
                                PALEOLIVE, OLIVE, title="O QUE JESUS FARIA?", title_color=OLIVE)))
    out.append(Spacer(1, 8))
    out.append(KeepTogether(box([P(w["doctrine"], S("doc", fontName="Crimson-B", fontSize=12.5, leading=16.5, textColor=NAVY))],
                                LIGHT, NAVY, title="DOUTRINA EM UMA FRASE")))
    qs = [P(f"{i+1}. {q}", S("q", leftIndent=12, firstLineIndent=-12, spaceAfter=3)) for i, q in enumerate(w["questions"])]
    out.append(KeepTogether([P(f"Para o encontro de sexta, {dfmt(enc)}", h2)] + qs))
    out.append(Spacer(1, 4))
    out.append(KeepTogether(box([P(w["challenge"], body_l)], PALEWINE, WINE, title="DESAFIO DA SEMANA", title_color=WINE)))
    out.append(Spacer(1, 8))
    out.append(KeepTogether([P("Oração", h2), P(f"<i>{w['prayer']}</i>", body)]))
    out.append(Spacer(1, 6)); out.append(NotesFill())
    out.append(PageBreak())
    return out

for u in UNITS:
    n, title, sub, a, b, desc = u
    col = UNIT_COL[n - 1]
    A(SetHeader(f"Unidade {n}: {title}", col))
    A(Anchor(f"unit{n}", f"Unidade {n} — {title}", 0))
    A(UnitBanner(u, col)); A(PageBreak())
    for w in WEEKS:
        if a <= w["n"] <= b:
            story.extend(week_pages(w))

# ------------------------------------------------------------------ appendices
def app_head(key, title, toc_title):
    A(SetHeader("Apêndices", NAVY)); A(Anchor(key, toc_title, 0)); A(P(title, h_app))

app_head("apA", "A · Profecias do Antigo Testamento cumpridas em Jesus", "Apêndice A — Profecias cumpridas em Jesus")
A(P("Os autores do NT viam em Jesus o cumprimento de muitas promessas e figuras do AT. Abaixo, algumas das mais citadas. Toque nas referências para ler.", body))
A(grid(["Profecia", "Antigo Testamento", "Cumprimento"], AP.PROFECIAS, [FW * 0.42, FW * 0.29, FW * 0.29], link_cols=(1, 2)))
A(PageBreak())
app_head("apB", "B · Os “Eu Sou” de Jesus", "Apêndice B — Os “Eu Sou” de Jesus")
A(P("No Evangelho de João, Jesus usa a expressão “Eu sou” (em grego, <i>egō eimi</i>) ecoando o nome de Deus revelado a Moisés (Êxodo 3.14). Cada título revela algo do que Ele é para nós.", body))
A(grid(["Declaração", "Texto", "O que significa", "Raiz no AT"], AP.EU_SOU, [48 * mm, 22 * mm, FW - 118 * mm, 48 * mm],
       link_cols=(1,), bold_first=True))
A(Spacer(1, 14))
app_head("apC", "C · As principais parábolas de Jesus", "Apêndice C — As parábolas de Jesus")
A(grid(["Parábola", "Onde está", "Ensino central"], AP.PARABOLAS, [55 * mm, 52 * mm, FW - 107 * mm], link_cols=(1,), bold_first=True))
A(PageBreak())
app_head("apD", "D · Os milagres de Jesus", "Apêndice D — Os milagres de Jesus")
A(P("Os milagres agrupados pelo tipo de poder que revelam: sobre a natureza, a doença, os demônios e a morte (veja a semana 13).", body))
A(grid(["Tipo", "Milagre", "Texto"], [[t, m, r] for t, m, r in AP.MILAGRES], [28 * mm, 80 * mm, FW - 108 * mm], link_cols=(2,)))
A(PageBreak())
app_head("apE", "E · Pequeno glossário da fé cristã", "Apêndice E — Glossário")
for term, d in AP.GLOSSARIO:
    A(P(f"<b>{term}.</b> {d}", S("g", spaceAfter=5)))
A(PageBreak())
app_head("apF", "F · Livros e recursos recomendados", "Apêndice F — Livros e recursos recomendados")
A(P("Além da Bíblia, estes livros clássicos e acessíveis ajudam a entender Jesus com o coração e com a mente. Sugestão: escolham um para ler juntos a cada trimestre, um capítulo por semana, em paralelo ao plano.", body))
A(grid(["Livro", "Autor", "Por que ler"], [[a, b, c] for a, b, c in AP.LIVROS], [52 * mm, 34 * mm, FW - 86 * mm], bold_first=True))
A(Spacer(1, 8))
A(Spacer(1, 4)); A(P(AP.LIVROS_NOTA, small)); A(Spacer(1, 6))
A(grid(["Recurso", "Para quê"], [[a, b] for a, b in AP.EXTRAS], [52 * mm, FW - 52 * mm], bold_first=True))
A(Spacer(1, 6))
A(P("Sugestão de leitura em paralelo: 1º trimestre, <i>O que é o Evangelho?</i>; 2º trimestre, <i>Tudo pela Graça</i>; 3º trimestre, <i>Conhecendo Deus</i>; 4º trimestre, <i>O Peregrino</i>.", small))
A(PageBreak())
app_head("apG", "G · Os 52 versículos para memorizar", "Apêndice G — Os 52 versículos para memorizar")
A(P("Revise um por dia. Toque no número da semana para voltar a ela.", small))
for w in WEEKS:
    A(P(f'<a href="#wk{w["n"]}" color="#8C2F39"><b>{w["n"]}.</b></a> <b>{linkref(w["key_ref"])}</b> — <i>{w["key_text"]}</i>',
        S("vm", fontSize=10.3, leading=13.2, leftIndent=16, firstLineIndent=-16, spaceAfter=4)))
A(PageBreak())
app_head("apH", "H · Como explicar o Evangelho em 5 minutos", "Apêndice H — Como explicar o Evangelho")
A(fig("ponte", width=FW))
for t in ["<b>1. Deus nos ama e nos criou para Ele.</b> “Porque Deus amou o mundo de tal maneira...” (João 3.16).",
          "<b>2. O pecado nos separa de Deus.</b> “Todos pecaram e destituídos estão da glória de Deus” (Romanos 3.23); “o salário do pecado é a morte” (Romanos 6.23a).",
          "<b>3. Nossos esforços não constroem a ponte.</b> “Pela graça sois salvos... não vem das obras” (Efésios 2.8-9).",
          "<b>4. Jesus é a ponte.</b> Ele morreu em nosso lugar e ressuscitou (1 Pedro 3.18; 1 Coríntios 15.3-4). “Ninguém vem ao Pai senão por mim” (João 14.6).",
          "<b>5. Precisamos atravessar: arrependimento e fé.</b> “A todos quantos o receberam deu-lhes o poder de serem feitos filhos de Deus” (João 1.12; Romanos 10.9).",
          "<b>6. Chame ao arrependimento e à fé, com delicadeza.</b> Não há uma fórmula ou oração que salve por si mesma: quem salva é Cristo, recebido pela fé que o próprio Deus concede. Por isso, anuncie com clareza, ore pela pessoa, convide-a a ler um Evangelho com você e a ir à igreja, e confie no Espírito, que dá vida a quem quer (João 3.8; 1 Coríntios 3.6)."]:
    A(P(t, S("ev", spaceAfter=5)))
A(PageBreak())
app_head("apI", "I · Nossa jornada: pedidos e respostas de oração", "Apêndice I — Diário de oração do casal")
A(grid(["Data", "Pedido", "Resposta / Data"], [["", "", ""] for _ in range(22)], [24 * mm, 86 * mm, FW - 110 * mm], zebra=True))
A(PageBreak())
app_head("apJ", "J · Raízes reformadas: o que este livro confessa", "Apêndice J — Raízes reformadas: solas, catecismo e confissões")
A(P("Os reformadores do século XVI resumiram a fé bíblica em cinco expressões latinas, as <b>cinco solas</b>. Elas atravessam todo este livro:", body))
A(grid(["Sola", "Significado", "Em uma frase", "Texto", "Semanas"], AP.SOLAS,
       [30 * mm, 34 * mm, FW - 112 * mm, 24 * mm, 24 * mm], link_cols=(3,), bold_first=True))
A(Spacer(1, 10))
A(P("Perguntas do Breve Catecismo de Westminster", h2))
A(P("O Breve Catecismo (1647) é usado há quase quatro séculos por presbiterianos, e o Catecismo Batista de Benjamin Keach (1693), revisado por Spurgeon, traz perguntas quase idênticas. Abaixo, uma seleção em tradução livre, ligada às semanas do plano. Sugestão: memorizem uma pergunta e resposta por encontro.", small))
A(Spacer(1, 4))
A(grid(["Nº", "Pergunta", "Resposta", "Semana"],
       [[str(q), p, r, f'<a href="#wk{w}" color="#8C2F39">{w}</a>'] for q, p, r, w in AP.CATECISMO],
       [10 * mm, 48 * mm, FW - 74 * mm, 16 * mm], bold_first=False))
A(Spacer(1, 10))
A(KeepTogether([P("Onde cada tema aparece nas confissões", h2),
   P("Capítulos da Confissão de Fé de Westminster (CFW, presbiteriana) e da Confissão Batista de Londres de 1689 (CFB, batista reformada) que correspondem aos temas estudados. Elas são quase idênticas na maior parte dos capítulos.", small),
   Spacer(1, 4),
   grid(["Tema", "Semanas", "CFW cap.", "CFB 1689 cap."], AP.CONFISSOES, [FW - 84 * mm, 34 * mm, 24 * mm, 26 * mm], bold_first=True)]))
A(PageBreak())
A(SetHeader("Fim da jornada", GOLD)); A(Anchor("fim", "Concluímos a jornada", 0))
A(Spacer(1, 30 * mm))
A(P("Concluímos a jornada", S("fimT", fontName="Pop-B", fontSize=26, leading=32, textColor=NAVY, alignment=TA_CENTER)))
A(Spacer(1, 6))
A(P("“Combati o bom combate, acabei a carreira, guardei a fé.” 2 Timóteo 4.7", S("fv", fontName="Crimson-I", fontSize=15, leading=20, alignment=TA_CENTER, textColor=WINE)))
A(Spacer(1, 16))
A(P("Nós completamos as 52 semanas de leitura, meditação e conversa, de 18 de dezembro de 2026 a 17 de dezembro de 2027, e damos graças a Deus por tudo o que Ele fez em nós e entre nós.",
    S("fx", fontSize=13, leading=18, alignment=TA_CENTER)))
A(Spacer(1, 30 * mm))
sig = Table([["______________________________", "______________________________"],
             [P("Assinatura", smallc), P("Assinatura", smallc)]], colWidths=[FW / 2, FW / 2])
sig.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
A(sig)
A(Spacer(1, 20 * mm))
A(P("Soli Deo gloria", S("sdg", fontName="Pop-B", fontSize=12, leading=16, alignment=TA_CENTER, textColor=GOLD)))

# index of figures inserted into TOC as extra flowable after TOC? Add as page after sumario:
def figure_index():
    rows = [[f'<a href="#fig_{k}" color="#1F3A5F">{FIG_TITLES[k]}</a>', f'<a href="#wk{n}" color="#2B2B2B">Semana {n}</a>']
            for k, n in FIG_INDEX]
    rows += [['<a href="#apA" color="#1F3A5F">Tabela: profecias cumpridas</a>', "Apêndice A"],
             ['<a href="#apB" color="#1F3A5F">Tabela: os “Eu Sou” de Jesus</a>', "Apêndice B"],
             ['<a href="#apC" color="#1F3A5F">Tabela: parábolas</a>', "Apêndice C"],
             ['<a href="#apD" color="#1F3A5F">Tabela: milagres</a>', "Apêndice D"]]
    return rows

# build twice: first pass collects FIG_INDEX; then rebuild story with index inserted
def build():
    # pre-compute FIG_INDEX order from WEEKS
    idx = [(w["fig"], w["n"]) for w in WEEKS if w.get("fig")]
    seen = []
    rows = [[f'<a href="#fig_{k}" color="#1F3A5F">{FIG_TITLES[k]}</a>', f'<a href="#wk{n}" color="#2B2B2B">Semana {n}</a>'] for k, n in idx]
    extra = [["Tabela: os Dez Mandamentos", 8], ["Tabela: o Tabernáculo aponta para Cristo", 9], ["Tabela: cinco imagens da cruz", 15],
             ["Tabela: o Pai Nosso como roteiro", 23], ["Tabela: o que Jesus faria? (situações)", 30], ["Tabela: a armadura de Deus", 47],
             ["Tabela: do Jardim à Cidade", 50]]
    rows += [[f'<a href="#wk{n}" color="#1F3A5F">{t}</a>', f'<a href="#wk{n}" color="#2B2B2B">Semana {n}</a>'] for t, n in extra]
    rows += [['<a href="#apA" color="#1F3A5F">Tabela: profecias cumpridas em Jesus</a>', "Apêndice A"],
             ['<a href="#apB" color="#1F3A5F">Tabela: os “Eu Sou” de Jesus</a>', "Apêndice B"],
             ['<a href="#apC" color="#1F3A5F">Tabela: as parábolas</a>', "Apêndice C"],
             ['<a href="#apD" color="#1F3A5F">Tabela: os milagres</a>', "Apêndice D"]]
    # insert after TOC page break
    i = next(k for k, f in enumerate(story) if isinstance(f, TableOfContents))
    block = [PageBreak(), SetHeader("Sumário"), Anchor("figuras", "Índice de mapas, gráficos e tabelas", 0),
             P("Mapas, gráficos e tabelas", h_front),
             grid(["Recurso visual", "Onde está"], rows, [FW * 0.72, FW * 0.28])]
    for j, f in enumerate(block):
        story.insert(i + 1 + j, f)
    doc = Book("Conhecendo_Jesus_52_semanas.pdf")
    doc.multiBuild(story)

if __name__ == "__main__":
    build()
    print("unlinked:", sorted(set(UNLINKED)))
