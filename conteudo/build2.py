"""Segunda edição: textos bíblicos impressos (Bíblia Livre), NT em um ano, revisões pastorais e anotações preenchíveis."""
import re, datetime as dt, os
import build as B
from build import (S, P, NAVY, GOLD, WINE, OLIVE, CREAM, SAND, INK, GREY, LIGHT, TEAL, PLUM, PALEGOLD, PALEWINE,
                   PALEOLIVE, UNIT_COL, FW, mm, colors, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether,
                   Flowable, CondPageBreak, NextPageTemplate, TableOfContents, Anchor, SetHeader, UnitBanner, grid, box,
                   fig, linkref, arrows, wk_start, dfmt, dlong, WD, body, body_l, small, smallc, cell, cellb, cellh, h2,
                   h_week, h_sub, h_front, h_app, verse, verse_ref, TA_CENTER, TA_JUSTIFY, Book)
from reportlab.platypus.flowables import BalancedColumns
from content1 import UNITS, WEEKS
import appendices as AP, extras as EX, catecismo as CAT, ntplan, bible, musicas as MU, vozes as VZ
import dias_a, dias_b, dias_c, dias_d
DIAS = {**dias_a.C, **dias_b.C, **dias_c.C, **dias_d.C}
assert len(DIAS) == 52 and all(len(v) == 7 for v in DIAS.values()), [k for k, v in DIAS.items() if len(v) != 7]

# ------------------------------------------------------------------ reviews
def parse_blocks(path):
    out = {}
    if not os.path.exists(path): return out
    t = open(path).read()
    for m in re.finditer(r"^### SEMANA (\d+)\s*\n(.*?)(?=^### SEMANA |\Z)", t, re.S | re.M):
        out[int(m.group(1))] = m.group(2)
    return out

DISC = {}
for n, blk in parse_blocks("reviews/discipulador.md").items():
    d = {"termos": re.findall(r"^- ([^:\n]+):\s*(.+)$", blk.split("COMECANDO:")[0], re.M)}
    for k in ["COMECANDO", "ILUSTRACAO", "PERGUNTA", "RESPOSTA"]:
        m = re.search(rf"^{k}:\s*(.+)$", blk, re.M); d[k] = m.group(1).strip() if m else ""
    DISC[n] = d
CAS = {}
for n, blk in parse_blocks("reviews/casais.md").items():
    d = {}
    for k in ["DOIS", "EXERCICIO"]:
        m = re.search(rf"^{k}:\s*(.+)$", blk, re.M); d[k] = m.group(1).strip() if m else ""
    CAS[n] = d
TEO = {}
for n, blk in parse_blocks("reviews/teologo.md").items():
    lk = []
    for m in re.finditer(r"^- AT:\s*(.+?)\s*\|\s*NT:\s*(.+?)\s*\|\s*(.+)$", blk, re.M):
        lk.append((m.group(1).strip(), m.group(2).strip(), m.group(3).strip()))
    TEO[n] = lk[:2]
print("reviews:", len(DISC), len(CAS), len(TEO))

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def md(t):  # **x** -> bold, *x* -> italic
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)

# ------------------------------------------------------------------ styles
scr = S("scr", fontSize=10.4, leading=13.6, alignment=TA_JUSTIFY, spaceAfter=3)
scr_small = S("scrs", fontName="Crimson-I", fontSize=9.6, leading=12.2, textColor=colors.HexColor("#3A3A3A"))
lbl = S("lbl", fontName="Pop-B", fontSize=8.3, leading=11, textColor=NAVY)
day_t = S("dayt", fontName="Pop-B", fontSize=10.5, leading=13, textColor=colors.white)
med = S("med", fontName="Crimson-B", fontSize=11, leading=14.5, textColor=OLIVE)
VN = '<font name="Pop-B" size="6.3" color="#8C2F39"><super>{}</super></font>'
CHN = '<font name="Pop-B" size="12" color="#1F3A5F">{}</font>&nbsp;'

def scripture(vs, cols=2):
    """Bloco de texto bíblico com números de versículo; divide em parágrafos para equilibrar as colunas."""
    paras, cur, lastch, k = [], [], None, 0
    for ch, v, t in vs:
        piece = ""
        if ch != lastch and (v == 1 or lastch is not None):
            if cur: paras.append(" ".join(cur)); cur = []; k = 0
            piece += CHN.format(ch)
        piece += VN.format(v) + esc(t)
        cur.append(piece); lastch = ch; k += 1
        if k >= 7: paras.append(" ".join(cur)); cur = []; k = 0
    if cur: paras.append(" ".join(cur))
    flow = [Paragraph(p, scr) for p in paras]
    if cols == 1 or sum(len(t) for _, _, t in vs) < 500:
        return flow
    return [BalancedColumns(flow, nCols=2, spaceBefore=2, spaceAfter=2, innerPadding=9)]

class Field(Flowable):
    """Linhas pautadas + campo de texto preenchível transparente por cima."""
    count = 0
    def __init__(self, name, nlines=3, gap=7.2 * mm, label=None):
        super().__init__(); self.name, self.n, self.gap, self.label = name, nlines, gap, label
    def wrap(self, aw, ah):
        self.width = aw; self.height = self.n * self.gap + (5 * mm if self.label else 0); return aw, self.height
    def draw(self):
        c = self.canv; top = self.height
        if self.label:
            c.setFont("Pop-B", 8); c.setFillColor(GREY); c.drawString(0, top - 9, self.label); top -= 5 * mm
        c.setStrokeColor(colors.HexColor("#CFC6B4")); c.setLineWidth(0.5)
        for i in range(self.n):
            y = top - (i + 1) * self.gap + 1.5
            c.line(0, y, self.width, y)
        Field.count += 1
        c.acroForm.textfield(name=f"{self.name}", x=0, y=0, width=self.width, height=top, relative=True,
                             fieldFlags="multiline", borderWidth=0, fillColor=None, textColor=colors.HexColor("#1F3A5F"),
                             fontName="Helvetica", fontSize=10, maxlen=100000, value="",
                             tooltip="Digite aqui as suas anotações")

class NotesPage(Flowable):
    def __init__(self, n):
        super().__init__(); self.n = n
    def wrap(self, aw, ah):
        self.width, self.height = aw, ah - 2; return self.width, self.height
    def draw(self):
        c = self.canv; W, H = self.width, self.height
        c.setFont("Pop-B", 17); c.setFillColor(NAVY); c.drawString(0, H - 18, f"Minhas anotações · semana {self.n}")
        c.setFont("Crimson-I", 11); c.setFillColor(GREY)
        c.drawString(0, H - 33, "Escreva à mão ou toque nas linhas para digitar (leitores de PDF com formulários: Adobe, Xodo, navegador, iPad, Android).")
        secs = [("O que Deus me ensinou nesta semana", OLIVE, 0.30), ("Minhas dúvidas (para o encontro ou para o pastor)", WINE, 0.25),
                ("Ressalvas, discordâncias e o que quero aprofundar", NAVY, 0.22), ("Pedidos e respostas de oração", GOLD, 0.23)]
        y = H - 46; avail = y - 4
        for i, (t, col, frac) in enumerate(secs):
            h = avail * frac
            c.setFillColor(col); c.rect(0, y - 16, 4, 14, fill=1, stroke=0)
            c.setFont("Pop-B", 10.5); c.drawString(9, y - 12, t)
            c.setStrokeColor(colors.HexColor("#CFC6B4")); c.setLineWidth(0.5)
            ly = y - 20 - 7.4 * mm
            while ly > y - h + 6:
                c.line(0, ly, W, ly); ly -= 7.4 * mm
            c.acroForm.textfield(name=f"s{self.n}_notas_{i}", x=0, y=y - h + 6, width=W, height=h - 26, relative=True,
                                 fieldFlags="multiline", borderWidth=0, fillColor=None, textColor=colors.HexColor("#1F3A5F"),
                                 fontName="Helvetica", fontSize=10, maxlen=100000, value="")
            y -= h

def verse_text(ref, maxv=8):
    res = bible.multi(ref)
    out = []
    for r, vs in res:
        if not vs: continue
        if len(vs) > maxv:
            vs = vs[:maxv]; tail = " […]"
        else:
            tail = ""
        out.append(" ".join(VN.format(v) + esc(t) for c, v, t in vs) + tail)
    return " ".join(out)

def conn_table(links, col):
    rows = []
    for a, b, c in links:
        ta, tb = verse_text(a), verse_text(b)
        rows.append([Paragraph(f"<b>{linkref(a)}</b><br/><font size='9'>{ta}</font>" if ta else f"<b>{linkref(a)}</b>", S("ct", fontSize=9.6, leading=12)),
                     Paragraph(f"<b>{linkref(b)}</b><br/><font size='9'>{tb}</font>" if tb else f"<b>{linkref(b)}</b>", S("ct", fontSize=9.6, leading=12)),
                     Paragraph(arrows(c), S("cc", fontSize=9.8, leading=12.6, textColor=NAVY))])
    t = Table([[Paragraph(h, cellh) for h in ["Antigo Testamento", "Novo Testamento", "A conexão"]]] + rows,
              colWidths=[60 * mm, 60 * mm, FW - 120 * mm], repeatRows=1)
    sty = [("BACKGROUND", (0, 0), (-1, 0), col), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#D8CFBE")),
           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    for i in range(1, len(rows) + 1):
        if i % 2 == 0: sty.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F8F3E8")))
    t.setStyle(TableStyle(sty)); return t

def day_banner(txt, col):
    t = Table([[Paragraph(txt, day_t)]], colWidths=[FW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), col), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return t

GREEN = colors.HexColor("#1DB954")
PLAY = '<font name="DejaVu" color="#1DB954">▶</font>'
def song(key):
    return f'{PLAY} <a href="{MU.url(key)}" color="#14833B"><u>{MU.label(key)}</u></a>'

def louvor_semana(n):
    ab, fim, sem = MU.PLANO[n]
    return box([P(f"<b>Para ouvir durante a semana</b> (nas leituras, no carro, antes de dormir): {song(sem[0])} &nbsp;&nbsp; {song(sem[1])}", body_l),
                Spacer(1, 3),
                P(f"<b>No encontro de sexta:</b> abram cantando {song(ab)} e encerrem com {song(fim)}.", body_l),
                P("<font size='8.5' color='#7A7A7A'>Toque no título: o Spotify abre já com a música pesquisada.</font>", body_l)],
               colors.HexColor("#EAF7EE"), GREEN, title="LOUVOR DA SEMANA", title_color=colors.HexColor("#14833B"))

def louvor_encontro(n):
    ab, fim, sem = MU.PLANO[n]
    return box([P(f"<b>Antes de começar</b> (logo depois da conversa de chegada): cantem juntos {song(ab)}.", body_l), Spacer(1, 2),
                P(f"<b>Para encerrar</b> (depois da oração): cantem {song(fim)}, como os discípulos, que “tendo cantado um hino, saíram” (Mateus 26.30).", body_l)],
               colors.HexColor("#EAF7EE"), GREEN, title="LOUVOR NO ENCONTRO", title_color=colors.HexColor("#14833B"))

RED = colors.HexColor("#C4302B")
def videos_box(n):
    items = [f'<font name="DejaVu" color="#C4302B">▶</font> <a href="{VZ.yt(q)}" color="#A02622"><u>{canal}: {q.replace(canal, "").strip()}</u></a>' for canal, q in VZ.VID[n]]
    return box([P(" &nbsp;&nbsp; ".join(items), body_l),
                P("<font size='8.5' color='#7A7A7A'>Os links abrem a busca no YouTube já com o tema; escolham o vídeo do canal indicado. BibleProject: animações didáticas sobre livros e temas da Bíblia. Augustus Nicodemus e Hernandes Dias Lopes: pastores presbiterianos. Ministério Fiel e Ligonier: ministérios reformados.</font>", body_l)],
               colors.HexColor("#FBEDEC"), RED, title="PARA ASSISTIR (VÍDEOS DA SEMANA)", title_color=colors.HexColor("#A02622"))

def vozes_box(n):
    q, autor, nota = VZ.V[n]
    return box([P(f"<i>“{q}”</i>", S("vz", fontName="Crimson-I", fontSize=12.5, leading=16.5, textColor=INK)),
                P(f"<b>{autor}</b>", S("vza", fontName="Pop", fontSize=8.3, leading=11, textColor=PLUM)), Spacer(1, 3), P(nota, body_l)],
               colors.HexColor("#F1ECF4"), PLUM, title="VOZES DA IGREJA", title_color=PLUM)

def bc_box(n):
    q = CAT.POR_SEMANA[n]; p, r = CAT.BC[q]
    return box([P(f"<b>Pergunta {q}.</b> {p}", body_l), Spacer(1, 2), P(f"<i>{r}</i>", body_l)],
               LIGHT, NAVY, title="BREVE CATECISMO DE WESTMINSTER (CATECISMO BATISTA EQUIVALENTE)")

EXTRA_FIGS = {3: ["atributos"], 4: ["criacao"], 6: ["mapa_abraao", "aliancas"], 7: ["mapa_exodo", "festas"], 8: ["usos_lei"],
              11: ["duas_naturezas", "vida_jesus"], 12: ["ja_ainda"], 13: ["milagres"], 14: ["jerusalem"], 16: ["aparicoes"],
              18: ["conversao"], 19: ["ordo"], 21: ["oficios"], 22: ["atos18"], 24: ["semeador"], 37: ["marcas"],
              47: ["armadura"], 51: ["videira"]}
FIG_TITLES = dict(B.FIG_TITLES)
FIG_TITLES.update({"atributos": "Diagrama: os atributos de Deus", "criacao": "Quadro: os seis dias da criação",
    "mapa_abraao": "Mapa: a jornada de Abraão", "aliancas": "Linha: as alianças de Deus", "mapa_exodo": "Mapa: a rota do Êxodo",
    "festas": "Quadro: as festas de Israel cumpridas em Cristo", "usos_lei": "Diagrama: os três usos da Lei",
    "duas_naturezas": "Diagrama: as duas naturezas de Cristo", "vida_jesus": "Linha do tempo da vida de Jesus",
    "ja_ainda": "Diagrama: o Reino já e ainda não", "milagres": "Gráfico: os milagres por tipo", "jerusalem": "Planta: Jerusalém no tempo de Jesus",
    "aparicoes": "Quadro: as aparições do Ressuscitado", "conversao": "Diagrama: a conversão", "ordo": "Diagrama: a corrente de ouro (Rm 8.30)",
    "oficios": "Diagrama: os três ofícios de Cristo", "atos18": "Diagrama: Atos 1.8", "semeador": "Ilustração: os quatro solos",
    "marcas": "Diagrama: as marcas da igreja", "armadura": "Ilustração: a armadura de Deus", "videira": "Ilustração: a videira e os ramos",
    "nt_plano": "Gráfico: o Novo Testamento em 52 semanas"})
NARROW = {"mapa": 0.72, "trindade": 0.66, "fruto": 0.66, "oficios": 0.66, "atos18": 0.62, "videira": 0.66, "armadura": 0.66,
          "atributos": 0.85, "mapa_exodo": 0.8, "jerusalem": 0.85, "ritmo": 0.6}
FIG_INDEX = []

def figure(name, n=None):
    FIG_INDEX.append((name, n))
    return [Anchor(f"fig_{name}", FIG_TITLES.get(name, name), 2, toc=False, outline=False),
            fig(name, width=FW * NARROW.get(name, 1.0))]

def week_pages(w):
    n = w["n"]; unit = next(u for u in UNITS if u[3] <= n <= u[4]); col = UNIT_COL[unit[0] - 1]
    s0 = wk_start(n); enc = s0 + dt.timedelta(days=7)
    D = DISC.get(n, {}); C = CAS.get(n, {})
    out = [SetHeader(f"Semana {n} · Unidade {unit[0]}: {unit[1]}", col), Anchor(f"wk{n}", f"Semana {n} — {w['title']}", 1),
           P(f"SEMANA {n}  ·  UNIDADE {unit[0]}: {unit[1].upper()}", S("k", fontName="Pop-B", fontSize=9, leading=12, textColor=col)),
           P(w["title"], h_week), P(w["sub"], h_sub)]
    info = Table([[P(f"<b>Leituras:</b> sexta {dfmt(s0)} a quinta {dfmt(s0 + dt.timedelta(days=6))}", S("i1", fontName="Pop", fontSize=8.6, leading=11)),
                   P(f"<b>Encontro a dois:</b> sexta-feira, {dlong(enc)}", S("i2", fontName="Pop", fontSize=8.6, leading=11, alignment=2))]],
                 colWidths=[FW / 2, FW / 2])
    info.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.2, col), ("LINEBELOW", (0, 0), (-1, 0), 0.4, col),
                              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    out += [info, Spacer(1, 8)]
    kv = " ".join(t for c, v, t in (bible.verses(w["key_ref"]) or []))
    out.append(box([P(f"“{esc(kv)}”", verse), Spacer(1, 4), P(linkref(w["key_ref"], "#8C2F39") + "  ·  VERSÍCULO PARA MEMORIZAR", verse_ref)],
                   PALEGOLD, GOLD, pad=10))
    # overview
    rows = []
    for i, (ref, ttl, q) in enumerate(w["days"]):
        d = s0 + dt.timedelta(days=i); di = (d - B.START).days
        rows.append([f"<b>{WD[d.weekday()]} {dfmt(d)}</b>", f"☐ {linkref(ref)}", f"☐ {linkref(ntplan.PLAN[di]['ref'])}"])
    out += [Spacer(1, 6), KeepTogether([P("A semana em um olhar", h2),
            grid(["Dia", "Leitura do tema (texto impresso nesta lição)", "Novo Testamento em um ano"], rows,
                 [24 * mm, (FW - 24 * mm) / 2, (FW - 24 * mm) / 2], head_bg=col, fs=9.4)])]
    out += [Spacer(1, 8), KeepTogether(louvor_semana(n)), Spacer(1, 6), KeepTogether(videos_box(n))]
    if D.get("COMECANDO"):
        out += [Spacer(1, 8), box([P(md(D["COMECANDO"]), body_l)], PALEOLIVE, OLIVE, title="PARA QUEM ESTÁ COMEÇANDO", title_color=OLIVE)]
    out.append(P("Para começar", h2))
    for para in w["intro"]: out.append(P(para))
    out += [Spacer(1, 6), KeepTogether(vozes_box(n))]
    if n in EX.QUADROS:
        t, tx = EX.QUADROS[n]
        out += [Spacer(1, 4), KeepTogether(box([P(tx, body)], PALEWINE, WINE, title=t.upper(), title_color=WINE)), Spacer(1, 6)]
    if D.get("termos"):
        out += [Spacer(1, 4), KeepTogether(box([P(f"<b>{esc(a)}:</b> {md(b)}", S("tm", fontSize=10.6, leading=14, spaceAfter=3)) for a, b in D["termos"]],
                                               colors.HexColor("#F3EFE6"), GREY, title="PALAVRAS PARA ENTENDER", title_color=INK))]
    if D.get("ILUSTRACAO"):
        out += [Spacer(1, 8), KeepTogether(box([P(md(D["ILUSTRACAO"]), body_l)], PALEGOLD, GOLD, title="UMA ILUSTRAÇÃO DO DIA A DIA", title_color=colors.HexColor("#8A6E12")))]
    figs = ([w["fig"]] if w.get("fig") else []) + EXTRA_FIGS.get(n, [])
    for f in figs:
        out += [Spacer(1, 8)] + figure(f, n)
    if w.get("table"):
        title, header, trows = w["table"]; ncol = len(header)
        if ncol == 4 and header[0] == "Nº": widths = [9 * mm, 52 * mm, 42 * mm, FW - 103 * mm]
        elif ncol == 3: widths = [FW * 0.30, FW * 0.33, FW * 0.37]
        elif ncol == 5: widths = [18 * mm, 34 * mm, 36 * mm, 34 * mm, FW - 122 * mm]
        elif ncol == 4: widths = [34 * mm, 34 * mm, FW - 98 * mm, 30 * mm]
        else: widths = [FW / 2, FW / 2]
        lc = (ncol - 1,) if header[-1] in ("Texto", "Texto ligado") else ()
        out += [Spacer(1, 4), KeepTogether([P(title, h2), grid(header, trows, widths, head_bg=col, bold_first=True, link_cols=lc)])]
    if n in EX.APROFUNDAR:
        out += [Spacer(1, 8), KeepTogether(box([P(x, body) for x in EX.APROFUNDAR[n]], LIGHT, NAVY, title="PARA APROFUNDAR (DOUTRINA REFORMADA)"))]
    if n in EX.HISTORIA:
        t, tx = EX.HISTORIA[n]
        out += [Spacer(1, 8), KeepTogether(box([P(f"<b>{t}</b>", body_l), P(tx, body)], colors.HexColor("#F1ECF4"), PLUM,
                                               title="DA HISTÓRIA DA IGREJA", title_color=PLUM))]
    links = list(w["links"]) + TEO.get(n, [])
    out += [CondPageBreak(60 * mm), P("Conexões Antigo ↔ Novo Testamento", h2),
            P("O texto dos versículos já vem impresso (até 8 por referência; toque na referência para ler o contexto completo).", small),
            Spacer(1, 3), conn_table(links, col)]
    # daily readings
    out += [PageBreak(), P("Leituras diárias", S("ld", fontName="Pop-B", fontSize=18, leading=22, textColor=col, spaceAfter=4)),
            P("Cada dia tem duas leituras: a <b>leitura do tema</b>, ligada ao estudo da semana, e a do <b>Novo Testamento em um ano</b>. "
              "Os textos são da Bíblia Livre (BLIVRE). Leia, medite na pergunta, escreva sua resposta e marque o dia.", small), Spacer(1, 6)]
    for i, (ref, ttl, q) in enumerate(w["days"]):
        d = s0 + dt.timedelta(days=i); di = (d - B.START).days; nt = ntplan.PLAN[di]
        vs = bible.verses(ref)
        tit = f"{ttl}{'' if ttl[-1] in '?!' else ''}"
        out += [CondPageBreak(55 * mm),
                day_banner(f"☐  DIA {i+1} · {WD[d.weekday()].upper()} {dfmt(d)}/{d.year}   ·   dia {di+1} de 364", col), Spacer(1, 5),
                P(f"LEITURA DO TEMA · <b>{linkref(ref)}</b> — <i>{ttl}</i>", lbl), Spacer(1, 3)]
        out += scripture(vs)
        out += [Spacer(1, 4), KeepTogether(box([P(DIAS[n][i], body)], colors.HexColor("#F6F1E4"), GOLD, title="PARA ENTENDER O TEXTO",
                                               title_color=colors.HexColor("#8A6E12"), pad=6))]
        out += [Spacer(1, 3), KeepTogether([P(f"Para meditar: {q}", med), Field(f"s{n}_d{i+1}_meditacao", 3)]), Spacer(1, 6),
                P(f"NOVO TESTAMENTO EM UM ANO · <b>{linkref(nt['ref'])}</b>", S("lbl2", fontName="Pop-B", fontSize=8.3, leading=11, textColor=WINE)), Spacer(1, 3)]
        out += scripture(nt["verses"])
        out += [KeepTogether([Field(f"s{n}_d{i+1}_nt", 1, label="Um versículo ou frase que marcou você hoje:")]), Spacer(1, 10)]
    # aprofundar e encontro
    out += [CondPageBreak(80 * mm), P("Para pensar e aplicar", S("pa", fontName="Pop-B", fontSize=16, leading=20, textColor=col, spaceBefore=6, spaceAfter=6))]
    sit, resp = w["jesus"]
    out += [KeepTogether(box([P(f"<b>Situação:</b> {sit}", body_l), Spacer(1, 3), P(resp, body)], PALEOLIVE, OLIVE,
                             title="O QUE JESUS FARIA?", title_color=OLIVE)), Spacer(1, 8),
            KeepTogether(box([P(w["doctrine"], S("doc", fontName="Crimson-B", fontSize=12.5, leading=16.5, textColor=NAVY))], LIGHT, NAVY,
                             title="DOUTRINA EM UMA FRASE")), Spacer(1, 8), KeepTogether(bc_box(n))]
    if D.get("PERGUNTA"):
        out += [Spacer(1, 8), KeepTogether(box([P(f"<b>“{md(D['PERGUNTA'])}”</b>", body_l), Spacer(1, 3), P(md(D["RESPOSTA"]), body)],
                                               colors.HexColor("#F3EFE6"), GREY, title="UMA PERGUNTA DIFÍCIL QUE ALGUÉM PODE FAZER", title_color=INK))]
    qs = [P(f"{i+1}. {q}", S("q", leftIndent=12, firstLineIndent=-12, spaceAfter=3)) for i, q in enumerate(w["questions"])]
    out += [CondPageBreak(60 * mm), P(f"Para o encontro de sexta, {dlong(enc)}", S("enc", fontName="Pop-B", fontSize=14, leading=18, textColor=col, spaceBefore=10, spaceAfter=5)),
            P("Roteiro: chegada · louvor · oração · versículo de cor · o que Deus me mostrou · perguntas · conversa a dois · exercício · oração · louvor final.", small), Spacer(1, 4),
            KeepTogether(louvor_encontro(n)), Spacer(1, 6),
            KeepTogether([P("Perguntas para a conversa", h2)] + qs)]
    if C.get("DOIS"):
        out += [Spacer(1, 6), KeepTogether(box([P(md(C["DOIS"]), body_l)], PALEWINE, WINE, title="PARA CONVERSAR A DOIS", title_color=WINE))]
    if C.get("EXERCICIO"):
        out += [Spacer(1, 6), KeepTogether(box([P(md(C["EXERCICIO"]), body_l)], PALEGOLD, GOLD, title="EXERCÍCIO PRÁTICO (10 A 15 MINUTOS)", title_color=colors.HexColor("#8A6E12")))]
    out += [Spacer(1, 6), KeepTogether(box([P(w["challenge"], body_l)], PALEOLIVE, OLIVE, title="DESAFIO PARA OS PRÓXIMOS DIAS", title_color=OLIVE)),
            Spacer(1, 6), KeepTogether([P("Oração (um modelo, não uma fórmula)", h2), P(f"<i>{w['prayer']}</i>", body)]),
            PageBreak(), SetHeader(f"Semana {n} · anotações", col), NotesPage(n), PageBreak()]
    return out

# ------------------------------------------------------------------ story
GREEN = colors.HexColor("#1DB954")
story = []; A = story.append
A(NextPageTemplate("normal")); A(Spacer(1, 1)); A(PageBreak())

A(SetHeader("Uma palavra antes de começar")); A(Anchor("carta", "Carta pastoral", 0)); A(P("Uma palavra antes de começar", h_front))
carta = [
"Queridos amigos,",
"Que alegria saber que vocês decidiram caminhar juntos com a Palavra de Deus! Poucas coisas são tão bonitas quanto ver alguém conhecendo Jesus pela primeira vez, e poucas coisas são tão sábias quanto um casal decidir colocar Cristo no centro desde cedo.",
"Talvez um de vocês já caminhe com Cristo há anos e o outro esteja dando agora os primeiros passos, ou ainda esteja apenas investigando. Este livro foi escrito para os dois. Aqui ninguém é professor e ninguém é aluno: os dois se sentam aos pés do mesmo Mestre (“um só é o vosso Mestre... e todos vós sois irmãos”, Mateus 23.8). Se você ainda não sabe se crê, seja bem-vindo(a) exatamente como está: suas perguntas, dúvidas e discordâncias fazem parte do caminho, e ninguém deve apressar você. A fé verdadeira é obra de Deus no coração (João 6.44), não resultado de convencimento, de prazo ou da vontade de agradar alguém.",
"Este livro é um caminho de um ano inteiro. Ele começa no Natal, passa pela Páscoa exatamente na semana da cruz e da ressurreição, chega a Pentecostes no domingo em que a Igreja lembra a descida do Espírito, e termina às portas do Natal seguinte. Ao longo do caminho vocês lerão, dia a dia, <b>todo o Novo Testamento</b>, começando pelos quatro Evangelhos, além de 364 leituras escolhidas para cada tema. Todos os textos bíblicos já vêm impressos: vocês não precisam de nenhum outro material para estudar.",
"O objetivo não é apenas acumular informações. Jesus disse que a vida eterna é <i>conhecer</i> o Pai e o Filho (João 17.3), e na Bíblia conhecer envolve a mente, o coração e a vida. Por isso cada semana tem doutrina sólida (para a mente), meditação e oração (para o coração) e desafios práticos e situações reais (para a vida).",
"Este livro segue a fé cristã histórica na sua expressão reformada, confessada pelas igrejas presbiterianas (Confissão de Fé de Westminster, 1647) e batistas reformadas (Confissão Batista de Londres, 1689): a autoridade suprema das Escrituras, a soberania de Deus, a salvação somente pela graça, somente pela fé, somente em Cristo, para a glória somente de Deus. Nos pontos em que presbiterianos e batistas reformados divergem (principalmente o batismo), as duas posições são apresentadas com respeito. Esta segunda edição foi revisada por pastores das duas tradições, por um discipulador de adultos e por um pastor de casais.",
"Algumas orientações pastorais: leiam sem pressa; anotem as dúvidas, elas são bem-vindas; não se comparem um com o outro. As orações do livro são modelos, não fórmulas: orem apenas o que realmente creem, e, se ainda não podem dizer algo com sinceridade, digam isso a Deus. E, por favor, não façam esta caminhada isolados: este livro não substitui a igreja local, o pastor, o pequeno grupo e um casal mais maduro que possa acompanhá-los.",
"Oro para que, daqui a um ano, vocês possam dizer como os discípulos de Emaús: “Porventura não ardia em nós o nosso coração quando, pelo caminho, nos falava, e quando nos abria as Escrituras?” (Lucas 24.32).",
"Com carinho pastoral e em oração por vocês,", "<i>Seu pastor e companheiro de caminhada</i>"]
for t in carta: A(P(t))
A(PageBreak())

A(SetHeader("O caminho de Jesus")); A(Anchor("metodo", "Como Jesus formou os Doze (e como este livro segue esse caminho)", 0))
A(P("Como Jesus formou os Doze", h_front))
A(P("Jesus não deixou um livro escrito por Ele mesmo; deixou discípulos. Em três anos, transformou pescadores, um cobrador de impostos e um revolucionário em homens que levaram o Evangelho ao mundo. Ninguém pode falar no lugar de Jesus nem acrescentar palavras às dele: tudo o que temos dele está nas Escrituras, e é por elas que o Espírito Santo continua a ensinar hoje (João 14.26). Mas podemos aprender com o <b>modo</b> como Ele ensinava. Este livro foi revisado tendo esse modo como modelo:"))
A(B.grid(["O que Jesus fazia", "Onde vemos", "Como isso aparece neste livro"], [
 ["Chamava para <b>estar com Ele</b> antes de enviar", "Mc 3.14", "O ritmo diário de leitura e oração e o encontro semanal: primeiro convivência com Jesus, depois serviço."],
 ["Começava pelas <b>Escrituras</b> e mostrava que elas falavam dele", "Lc 24.27, 44-45", "Toda leitura vem impressa; as conexões AT ↔ NT mostram Cristo em toda a Bíblia; o NT inteiro é lido no ano."],
 ["Fazia <b>perguntas</b> em vez de só dar respostas", "Mt 16.15; Lc 10.26", "Pergunta para meditar em cada dia e perguntas para a conversa de sexta."],
 ["Ensinava com <b>histórias e imagens</b> do dia a dia", "Mt 13.34", "Ilustrações do dia a dia, mapas, diagramas e a explicação simples de cada texto."],
 ["Ia ao <b>coração</b>, não só ao comportamento", "Mt 5.21-28; Mc 7.21", "Confissão, arrependimento, “O que Jesus faria?” e as páginas de anotação para ser honesto com Deus."],
 ["Tinha <b>paciência</b> com dúvidas e quedas", "Jo 20.27; Jo 21.15-17", "Espaço para dúvidas e ressalvas, “direito de passar” e liberdade de consciência no encontro."],
 ["Ensinava a <b>orar</b>", "Lc 11.1-13", "Oração-modelo em cada semana, o Pai Nosso como roteiro e o diário de oração."],
 ["Cantava com os discípulos", "Mt 26.30", "Louvor no início e no fim do encontro e músicas para a semana."],
 ["Ensinava pela <b>prática</b> e depois conversava sobre ela", "Lc 10.1-20", "Desafio e exercício prático a cada semana, com a conversa da sexta seguinte."],
 ["Prometeu o <b>Espírito</b> e a sua presença todos os dias", "Jo 16.13; Mt 28.20", "Cada semana termina em oração, pedindo que o Espírito ilumine; o objetivo final é conhecer a Cristo, não só saber sobre Ele."]],
 [52 * mm, 30 * mm, FW - 82 * mm], bold_first=False))
A(Spacer(1, 6))
A(P("Jesus formou os Doze dentro de uma comunidade, e é assim que Ele continua formando discípulos: pela Palavra, pelo Espírito e pela Igreja. Por isso, este livro é uma ferramenta para caminhar com Ele, junto com a igreja local, e não um substituto dela.", body))
A(PageBreak())
A(SetHeader("Como usar este livro")); A(Anchor("comousar", "Como usar este livro", 0)); A(P("Como usar este livro", h_front))
A(P("Cada semana tem o mesmo ritmo: <b>sete dias de leitura pessoal</b>, de <b>sexta a quinta-feira</b>, e um <b>encontro a dois</b> na <b>sexta-feira seguinte</b>. A semana 1 começa na sexta-feira, 18 de dezembro de 2026, e o primeiro encontro é na sexta-feira de Natal. No dia do encontro já começa a leitura da semana seguinte."))
A(fig("ritmo", width=FW * 0.56))
A(P("Duas leituras por dia", h2))
A(P("<b>1. Leitura do tema</b> (10 a 20 versículos, em média): escolhida para o assunto da semana, com uma pergunta para meditar e linhas para a resposta. "
    "<b>2. Novo Testamento em um ano</b> (cerca de 22 versículos): começa em Mateus 1 no dia 18 de dezembro e termina em Apocalipse 22 no dia 16 de dezembro de 2027. "
    "Os quatro Evangelhos são lidos primeiro (até o início de junho), depois Atos, as cartas e o Apocalipse. Juntas, as duas leituras levam de 15 a 25 minutos."))
A(fig("nt_plano", width=FW))
A(P("O que há em cada semana", h2))
for t in ["<b>Versículo para memorizar</b> e <b>a semana em um olhar</b>, com as 14 leituras e quadradinhos para marcar.",
          "<b>Louvor da semana</b> (Spotify) e <b>Para assistir</b> (vídeos da semana no YouTube).",
          "<b>Para quem está começando</b>, <b>Para começar</b> (o ensino da semana), <b>Vozes da Igreja</b> (uma citação de um grande mestre da fé), <b>Palavras para entender</b> e <b>Uma ilustração do dia a dia</b>.",
          "<b>Mapas, diagramas e tabelas</b>, <b>Para aprofundar</b> (doutrina reformada) e <b>Da história da Igreja</b>.",
          "<b>Conexões Antigo ↔ Novo Testamento</b>, com os versículos já impressos.",
          "<b>Leituras diárias</b> com o texto bíblico completo, um comentário simples (<b>Para entender o texto</b>), a pergunta para meditar e espaço para escrever.",
          "<b>O que Jesus faria?</b>, <b>Doutrina em uma frase</b>, uma pergunta do <b>Breve Catecismo</b> e <b>Uma pergunta difícil</b> com resposta.",
          "<b>Para o encontro de sexta</b>: perguntas, conversa a dois, exercício prático, desafio e oração.",
          "Uma <b>página inteira de anotações</b>: o que aprendi, dúvidas para o pastor, ressalvas e pedidos de oração."]:
    A(P("• " + t, S("li", leftIndent=10, firstLineIndent=-8, spaceAfter=3)))
A(Spacer(1, 6))
A(box([P("Todas as linhas de anotação são <b>campos preenchíveis</b>: num leitor de PDF com suporte a formulários (Adobe Acrobat Reader, Xodo, Foxit, o leitor do navegador, Livros/Arquivos do iPhone e iPad), toque na linha e digite. "
         "Salve o arquivo para guardar o que escreveu. Se preferir, imprima e escreva à mão. Cada um de vocês deve ter a sua própria cópia do arquivo.", body_l)],
      LIGHT, NAVY, title="ANOTAÇÕES QUE VOCÊ PODE DIGITAR"))
A(P("O método diário em 4 passos", h2))
A(B.grid(["Passo", "O que fazer", "Pergunta-guia"], [
 ["1. Ler", "Leia o texto devagar, de preferência duas vezes e, se possível, em voz alta.", "O que o texto diz?"],
 ["2. Entender", "Quem fala, para quem, por quê? O que o texto revela sobre Deus, sobre o ser humano e sobre Jesus?", "O que o texto significa?"],
 ["3. Aplicar", "Responda à pergunta do dia por escrito, em uma ou duas frases.", "O que devo crer, mudar ou fazer?"],
 ["4. Orar", "Transforme o que leu em oração: louvor, confissão, gratidão, pedido.", "O que vou dizer a Deus?"]],
 [26 * mm, 100 * mm, FW - 126 * mm], bold_first=True))
A(P("Roteiro do encontro de sexta (cerca de 1h20)", h2))
A(B.grid(["Tempo", "Momento", "Como fazer"], [
 ["5 min", "Chegada", "Antes de abrir o livro, cada um responde: “Como você está, de verdade, nesta semana?”. Quem ouve não aconselha, só ouve."],
 ["5 min", "Louvor de abertura", "Cantem juntos a música de abertura indicada na semana (o link abre no Spotify; acompanhem a letra)."],
 ["5 min", "Abertura", "Quem conduz nesta semana faz uma oração curta (ou lê o Salmo 119.18: “Desvenda os meus olhos...”)."],
 ["5 min", "Versículo-chave", "Cada um recita o versículo de memória. Ajudem-se; esquecer não é falhar."],
 ["15 min", "O que Deus me mostrou", "Cada um compartilha uma ou duas anotações. Fala primeiro quem tem menos tempo de fé."],
 ["15 min", "Perguntas do encontro", "Escolham duas ou três. Não é prova: é diálogo."],
 ["5 min", "Para conversar a dois", "A pergunta relacional da semana."],
 ["10-15 min", "Exercício prático", "A atividade da semana, feita ali mesmo."],
 ["5 min", "O que Jesus faria? e desafio", "Leiam a situação e combinem o desafio dos próximos dias."],
 ["5 min", "Oração", "Orem um pelo outro, usando a oração da semana ou as próprias palavras."],
 ["3 min", "Louvor final", "Encerrem cantando a música de encerramento da semana."]],
 [20 * mm, 40 * mm, FW - 60 * mm], bold_first=True))
A(P("<i>Se faltar tempo, encurtem as perguntas, não o louvor, o exercício nem a oração.</i>", small))
A(KeepTogether(box([P("<b>O melhor momento para cantar é no começo e no fim.</b> No começo, logo depois da conversa de chegada, o louvor tira o foco do dia corrido e coloca os dois diante de Deus: “Entrai pelas portas dele com ações de graças” (Salmo 100.4). É o mesmo movimento do culto reformado, que começa com adoração antes da Palavra. No fim, depois da oração, um hino envia vocês de volta à semana com o coração cheio, como Jesus e os discípulos depois da Ceia: “tendo cantado um hino, saíram” (Mateus 26.30). No meio, a conversa fica livre para a Palavra. Durante a semana, ouçam as duas músicas indicadas enquanto leem, meditam ou se deslocam: “falando entre vós em salmos, hinos e cânticos espirituais” (Efésios 5.19; Colossenses 3.16).", body),
                    P("Cada semana traz quatro músicas: <b>uma para abrir o encontro</b> (geralmente um hino conhecido, fácil de cantar a dois), <b>uma para encerrar</b> e <b>duas para ouvir durante a semana</b>, todas ligadas ao tema. Os links abrem a pesquisa da música diretamente no Spotify. Dica: criem uma playlist colaborativa “Conhecendo Jesus 52 semanas” e adicionem as músicas semana a semana. A lista completa está no apêndice K.", body),
                    P("<font size='9' color='#7A7A7A'>Os hinos históricos foram escolhidos por sua riqueza doutrinária; os cânticos contemporâneos, por letras fiéis às Escrituras. Os intérpretes vêm de igrejas com tradições diferentes: cantem com discernimento, prestando atenção à letra.</font>", body_l)],
                   colors.HexColor("#EAF7EE"), GREEN, title="LOUVOR: QUANDO E POR QUÊ", title_color=colors.HexColor("#14833B"))))
A(P("Combinados do casal", h2))
for i, t in enumerate([
 "<b>Quem conduz alterna a cada semana</b> (por exemplo: semanas ímpares um, semanas pares o outro). Conduzir é abrir, fazer as perguntas e cuidar do tempo. Não é ensinar.",
 "<b>O Mestre é o Espírito Santo, pela Palavra</b> (João 14.26). Quem tem mais tempo de fé fala menos e pergunta mais. “Não sei; vamos descobrir juntos” é uma ótima resposta. O que nenhum dos dois souber vai para as dúvidas da página de anotações, para levar ao pastor.",
 "<b>Cada versículo se aplica primeiro a mim.</b> Nunca usem um texto para cobrar o outro.",
 "<b>Direito de passar.</b> Qualquer pergunta pode ser respondida com “passo por hoje”, sem explicação.",
 "<b>Liberdade de consciência.</b> Quem ainda está conhecendo Jesus não precisa dizer o que ainda não crê: pode orar como o pai do menino, “Eu creio, Senhor! Ajuda a minha incredulidade” (Marcos 9.24). Nenhuma decisão de fé, batismo, membresia ou compromisso deve acontecer por pressão, prazo ou para agradar o outro.",
 "<b>A fé de cada um não depende do namoro.</b> Cada um deve ter também um(a) discipulador(a) do mesmo sexo na igreja (Tito 2.3-5) e participar de um pequeno grupo.",
 "<b>Lugar do encontro:</b> tranquilo, mas não isolado (a sala com a família por perto, um café, uma praça).",
 "<b>Assuntos pesados</b> (traumas, abuso, divórcio, dívidas graves, luto) não precisam ser resolvidos a dois: levem ao pastor ou a um conselheiro.",
 "<b>Uma vez por unidade</b>, convidem o casal mentor ou levem ao pastor as perguntas acumuladas."], 1):
    A(P(f"{i}. {t}", S("cb", leftIndent=14, firstLineIndent=-14, spaceAfter=3)))
A(Spacer(1, 6))
A(KeepTogether(box([P("<b>A quem já caminha com Cristo há mais tempo:</b> você não é o salvador, o professor nem o fiscal da fé da pessoa que você ama. Seu papel é amar, orar, ser honesto sobre as próprias lutas e deixar o Espírito trabalhar: “Eu plantei, Apolo regou; mas Deus deu o crescimento” (1 Coríntios 3.6). Nunca faça da conversão do outro uma condição para o namoro continuar, nem trate uma dúvida como ameaça. Se o seu coração está inquieto por estar namorando alguém que ainda não professou a fé, não resolva isso com pressão nem com ultimato: converse com o seu pastor e não avancem para o noivado enquanto a fé de ambos não for visível e confirmada pela igreja (1 Coríntios 7.39).", body),
                     P("<b>A quem está começando agora:</b> você tem toda a liberdade de perguntar, duvidar, discordar e ir no seu ritmo. Não diga que crê para agradar ninguém. Deus quer o seu coração, não só a sua concordância, e Ele não tem pressa nem desiste. Procure também uma irmã (ou um irmão) mais madura(o) na igreja com quem conversar sobre a fé fora do namoro.", body)],
                    PALEGOLD, GOLD, title="UMA PALAVRA A CADA UM", title_color=colors.HexColor("#8A6E12"))))
A(Spacer(1, 6))
A(box([P("Se perderem um dia, retomem no dia seguinte. Se perderem uma semana, sigam com a semana do calendário e recuperem a outra quando puderem. O objetivo é constância, não perfeição. A graça de Deus vale também para planos de leitura!", body_l)],
      PALEOLIVE, OLIVE, title="UMA PALAVRA DE GRAÇA", title_color=OLIVE))
A(PageBreak())

A(SetHeader("Sumário")); A(Anchor("sumario", "Sumário", 0, toc=False)); A(P("Sumário", h_front))
toc = TableOfContents()
toc.levelStyles = [S("t0", fontName="Pop-B", fontSize=10.5, leading=15, textColor=NAVY, spaceBefore=6),
                   S("t1", fontName="Crimson", fontSize=11, leading=14, leftIndent=14)]
A(toc); TOC_POS = len(story); A(PageBreak())

A(SetHeader("Calendário do ano")); A(Anchor("calendario", "Calendário das 52 semanas", 0)); A(P("Calendário das 52 semanas", h_front))
A(P("Toque no número da semana para ir direto a ela.", small)); A(Spacer(1, 4))
special = {1: "Natal (25/12)", 2: "Ano Novo", 14: "Ramos (21/03)", 15: "Paixão (26/03), Páscoa (28/03)", 21: "Ascensão (06/05)",
           22: "Pentecostes (16/05)", 52: "Natal (25/12/27)"}
rows = []
for w in WEEKS:
    n = w["n"]; s0 = wk_start(n); enc = s0 + dt.timedelta(days=7)
    a, b = ntplan.PLAN[(n - 1) * 7]["ref"], ntplan.PLAN[(n - 1) * 7 + 6]["ref"]
    rows.append([f'<a href="#wk{n}" color="#1F3A5F"><b>{n}</b></a>', f'<a href="#wk{n}" color="#2B2B2B">{w["title"]}</a>',
                 f"{dfmt(s0)}–{dfmt(s0 + dt.timedelta(days=6))}", f"{dfmt(enc)}", f"{a.split('.')[0]} → {b.split('.')[0]}", special.get(n, "")])
A(grid(["Sem.", "Tema", "Leituras", "Encontro", "Novo Testamento", "Data especial"], rows,
       [11 * mm, 52 * mm, 23 * mm, 17 * mm, 40 * mm, FW - 143 * mm], fs=8.8))
A(PageBreak())
A(SetHeader("Plano do Novo Testamento")); A(Anchor("planont", "Plano: o Novo Testamento em 364 dias", 0))
A(P("Plano: o Novo Testamento em 364 dias", h_front))
A(P("Marque cada leitura concluída. O texto completo de cada dia está impresso dentro da semana correspondente.", small)); A(Spacer(1, 4))
rows = []
for wk in range(1, 53):
    rows.append([f'<a href="#wk{wk}" color="#1F3A5F"><b>{wk}</b></a>'] +
                ["☐ " + ntplan.PLAN[(wk - 1) * 7 + k]["ref"].replace("1 Tessalonicenses", "1 Ts").replace("2 Tessalonicenses", "2 Ts") for k in range(7)])
A(grid(["Sem.", "Sex", "Sáb", "Dom", "Seg", "Ter", "Qua", "Qui"], rows, [10 * mm] + [(FW - 10 * mm) / 7] * 7, fs=7.4))
A(PageBreak())

LIMIT = int(os.environ.get("LIMIT", "52"))
for u in UNITS:
    n, title, sub, a, b, desc = u; col = UNIT_COL[n - 1]
    if a > LIMIT: continue
    A(SetHeader(f"Unidade {n}: {title}", col)); A(Anchor(f"unit{n}", f"Unidade {n} — {title}", 0)); A(UnitBanner(u, col)); A(PageBreak())
    for w in WEEKS:
        if a <= w["n"] <= b and w["n"] <= LIMIT:
            story.extend(week_pages(w))

# ------------------------------------------------------------------ appendices
def app_head(key, title, toc_title):
    A(SetHeader("Apêndices", NAVY)); A(Anchor(key, toc_title, 0)); A(P(title, h_app))

app_head("apA", "A · Profecias do Antigo Testamento cumpridas em Jesus", "Apêndice A — Profecias cumpridas em Jesus")
A(P("Com o texto da profecia (Bíblia Livre) para ler sem abrir a Bíblia; toque na referência para ver o cumprimento.", body))
rows = [[f"<b>{p}</b>", f"{linkref(at)}<br/><font size='8.6'>{verse_text(at, 4)}</font>", linkref(nt)] for p, at, nt in AP.PROFECIAS]
A(grid(["Profecia", "Antigo Testamento", "Cumprimento"], rows, [FW * 0.27, FW * 0.48, FW * 0.25])); A(PageBreak())
app_head("apB", "B · Os “Eu Sou” de Jesus", "Apêndice B — Os “Eu Sou” de Jesus")
A(grid(["Declaração", "Texto", "O que significa", "Raiz no AT"], AP.EU_SOU, [48 * mm, 22 * mm, FW - 118 * mm, 48 * mm], link_cols=(1,), bold_first=True))
A(Spacer(1, 14))
app_head("apC", "C · As principais parábolas de Jesus", "Apêndice C — As parábolas de Jesus")
A(grid(["Parábola", "Onde está", "Ensino central"], AP.PARABOLAS, [55 * mm, 52 * mm, FW - 107 * mm], link_cols=(1,), bold_first=True)); A(PageBreak())
app_head("apD", "D · Os milagres de Jesus", "Apêndice D — Os milagres de Jesus")
A(grid(["Tipo", "Milagre", "Texto"], AP.MILAGRES, [28 * mm, 80 * mm, FW - 108 * mm], link_cols=(2,))); A(PageBreak())
app_head("apE", "E · Pequeno glossário da fé cristã", "Apêndice E — Glossário")
for term, d in sorted(AP.GLOSSARIO + EX.GLOSSARIO_EXTRA, key=lambda x: x[0]):
    A(P(f"<b>{term}.</b> {d}", S("g", spaceAfter=5)))
A(P("Cada semana também tem o seu quadro “Palavras para entender”, com três termos explicados.", small)); A(PageBreak())
app_head("apF", "F · Livros e recursos recomendados", "Apêndice F — Livros e recursos recomendados")
A(grid(["Livro", "Autor", "Por que ler"], AP.LIVROS + [("Confissão de Fé Batista de 1689 e Confissão de Fé de Westminster", "—", "Os resumos históricos da fé reformada que fundamentam este livro.")],
       [52 * mm, 34 * mm, FW - 86 * mm], bold_first=True))
A(Spacer(1, 4)); A(P(AP.LIVROS_NOTA, small)); A(Spacer(1, 6))
A(grid(["Recurso", "Para quê"], AP.EXTRAS, [52 * mm, FW - 52 * mm], bold_first=True)); A(PageBreak())
app_head("apG", "G · Os 52 versículos para memorizar", "Apêndice G — Os 52 versículos para memorizar")
for w in WEEKS:
    kv = " ".join(t for c, v, t in (bible.verses(w["key_ref"]) or []))
    A(P(f'<a href="#wk{w["n"]}" color="#8C2F39"><b>{w["n"]}.</b></a> <b>{linkref(w["key_ref"])}</b> — <i>{esc(kv)}</i>',
        S("vm", fontSize=10.3, leading=13.2, leftIndent=16, firstLineIndent=-16, spaceAfter=4)))
A(PageBreak())
app_head("apH", "H · Como explicar o Evangelho em 5 minutos", "Apêndice H — Como explicar o Evangelho")
A(fig("ponte", width=FW))
for t in ["<b>1. Deus nos ama e nos criou para Ele</b> (João 3.16).", "<b>2. O pecado nos separa de Deus</b> (Romanos 3.23; 6.23a).",
          "<b>3. Nossos esforços não constroem a ponte</b> (Efésios 2.8-9).", "<b>4. Jesus é a ponte:</b> morreu em nosso lugar e ressuscitou (1 Pedro 3.18; 1 Coríntios 15.3-4; João 14.6).",
          "<b>5. Arrependimento e fé</b> (João 1.12; Romanos 10.9). A própria fé é dom de Deus (Efésios 2.8): por isso oramos pela pessoa, e não a pressionamos.",
          "<b>6. Chame com delicadeza.</b> Não há fórmula ou oração que salve por si mesma: quem salva é Cristo, recebido pela fé que Deus concede. Anuncie com clareza, ore, convide a pessoa a ler um Evangelho com você e a ir à igreja, e confie no Espírito (João 3.8; 1 Coríntios 3.6)."]:
    A(P(t, S("ev", spaceAfter=5)))
A(PageBreak())
app_head("apI", "I · Diário de oração do casal", "Apêndice I — Diário de oração do casal")
A(Field("diario_oracao_1", 30))
A(PageBreak())
app_head("apJ", "J · Raízes reformadas: o que este livro confessa", "Apêndice J — Raízes reformadas: solas, catecismo e confissões")
A(grid(["Sola", "Significado", "Em uma frase", "Texto", "Semanas"], AP.SOLAS, [30 * mm, 34 * mm, FW - 112 * mm, 24 * mm, 24 * mm], link_cols=(3,), bold_first=True))
A(Spacer(1, 8)); A(P("As 52 perguntas do Breve Catecismo usadas no plano", h2))
A(grid(["Sem.", "Nº", "Pergunta", "Resposta"], [[f'<a href="#wk{w}" color="#8C2F39">{w}</a>', str(q), CAT.BC[q][0], CAT.BC[q][1]] for w, q in sorted(CAT.POR_SEMANA.items())],
       [11 * mm, 10 * mm, 50 * mm, FW - 71 * mm], fs=8.8))
A(Spacer(1, 8))
A(KeepTogether([P("Quem deve ser batizado? As duas respostas reformadas", h2),
   B.grid(["Breve Catecismo de Westminster (P. 95)", "Catecismo Batista (Keach)"],
          [["O batismo não deve ser ministrado aos que estão fora da igreja visível, até que professem a sua fé em Cristo e a sua obediência a Ele; mas os filhos dos que são membros da igreja visível devem ser batizados.",
            "O batismo deve ser ministrado somente aos que professam efetivamente arrependimento para com Deus, fé em nosso Senhor Jesus Cristo e obediência a Ele, e a nenhum outro."]],
          [FW / 2, FW / 2])]))
A(Spacer(1, 8))
A(KeepTogether([P("Onde cada tema aparece nas confissões", h2),
   grid(["Tema", "Semanas", "CFW cap.", "CFB 1689 cap."], AP.CONFISSOES + [["O Evangelho e o alcance da sua graça", "17, 46", "—", "20"]],
        [FW - 84 * mm, 34 * mm, 24 * mm, 26 * mm], bold_first=True)]))
A(PageBreak())
app_head("apK", "K · Playlist do ano: louvor semana a semana", "Apêndice K — Playlist do ano (Spotify)")
A(P("Toque em qualquer título para abrir a música no Spotify. Sugestão: montem juntos uma playlist colaborativa com estas músicas.", body))
rows = []
for wk in range(1, 53):
    ab, fim, sem = MU.PLANO[wk]
    rows.append([f'<a href="#wk{wk}" color="#1F3A5F"><b>{wk}</b></a>', song(ab), song(fim), song(sem[0]) + "<br/>" + song(sem[1])])
A(grid(["Sem.", "Abrir o encontro", "Encerrar o encontro", "Ouvir durante a semana"], rows, [11 * mm, 46 * mm, 46 * mm, FW - 103 * mm], fs=8.4))
A(PageBreak())
A(SetHeader("Créditos", NAVY)); A(Anchor("creditos", "Créditos e licenças", 0)); A(P("Créditos e licenças", h_app))
for t in ["<b>Textos bíblicos:</b> Bíblia Livre (BLIVRE), Copyright © Diego Santos, Mario Sérgio e Marco Teles, fevereiro de 2018. Licença Creative Commons Atribuição 4.0 Brasil (creativecommons.org/licenses/by/4.0/br/). Reprodução permitida desde que devidamente mencionados fonte e autores. A Bíblia Livre é uma atualização da tradução de João Ferreira de Almeida (1819), edição Textus Receptus.",
          "<b>Links:</b> as referências bíblicas abrem o capítulo no bible.com, na Nova Versão Internacional (NVI), para leitura do contexto e comparação de traduções.",
          "<b>Breve Catecismo de Westminster</b> (1647) e <b>Catecismo Batista</b> (1693): textos de domínio público, em tradução livre para este livro.",
          "<b>Mapas, diagramas e ilustrações:</b> desenhados especialmente para este livro; os mapas são esquemáticos e as localizações, aproximadas.",
          "<b>Revisão:</b> perspectivas de um pastor presbiteriano (Westminster), de um pastor batista reformado (1689), de um discipulador de adultos, de um teólogo bíblico e de um pastor de casais."]:
    A(P(t))
A(PageBreak())
A(SetHeader("Fim da jornada", GOLD)); A(Anchor("fim", "Concluímos a jornada", 0)); A(Spacer(1, 30 * mm))
A(P("Concluímos a jornada", S("fimT", fontName="Pop-B", fontSize=26, leading=32, textColor=NAVY, alignment=TA_CENTER))); A(Spacer(1, 6))
A(P("“Combati o bom combate, acabei a carreira, guardei a fé.” 2 Timóteo 4.7", S("fv", fontName="Crimson-I", fontSize=15, leading=20, alignment=TA_CENTER, textColor=WINE)))
A(Spacer(1, 16))
A(P("Nós lemos todo o Novo Testamento e completamos as 52 semanas de leitura, meditação e conversa, de 18 de dezembro de 2026 a 17 de dezembro de 2027, e damos graças a Deus por tudo o que Ele fez em nós e entre nós.",
    S("fx", fontSize=13, leading=18, alignment=TA_CENTER)))
A(Spacer(1, 30 * mm))
sig = Table([["______________________________", "______________________________"], [P("Assinatura", smallc), P("Assinatura", smallc)]], colWidths=[FW / 2, FW / 2])
sig.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")])); A(sig)
A(Spacer(1, 20 * mm)); A(P("Soli Deo gloria", S("sdg", fontName="Pop-B", fontSize=12, leading=16, alignment=TA_CENTER, textColor=GOLD)))

# figure index after TOC
seen, rows = set(), []
for k, n in FIG_INDEX:
    if k in seen: continue
    seen.add(k)
    rows.append([f'<a href="#fig_{k}" color="#1F3A5F">{FIG_TITLES.get(k, k)}</a>', f'<a href="#wk{n}" color="#2B2B2B">Semana {n}</a>'])
extra = [["Tabela: os Dez Mandamentos", 8], ["Tabela: o Tabernáculo aponta para Cristo", 9], ["Tabela: cinco imagens da cruz", 15],
         ["Tabela: o Pai Nosso como roteiro", 23], ["Tabela: o que Jesus faria? (situações)", 30], ["Tabela: a armadura de Deus", 47], ["Tabela: do Jardim à Cidade", 50]]
rows += [[f'<a href="#wk{n}" color="#1F3A5F">{t}</a>', f'<a href="#wk{n}" color="#2B2B2B">Semana {n}</a>'] for t, n in extra]
rows += [['<a href="#planont" color="#1F3A5F">Plano de leitura do Novo Testamento</a>', "Início"],
         ['<a href="#apK" color="#1F3A5F">Playlist do ano (Spotify)</a>', "Apêndice K"],
         ['<a href="#apA" color="#1F3A5F">Tabela: profecias cumpridas em Jesus</a>', "Apêndice A"],
         ['<a href="#apB" color="#1F3A5F">Tabela: os “Eu Sou” de Jesus</a>', "Apêndice B"],
         ['<a href="#apC" color="#1F3A5F">Tabela: as parábolas</a>', "Apêndice C"], ['<a href="#apD" color="#1F3A5F">Tabela: os milagres</a>', "Apêndice D"],
         ['<a href="#apJ" color="#1F3A5F">Tabelas: solas, catecismo e confissões</a>', "Apêndice J"]]
block = [PageBreak(), SetHeader("Sumário"), Anchor("figuras", "Índice de mapas, gráficos e tabelas", 0), P("Mapas, gráficos e tabelas", h_front),
         grid(["Recurso visual", "Onde está"], rows, [FW * 0.72, FW * 0.28])]
for j, f in enumerate(block):
    story.insert(TOC_POS + j, f)

if LIMIT < 52:
    built = {k for k, _ in FIG_INDEX}
    A(PageBreak())
    for n in range(LIMIT + 1, 53): A(Anchor(f"wk{n}", f"x{n}", 0, toc=False, outline=False))
    for k in list(FIG_TITLES) + ["nt_plano"]:
        if k not in built: A(Anchor(f"fig_{k}", k, 0, toc=False, outline=False))

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "Conhecendo_Jesus_52_semanas_2a_edicao.pdf"
    doc = Book(out)
    doc.edition = "2ª edição revisada · com todo o Novo Testamento e as leituras impressas (Bíblia Livre)"
    doc.multiBuild(story)
    print("fields:", Field.count, "unlinked:", sorted(set(B.UNLINKED))[:20])
