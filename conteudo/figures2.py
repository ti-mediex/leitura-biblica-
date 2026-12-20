import math
import numpy as np
from figures import *  # fonts, colors, save, map helpers
from figures import _poly, _line
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon, Wedge, FancyArrowPatch, Ellipse, Arc

def title(fig, t, s=None, y=0.95):
    fig.text(0.5, y, t, ha="center", fontsize=15, fontweight="bold", color=NAVY)
    if s: fig.text(0.5, y - 0.045, s, ha="center", fontsize=8.6, color=GREY)

def rbox(ax, x, y, w, h, fc, ec=None, r=1.2, lw=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec or fc, lw=lw))

def arrow(ax, a, b, c=GREY, lw=1.6, rad=0.0, ms=12):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=c, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}"))

def canvas(w, h, top=0.86):
    fig = plt.figure(figsize=(w, h), facecolor=CREAM)
    ax = fig.add_axes([0.02, 0.03, 0.96, top - 0.03]); ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")
    return fig, ax

# ---------- big region coastlines (schematic) ----------
MED_N = [(36.9, 36.2), (36.6, 35.8), (36.0, 35.9), (35.5, 35.8), (34.4, 35.85), (33.9, 35.5)] + COAST[:]
EGY = [(31.13, 33.8), (31.25, 32.3), (31.5, 31.8), (31.45, 30.6), (31.2, 29.9), (31.0, 28.5), (30.9, 27.0)]
SUEZ = [(29.97, 32.55), (29.5, 32.6), (28.8, 33.0), (28.2, 33.5), (27.73, 34.25)]
AQABA = [(27.73, 34.25), (28.2, 34.6), (28.9, 34.72), (29.53, 35.0)]
REDW = [(29.97, 32.55), (29.0, 32.65), (28.0, 33.2), (26.5, 34.1), (25.5, 34.6)]
REDE = [(29.53, 35.0), (28.5, 34.85), (28.0, 35.3), (27.0, 35.9), (26.0, 36.5)]
NILE = [(31.4, 30.4), (30.6, 31.0), (30.05, 31.23), (29.3, 31.1), (28.1, 30.75), (27.2, 31.2), (26.5, 31.7), (25.7, 32.6)]
NILE_E = [(31.42, 31.82), (30.6, 31.4), (30.05, 31.23)]
EUPH = [(38.6, 39.6), (37.6, 38.4), (36.83, 38.0), (35.95, 38.6), (35.4, 39.9), (34.55, 40.9), (34.0, 42.0),
        (33.4, 43.3), (32.54, 44.42), (31.7, 45.3), (31.0, 46.1), (30.6, 47.2), (30.4, 47.9)]
TIGR = [(38.0, 40.8), (37.2, 42.4), (36.36, 43.15), (35.5, 43.3), (34.5, 43.7), (33.3, 44.4), (32.5, 45.8),
        (31.5, 47.0), (30.9, 47.5), (30.4, 47.9)]
GULF = [(30.4, 48.2), (29.9, 48.6), (29.4, 48.0), (28.6, 48.5), (27.5, 49.8), (26.5, 50.2), (25.6, 51.5)]

def big_base(ax, x0, x1, y0, y1):
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1 / math.cos(math.radians(31))); ax.set_facecolor(SAND)
    med = [(y1 + 2, x0 - 2)] + MED_N + EGY + [(30.9, x0 - 2)]
    _poly(ax, med, facecolor=SEA, edgecolor="#7FA7C2", lw=1)
    _poly(ax, REDW + [(y0 - 2, 34.6), (y0 - 2, 37.5)] + REDE[::-1] + AQABA[::-1][1:] + SUEZ[::-1][1:],
          facecolor=SEA, edgecolor="#7FA7C2", lw=1)
    _poly(ax, [(y0 - 2, 52), (y0 - 2, 48.4)] + GULF[::-1] + [(30.4, 52)], facecolor=SEA, edgecolor="#7FA7C2", lw=1)
    for r in (NILE, NILE_E, EUPH, TIGR):
        _line(ax, r, color="#5E8DAE", lw=1.6)
    for p in (GALILEE, DEAD):
        _poly(ax, p, facecolor=SEA, edgecolor="#5E8DAE", lw=0.8)
    _line(ax, JORDAN_S, color="#5E8DAE", lw=1)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color(NAVY); s.set_linewidth(1.4)

def place(ax, name, la, lo, side="r", c=INK, ms=5, fs=7.6, bold=False):
    ax.plot(lo, la, "o", ms=ms, color=c, mec="white", mew=0.8, zorder=5)
    ax.text(lo + (0.18 if side == "r" else -0.18), la, name, fontsize=fs, ha="left" if side == "r" else "right",
            va="center", color=c, fontweight="bold" if bold else "normal", zorder=6)

def route(ax, pts, c=WINE):
    xs = [lo for la, lo in pts]; ys = [la for la, lo in pts]
    ax.plot(xs, ys, color=c, lw=2.2, ls="--", zorder=4)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ax.annotate("", xy=((a[1] + b[1]) / 2 + (b[1] - a[1]) * 0.05, (a[0] + b[0]) / 2 + (b[0] - a[0]) * 0.05),
                    xytext=((a[1] + b[1]) / 2, (a[0] + b[0]) / 2),
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=1.8), zorder=4)

def fig_mapa_abraao():
    fig = plt.figure(figsize=(9, 6.6), facecolor=CREAM)
    ax = fig.add_axes([0.03, 0.05, 0.94, 0.82]); big_base(ax, 28.5, 50.5, 24.5, 39)
    band = [(37.5, 36.5), (37.2, 40), (36.4, 43.5), (34.0, 45.5), (31.0, 47.8), (30.4, 46.2), (32.5, 43.6),
            (34.8, 41.0), (35.6, 38.4), (34.0, 36.6), (31.2, 35.4), (31.0, 34.6), (33.6, 35.6), (35.8, 36.0)]
    _poly(ax, band, facecolor=OLIVE, alpha=0.18, edgecolor="none")
    ax.text(41.5, 36.85, "CRESCENTE FÉRTIL", fontsize=9, color=OLIVE, fontweight="bold", rotation=-8)
    pts = [(30.96, 46.10), (36.87, 39.03), (33.51, 36.29), (32.21, 35.28), (31.93, 35.22), (29.85, 31.25),
           (31.93, 35.22), (31.53, 35.10), (31.25, 34.79)]
    route(ax, pts[:6]); route(ax, pts[5:7], c=PLUM); route(ax, pts[6:], c=PLUM)
    for n, la, lo, s, b in [("Ur dos caldeus", 30.96, 46.10, "r", 1), ("Harã", 36.87, 39.03, "r", 1), ("Damasco", 33.51, 36.29, "r", 0),
                            ("Siquém", 32.21, 35.28, "r", 0), ("Betel", 31.93, 35.22, "l", 0), ("Hebrom", 31.53, 35.10, "l", 1),
                            ("Berseba", 31.25, 34.79, "l", 0), ("Egito (Mênfis)", 29.85, 31.25, "l", 1),
                            ("Babilônia", 32.54, 44.42, "l", 0), ("Nínive", 36.36, 43.15, "r", 0), ("Moriá (Jerusalém)", 31.78, 35.23, "r", 0)]:
        place(ax, n, la, lo, s, c=NAVY if b else INK, bold=bool(b))
    ax.text(33.0, 33.2, "Mar\nMediterrâneo", color="#3F6E8F", fontsize=8.5, style="italic", ha="center")
    ax.text(49.6, 28.4, "Golfo\nPérsico", color="#3F6E8F", fontsize=8, style="italic", ha="center")
    ax.text(35.9, 25.6, "Mar\nVermelho", color="#3F6E8F", fontsize=8, style="italic", ha="center")
    ax.text(41.0, 33.7, "Eufrates", color="#3F6E8F", fontsize=7.5, style="italic", rotation=-38)
    ax.text(44.0, 34.4, "Tigre", color="#3F6E8F", fontsize=7.5, style="italic", rotation=-60)
    ax.text(30.9, 27.3, "Nilo", color="#3F6E8F", fontsize=7.5, style="italic", rotation=80)
    ax.text(29.0, 37.9, "1. Ur → Harã (Gn 11.31)\n2. Harã → Canaã (Gn 12.1-6)\n3. Fome: descida ao Egito (Gn 12.10)\n4. Volta: Betel, Hebrom, Berseba (Gn 13; 21)",
            fontsize=7.6, color=INK, va="top", bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=WINE, lw=0.8))
    title(fig, "A jornada de Abraão", "c. 2000 a.C. · mais de 1.500 km a pé, confiando numa promessa (Hb 11.8) · mapa esquemático")
    save(fig, "mapa_abraao")

def fig_mapa_exodo():
    fig = plt.figure(figsize=(7.6, 7.6), facecolor=CREAM)
    ax = fig.add_axes([0.03, 0.05, 0.94, 0.82]); big_base(ax, 30.6, 36.6, 27.3, 32.6)
    pts = [(30.80, 31.83), (30.55, 32.10), (30.2, 32.45), (29.6, 32.75), (29.0, 33.1), (28.54, 33.98), (29.4, 34.5),
           (30.60, 34.40), (30.1, 35.1), (30.6, 35.65), (31.3, 35.75), (31.77, 35.73), (31.86, 35.44)]
    route(ax, pts)
    for n, la, lo, s, b in [("Ramessés (Gósen)", 30.80, 31.83, "l", 1), ("Sucote", 30.55, 32.10, "r", 0),
                            ("Travessia do mar\n(local tradicional)", 30.15, 32.45, "l", 1), ("Mara", 29.6, 32.75, "l", 0),
                            ("Monte Sinai\n(Jebel Musa, tradicional)", 28.54, 33.98, "l", 1), ("Cades-Barneia", 30.60, 34.40, "r", 1),
                            ("Edom", 30.3, 35.4, "r", 0), ("Moabe", 31.4, 35.9, "r", 0), ("Monte Nebo", 31.77, 35.73, "r", 1),
                            ("Jericó", 31.86, 35.44, "l", 1), ("Jerusalém", 31.78, 35.23, "l", 0)]:
        place(ax, n, la, lo, s, c=NAVY if b else INK, bold=bool(b), fs=7.3)
    ax.text(31.9, 32.3, "Mar Mediterrâneo", color="#3F6E8F", fontsize=8.5, style="italic")
    ax.text(32.55, 28.3, "Golfo de\nSuez", color="#3F6E8F", fontsize=7.5, style="italic", ha="center")
    ax.text(35.25, 28.4, "Golfo de\nÁcaba", color="#3F6E8F", fontsize=7.5, style="italic", ha="center")
    ax.text(33.7, 29.5, "PENÍNSULA\nDO SINAI", color=WINE, alpha=0.55, fontsize=9, fontweight="bold", ha="center")
    ax.text(30.7, 27.45, "Êx 12–14: Páscoa e saída\nÊx 19–20: a Lei no Sinai\nNm 13–14: 40 anos no deserto\nDt 34: Moisés vê a terra do Nebo\nJs 3–6: Jordão e Jericó",
            fontsize=7.3, va="bottom", bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=WINE, lw=0.8))
    title(fig, "O Êxodo: do Egito à Terra Prometida", "Rota tradicional (há outras propostas) · mapa esquemático")
    save(fig, "mapa_exodo")

def fig_jerusalem():
    fig, ax = canvas(8.4, 7.0)
    ax.set_ylim(-7, 70)
    wall = [(22, 12), (20, 32), (24, 46), (36, 58), (58, 60), (66, 54), (66, 30), (62, 14), (52, 6), (38, 5)]
    ax.add_patch(Polygon(wall, closed=True, fc="#EFE3C8", ec="#8A6E3A", lw=3, ls="-"))
    ax.add_patch(Rectangle((48, 30), 16, 20, fc="#E2CFA0", ec=INK, lw=1.2))
    ax.add_patch(Rectangle((53.5, 38), 5, 6, fc=GOLD, ec=INK))
    ax.text(56, 47.3, "MONTE DO TEMPLO", ha="center", fontsize=7.5, fontweight="bold", color=INK)
    ax.text(56, 33.2, "Templo de\nHerodes", ha="center", fontsize=6.8)
    ax.add_patch(Rectangle((50, 50.2), 7, 4.5, fc="#B9A68A", ec=INK)); ax.text(53.5, 52.4, "Antônia", ha="center", fontsize=6.4)
    ax.add_patch(Rectangle((23, 33), 8, 6, fc="#C8B48E", ec=INK)); ax.text(27, 30.6, "Palácio de\nHerodes", ha="center", fontsize=6.4, va="top")
    def pt(x, y, t, c=WINE, ha="left", dx=1.2, m="o"):
        ax.plot(x, y, m, ms=7, color=c, mec="white", zorder=5); ax.text(x + (dx if ha == "left" else -dx), y, t, fontsize=7, ha=ha, va="center", color=c, fontweight="bold")
    pt(14, 46, "Gólgota\n(local tradicional)", c=WINE, ha="right", m="P")
    pt(15.5, 41, "Túmulo no jardim", c=PLUM, ha="right")
    pt(57, 57, "Tanque de Betesda (Jo 5)", c=TEAL)
    pt(36, 10, "Cenáculo (trad.)", c=NAVY, ha="right")
    pt(50, 8.5, "Tanque de Siloé (Jo 9)", c=TEAL)
    ax.plot([70, 72, 71, 69], [62, 40, 20, 4], color="#5E8DAE", lw=2.5)
    ax.text(73, 30, "Vale do Cedrom", rotation=-85, fontsize=7.4, color="#3F6E8F", style="italic")
    ax.add_patch(Ellipse((88, 36), 18, 34, fc="#C7D3A8", ec=OLIVE))
    ax.text(88, 49, "MONTE DAS\nOLIVEIRAS", ha="center", fontsize=7.4, fontweight="bold", color=OLIVE)
    pt(78, 37, "Getsêmani\n(Mt 26.36)", c=OLIVE)
    ax.annotate("para Betânia (3 km)\nJo 11.18", xy=(99, 30), xytext=(88, 22), fontsize=6.8, color=INK, ha="center",
                arrowprops=dict(arrowstyle="-|>", color=GREY))
    route_pts = [(36, 10), (60, 10), (72, 25), (78, 37), (62, 52), (30, 38), (14, 46)]
    ax.plot([p[0] for p in route_pts], [p[1] for p in route_pts], ls=":", color=WINE, lw=1.6, zorder=3)
    ax.text(2, -4.5, "Pontilhado: o caminho de Jesus na noite e na manhã da Paixão — Ceia (cenáculo) → Getsêmani → presos\n"
                  "e julgamentos (sumo sacerdote, Pilatos, Herodes) → Gólgota. Locais aproximados.", fontsize=6.8, color=INK)
    ax.annotate("N", xy=(96, 66), xytext=(96, 59), ha="center", fontsize=10, fontweight="bold", color=NAVY,
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6))
    title(fig, "Jerusalém no tempo de Jesus", "Planta esquemática dos lugares da última semana")
    save(fig, "jerusalem")

def fig_festas():
    fests = [("Páscoa", "14 Nisã", "Lv 23.5", "Morte de Cristo, nosso Cordeiro", "1Co 5.7", WINE),
             ("Pães asmos", "15-21 Nisã", "Lv 23.6", "Vida sem o “fermento” do pecado; sepultura", "1Co 5.8", ORANGE),
             ("Primícias", "dia após o sábado", "Lv 23.10", "Ressurreição: Cristo, as primícias", "1Co 15.20", GOLD),
             ("Pentecostes", "50 dias depois", "Lv 23.16", "Descida do Espírito; colheita de almas", "At 2.1-41", OLIVE),
             ("Trombetas", "1 Tisri", "Lv 23.24", "A trombeta da volta de Cristo", "1Ts 4.16", TEAL),
             ("Expiação", "10 Tisri", "Lv 23.27", "O sacrifício único do Sumo Sacerdote", "Hb 9.11-12", NAVY),
             ("Tabernáculos", "15-21 Tisri", "Lv 23.34", "Deus habita com seu povo", "Jo 1.14; Ap 21.3", PLUM)]
    fig, ax = canvas(10, 5.2, top=0.85)
    w = 100 / 7
    for i, (n, d, r, f, nt, c) in enumerate(fests):
        x = i * w
        rbox(ax, x + 0.5, 5, w - 1, 50, "white", c, lw=1.5)
        rbox(ax, x + 0.5, 45, w - 1, 10, c)
        ax.text(x + w / 2, 50, n, ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        ax.text(x + w / 2, 41.5, d, ha="center", fontsize=6.8, color=GREY)
        ax.text(x + w / 2, 37.5, r, ha="center", fontsize=6.8, color=c, fontweight="bold")
        ax.text(x + w / 2, 33, "↓", ha="center", fontsize=14, color=c)
        ax.text(x + w / 2, 22, "\n".join(_wrap(f, 17)), ha="center", va="center", fontsize=7, color=INK)
        ax.text(x + w / 2, 9, nt, ha="center", fontsize=6.8, color=c, fontweight="bold")
    ax.text(1, 58, "PRIMAVERA (já cumpridas na 1ª vinda)", fontsize=7.5, color=WINE, fontweight="bold")
    ax.text(58, 58, "OUTONO (apontam também para a consumação)", fontsize=7.5, color=NAVY, fontweight="bold")
    title(fig, "As festas de Israel (Levítico 23) e seu cumprimento em Cristo", "Sombras das coisas futuras; a realidade é Cristo (Cl 2.16-17)", y=0.96)
    save(fig, "festas")

def _wrap(t, n):
    words, lines, cur = t.split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) + 1 > n and cur: lines.append(cur); cur = w_
        else: cur = (cur + " " + w_).strip()
    lines.append(cur); return lines

def fig_aliancas():
    al = [("Adão", "Gn 1–3", "Vida pela obediência;\nna queda, a promessa\ndo Descendente (3.15)", NAVY),
          ("Noé", "Gn 9", "Preservação da\ncriação; o arco-íris", TEAL),
          ("Abraão", "Gn 12; 15; 17", "Terra, descendência e\nbênção às nações;\njustiça pela fé", OLIVE),
          ("Moisés", "Êx 19–24", "Um povo santo;\na Lei e os sacrifícios\n(sombras)", ORANGE),
          ("Davi", "2Sm 7", "Um Rei eterno da\ndescendência de Davi", WINE),
          ("Nova Aliança", "Jr 31.31-34; Lc 22.20", "Lei no coração, perdão\ncompleto, Espírito:\nem Jesus", GOLD)]
    fig, ax = canvas(10, 4.6)
    w = 100 / 6
    ax.plot([3, 97], [30, 30], color=GOLD, lw=3, zorder=0)
    for i, (n, r, d, c) in enumerate(al):
        x = i * w + w / 2
        ax.plot(x, 30, "o", ms=26, color=c, mec="white", mew=2.5)
        ax.text(x, 30, str(i + 1), ha="center", va="center", color="white", fontsize=11, fontweight="bold")
        ax.text(x, 42, n, ha="center", fontsize=10, fontweight="bold", color=c)
        ax.text(x, 38, r, ha="center", fontsize=6.8, color=GREY)
        ax.text(x, 22, d, ha="center", va="top", fontsize=7, color=INK, linespacing=1.25)
    ax.text(50, 3, "A teologia reformada vê aqui o desenrolar de uma única aliança da graça, cumprida em Cristo (CFW / CFB 1689, cap. 7)",
            ha="center", fontsize=7.8, color=NAVY, fontweight="bold")
    title(fig, "As alianças de Deus: uma promessa, uma história", "Cada aliança acrescenta luz à promessa de Gênesis 3.15")
    save(fig, "aliancas")

def fig_ordo():
    steps = [("Presciência", "amor eterno de Deus\n(Rm 8.29; Ef 1.4)"), ("Predestinação", "destinados a ser\ncomo Cristo (Rm 8.29)"),
             ("Chamado", "eficaz, pela Palavra\ne pelo Espírito (Jo 6.44)"), ("Justificação", "declarados justos\npela fé (Rm 5.1)"),
             ("Glorificação", "corpo e alma perfeitos\nna volta de Cristo (Fp 3.21)")]
    fig, ax = canvas(10, 4.8)
    cols = [PLUM, NAVY, TEAL, OLIVE, GOLD]
    for i, ((n, d), c) in enumerate(zip(steps, cols)):
        x = 10 + i * 20
        ax.add_patch(Ellipse((x, 36), 17, 12, fc="none", ec=c, lw=5))
        ax.text(x, 36, n, ha="center", va="center", fontsize=8.6, fontweight="bold", color=c)
        ax.text(x, 25, d, ha="center", va="top", fontsize=6.9, color=INK)
    ax.text(50, 50, "“Aos que predestinou, a esses também chamou; aos que chamou, a esses também justificou;\naos que justificou, a esses também glorificou.” Romanos 8.30 (BLIVRE)",
            ha="center", fontsize=7.6, style="italic", color=INK)
    ax.text(50, 9, "Unidos a Cristo pela fé, recebemos também: regeneração (Jo 3) · fé e arrependimento (At 11.18) · adoção (Gl 4.5)\n"
                   "· santificação (1Ts 4.3) · perseverança até o fim (Fp 1.6). Nenhum elo se rompe: a salvação é obra de Deus do começo ao fim.",
            ha="center", fontsize=7.2, color=NAVY)
    title(fig, "A “corrente de ouro” da salvação", "Romanos 8.29-30 · a ordem da salvação (ordo salutis)")
    save(fig, "ordo")

def fig_oficios():
    fig = plt.figure(figsize=(7.4, 6.2), facecolor=CREAM)
    ax = fig.add_axes([0, 0.02, 1, 0.84]); ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.4, 1.75); ax.axis("off"); ax.set_aspect("equal")
    P_ = [("PROFETA", (0, 1.0), NAVY, "Revela Deus\nJo 1.18; Hb 1.1-2", "AT: Moisés, Isaías"),
          ("SACERDOTE", (-1.05, -0.7), WINE, "Oferece-se e intercede\nHb 7.25; 9.12", "AT: Arão"),
          ("REI", (1.05, -0.7), GOLD, "Governa e defende\nAp 19.16; Ef 1.22", "AT: Davi")]
    ax.add_patch(Polygon([p[1] for p in P_], closed=True, fc="none", ec=GREY, lw=2))
    for n, (x, y), c, d, at in P_:
        ax.add_patch(Circle((x, y), 0.3, fc=c, ec="white", lw=3))
        ax.text(x, y, n, ha="center", va="center", color="white", fontsize=8.4, fontweight="bold")
        ax.text(x, y - 0.42 if y < 0 else y + 0.36, d, ha="center", va="top" if y < 0 else "bottom", fontsize=7.6, color=INK)
        ax.text(x, y - 0.75 if y < 0 else y + 0.62, at, ha="center", fontsize=7, color=GREY, va="top" if y < 0 else "bottom")
    ax.add_patch(Circle((0, -0.1), 0.34, fc=OLIVE, ec="white", lw=3))
    ax.text(0, -0.05, "CRISTO", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
    ax.text(0, -0.2, "o Ungido", ha="center", va="center", color="white", fontsize=7)
    fig.text(0.5, 0.95, "Os três ofícios de Cristo", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.91, "Breve Catecismo, perguntas 23–26 · CFW 8 · CFB 1689, 8", ha="center", fontsize=8.5, color=GREY)
    save(fig, "oficios")

def fig_ja_ainda():
    fig, ax = canvas(9.6, 4.4)
    ax.add_patch(FancyArrowPatch((4, 38), (70, 38), arrowstyle="-|>", mutation_scale=18, color=NAVY, lw=8))
    ax.text(30, 44, "ESTA ERA PRESENTE (pecado, morte, sofrimento)", ha="center", fontsize=8.5, color=NAVY, fontweight="bold")
    ax.add_patch(FancyArrowPatch((40, 22), (97, 22), arrowstyle="-|>", mutation_scale=18, color=GOLD, lw=8))
    ax.text(70, 14, "A ERA VINDOURA (o Reino de Deus)", ha="center", fontsize=8.5, color="#8A6E12", fontweight="bold")
    ax.add_patch(Rectangle((40, 18), 30, 24, fc=OLIVE, alpha=0.13, ec=OLIVE, ls="--"))
    ax.text(55, 30, "NÓS VIVEMOS AQUI\n“já” e “ainda não”", ha="center", va="center", fontsize=8.5, color=OLIVE, fontweight="bold")
    ax.plot([40, 40], [8, 50], color=WINE, lw=1.5); ax.text(40, 52, "1ª vinda de Cristo\ncruz e ressurreição", ha="center", fontsize=7.3, color=WINE)
    ax.plot([70, 70], [8, 50], color=PLUM, lw=1.5); ax.text(70, 52, "2ª vinda de Cristo\nnova criação", ha="center", fontsize=7.3, color=PLUM)
    ax.text(55, 4, "Já: perdão, Espírito, vida nova, Igreja · Ainda não: corpo ressuscitado, fim da dor, mundo restaurado", ha="center", fontsize=7.4, color=INK)
    title(fig, "O Reino: já, mas ainda não", "Mc 1.15; Lc 17.21; Ap 21.4")
    save(fig, "ja_ainda")

def fig_usos_lei():
    items = [("ESPELHO", "Mostra o nosso pecado\ne nos leva a Cristo", "Rm 3.20; Gl 3.24", WINE),
             ("FREIO", "Restringe o mal na\nsociedade", "1Tm 1.9-10", NAVY),
             ("REGRA", "Guia o cristão em\ngratidão e amor", "Sl 119.105; Jo 14.15", OLIVE)]
    fig, ax = canvas(9, 3.9)
    for i, (n, d, r, c) in enumerate(items):
        x = 3 + i * 33
        rbox(ax, x, 5, 29, 44, "white", c, lw=2)
        ax.add_patch(Circle((x + 14.5, 38), 6.5, fc=c))
        ax.text(x + 14.5, 38, str(i + 1), ha="center", va="center", color="white", fontsize=16, fontweight="bold")
        ax.text(x + 14.5, 26, n, ha="center", fontsize=11, fontweight="bold", color=c)
        ax.text(x + 14.5, 20, d, ha="center", va="top", fontsize=7.8, color=INK)
        ax.text(x + 14.5, 8, r, ha="center", fontsize=7.2, color=c)
    title(fig, "Os três usos da Lei de Deus", "Calvino, Institutas II.7 · CFW e CFB 1689, cap. 19")
    save(fig, "usos_lei")

def fig_duas_naturezas():
    fig, ax = canvas(9, 5.0)
    rbox(ax, 3, 8, 42, 40, "#EEF2F7", NAVY, lw=1.5); rbox(ax, 55, 8, 42, 40, "#F7ECEC", WINE, lw=1.5)
    ax.text(24, 43, "VERDADEIRO DEUS", ha="center", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.text(76, 43, "VERDADEIRO HOMEM", ha="center", fontsize=10.5, fontweight="bold", color=WINE)
    L = ["Perdoa pecados (Mc 2.5-7)", "Acalma o mar (Mc 4.39)", "Recebe adoração (Jo 20.28)", "“EU SOU” (Jo 8.58)", "Criador de tudo (Cl 1.16)"]
    R = ["Nasceu e cresceu (Lc 2.52)", "Teve fome e sede (Mt 4.2; Jo 19.28)", "Cansou e dormiu (Jo 4.6)", "Chorou (Jo 11.35)", "Morreu (Mc 15.37)"]
    for i, (a, b) in enumerate(zip(L, R)):
        ax.text(6, 36 - i * 5.6, "• " + a, fontsize=8, color=INK); ax.text(58, 36 - i * 5.6, "• " + b, fontsize=8, color=INK)
    ax.add_patch(Circle((50, 28), 6.5, fc=GOLD, ec="white", lw=2.5)); ax.text(50, 28, "UMA\nPESSOA", ha="center", va="center", fontsize=7.4, color="white", fontweight="bold")
    ax.text(50, 3, "Concílio de Calcedônia (451): duas naturezas “sem confusão, sem mudança, sem divisão, sem separação”", ha="center", fontsize=7.8, color=INK)
    title(fig, "Jesus Cristo: duas naturezas, uma pessoa", "Por isso Ele é o único mediador entre Deus e os homens (1Tm 2.5)")
    save(fig, "duas_naturezas")

def fig_vida_jesus():
    ev = [(0, "Nascimento em Belém", "c. 6-4 a.C.", GOLD), (8, "Infância em Nazaré", "Lc 2.39-52", GREY), (30, "Batismo e tentação", "c. 26-29 d.C.", TEAL),
          (40, "Ministério na Galileia", "Mc 1–9", OLIVE), (62, "Rumo a Jerusalém", "Lc 9.51–19", ORANGE), (78, "Semana Santa", "Mc 11–15", WINE),
          (86, "Ressurreição", "1Co 15.4", GOLD), (94, "Ascensão (40 dias)", "At 1.3-11", PLUM)]
    fig, ax = canvas(10, 3.8)
    ax.plot([2, 98], [30, 30], color=INK, lw=2)
    for i, (x, t, d, c) in enumerate(ev):
        X = 9 + x * 0.86; up = i % 2 == 0
        ax.plot(X, 30, "o", ms=10, color=c, mec="white", mew=2)
        y = 42 if up else 16
        ax.plot([X, X], [30, y - (3 if up else -3)], color=c, lw=1)
        ax.text(X, y, t, ha="center", fontsize=7.8, fontweight="bold", color=c)
        ax.text(X, y - 4.2 if up else y - 4.2, d, ha="center", fontsize=6.8, color=GREY)
    ax.add_patch(Rectangle((9 + 30 * 0.86, 27.5), (86 - 30) * 0.86, 5, fc=OLIVE, alpha=0.18))
    ax.text(9 + 57 * 0.86, 24, "cerca de 3 anos de ministério público", ha="center", fontsize=7.2, color=OLIVE)
    title(fig, "A vida de Jesus em uma linha", "Datas aproximadas")
    save(fig, "vida_jesus")

def fig_aparicoes():
    ap = [("Maria Madalena", "Jo 20.11-18"), ("As mulheres", "Mt 28.9-10"), ("Pedro", "Lc 24.34"), ("Dois em Emaús", "Lc 24.13-32"),
          ("Os discípulos (sem Tomé)", "Jo 20.19-23"), ("Os discípulos com Tomé", "Jo 20.26-29"), ("Sete à beira do mar", "Jo 21.1-23"),
          ("Os Onze no monte", "Mt 28.16-20"), ("Mais de 500 irmãos", "1Co 15.6"), ("Tiago", "1Co 15.7"), ("Na ascensão", "At 1.3-11"), ("Paulo (depois)", "1Co 15.8")]
    fig, ax = canvas(9.4, 5.4)
    for i, (n, r) in enumerate(ap):
        col = i // 6; row = i % 6
        x = 4 + col * 48; y = 50 - row * 8.2
        ax.add_patch(Circle((x + 2, y + 1.6), 2.4, fc=GOLD if col == 0 else OLIVE, ec="white"))
        ax.text(x + 2, y + 1.5, str(i + 1), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        ax.text(x + 6, y + 1.6, n, fontsize=9, color=INK, fontweight="bold", va="center")
        ax.text(x + 6, y - 1.9, r, fontsize=7.4, color=GREY, va="center")
    ax.text(50, 0.5, "Domingo da ressurreição (1–5) e os 40 dias seguintes (6–11). Sequência aproximada.", ha="center", fontsize=7.4, color=GREY)
    title(fig, "Testemunhas do Ressuscitado", "“Apareceu... a mais de quinhentos irmãos de uma vez” (1Co 15.6)")
    save(fig, "aparicoes")

def fig_atos18():
    fig = plt.figure(figsize=(7, 6.2), facecolor=CREAM)
    ax = fig.add_axes([0, 0.02, 1, 0.84]); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.35, 1.35); ax.axis("off"); ax.set_aspect("equal")
    for r, c, t, d in [(1.3, PLUM, "ATÉ OS CONFINS DA TERRA", "At 13–28: Paulo, Ásia, Europa, Roma"),
                       (0.9, OLIVE, "JUDEIA E SAMARIA", "At 8–12: Filipe, Pedro, Cornélio"),
                       (0.5, WINE, "JERUSALÉM", "At 1–7: Pentecostes")]:
        ax.add_patch(Circle((0, 0), r, fc=c, alpha=0.85, ec="white", lw=3))
        ax.text(0, r - 0.17, t, ha="center", va="center", color="white", fontsize=9 if r > 0.6 else 8.5, fontweight="bold")
        ax.text(0, r - 0.3, d, ha="center", va="center", color="white", fontsize=7)
    ax.text(0, -0.05, "o Espírito\nSanto", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    ax.text(0, -1.25, "…e hoje: o Brasil, a sua cidade, a sua casa.", ha="center", fontsize=8.6, color=NAVY, style="italic")
    fig.text(0.5, 0.95, "Atos 1.8: o Evangelho em círculos que se ampliam", ha="center", fontsize=14, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.91, "“Recebereis poder... e sereis minhas testemunhas”", ha="center", fontsize=8.6, color=GREY)
    save(fig, "atos18")

def fig_semeador():
    soils = [("À beira do caminho", "Ouve e não entende;\no maligno arrebata", "Mt 13.19", GREY),
             ("Terreno pedregoso", "Recebe com alegria,\nmas não tem raiz", "Mt 13.20-21", ORANGE),
             ("Entre espinhos", "Os cuidados e as riquezas\nsufocam a Palavra", "Mt 13.22", WINE),
             ("Boa terra", "Ouve, entende e\ndá fruto (30, 60, 100)", "Mt 13.23", OLIVE)]
    fig, ax = canvas(10, 4.2)
    for i, (n, d, r, c) in enumerate(soils):
        x = 2 + i * 24.5
        rbox(ax, x, 4, 22.5, 46, "white", c, lw=1.6)
        ax.add_patch(Rectangle((x + 2, 32), 18.5, 5, fc="#8A6E3A" if i != 1 else "#9E9E9E"))
        if i == 3:
            for k in range(5):
                ax.plot([x + 4 + k * 3.6] * 2, [37, 46], color=OLIVE, lw=2); ax.plot(x + 4 + k * 3.6, 46.5, "o", color=GOLD, ms=5)
        elif i == 2:
            for k in range(5): ax.plot([x + 4 + k * 3.6, x + 5 + k * 3.6], [37, 42], color="#6B4E2E", lw=1.5); ax.plot([x + 5 + k * 3.6, x + 4 + k * 3.6], [37, 41], color="#6B4E2E", lw=1.5)
        elif i == 1:
            for k in range(4): ax.plot([x + 5 + k * 4] * 2, [37, 40], color=OLIVE, lw=1.4)
        else:
            for k in range(6): ax.plot(x + 4 + k * 3, 38, "o", color="#6B4E2E", ms=2.5)
        ax.text(x + 11.25, 27, n, ha="center", fontsize=8.6, fontweight="bold", color=c)
        ax.text(x + 11.25, 21, d, ha="center", va="top", fontsize=7.4, color=INK)
        ax.text(x + 11.25, 7, r, ha="center", fontsize=7.2, color=c)
    title(fig, "A parábola do semeador: quatro corações", "Mateus 13.1-23 · que tipo de solo está o meu coração hoje?")
    save(fig, "semeador")

def fig_videira():
    fig = plt.figure(figsize=(7.4, 6.0), facecolor=CREAM)
    ax = fig.add_axes([0, 0.02, 1, 0.84]); ax.set_xlim(0, 100); ax.set_ylim(0, 80); ax.axis("off")
    ax.plot([50, 50], [5, 60], color="#6B4E2E", lw=10, solid_capstyle="round")
    branches = [((50, 20), (20, 35)), ((50, 28), (82, 42)), ((50, 40), (18, 58)), ((50, 50), (84, 66)), ((50, 58), (35, 75))]
    for (a, b) in branches:
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#7A5A3A", lw=5, solid_capstyle="round")
        for k in range(6):
            ax.plot(b[0] + (k % 3 - 1) * 2.2, b[1] - 3 - (k // 3) * 2.6, "o", ms=8, color=PLUM, mec="white", mew=0.6)
        ax.add_patch(Ellipse(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 3), 8, 4.5, fc=OLIVE, alpha=0.9))
    ax.text(56, 10, "A VIDEIRA: Jesus", fontsize=10, color="#6B4E2E", fontweight="bold")
    ax.text(3, 47, "OS RAMOS: nós", fontsize=10, color=OLIVE, fontweight="bold")
    ax.text(80, 18, "O FRUTO:\no caráter de Cristo\n(Gl 5.22)", fontsize=9, color=PLUM, fontweight="bold", ha="center")
    ax.text(15, 14, "O AGRICULTOR: o Pai\nque poda para mais fruto\n(Jo 15.2)", fontsize=9, color=NAVY, fontweight="bold", ha="center")
    fig.text(0.5, 0.95, "“Eu sou a videira, vós as varas”", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.91, "João 15.1-8 · permanecer é a única maneira de dar fruto", ha="center", fontsize=8.6, color=GREY)
    save(fig, "videira")

def fig_armadura():
    fig = plt.figure(figsize=(7.6, 7.2), facecolor=CREAM)
    ax = fig.add_axes([0, 0.02, 1, 0.86]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    S_ = "#9AA6B2"
    ax.add_patch(Ellipse((50, 82), 14, 15, fc="#E8C9A7", ec=INK))  # head
    ax.add_patch(Wedge((50, 84), 9, 0, 180, fc=S_, ec=INK)); ax.add_patch(Rectangle((49, 92), 2, 6, fc=WINE))  # helmet
    ax.add_patch(Polygon([(38, 72), (62, 72), (60, 46), (40, 46)], fc=S_, ec=INK))  # breastplate
    ax.add_patch(Rectangle((39, 42), 22, 5, fc="#8A6E3A", ec=INK))  # belt
    ax.add_patch(Polygon([(40, 42), (60, 42), (62, 28), (38, 28)], fc=WINE, ec=INK, alpha=0.8))  # tunic
    ax.add_patch(Rectangle((41, 8), 7, 20, fc="#E8C9A7", ec=INK)); ax.add_patch(Rectangle((52, 8), 7, 20, fc="#E8C9A7", ec=INK))
    ax.add_patch(Rectangle((39.5, 4), 9.5, 6, fc="#6B4E2E", ec=INK)); ax.add_patch(Rectangle((51, 4), 9.5, 6, fc="#6B4E2E", ec=INK))
    ax.add_patch(Ellipse((28, 55), 16, 30, fc=NAVY, ec=INK)); ax.add_patch(Circle((28, 55), 2.5, fc=GOLD))  # shield
    ax.add_patch(Polygon([(71, 70), (73, 70), (73, 34), (72, 31), (71, 34)], fc="#C0C8D0", ec=INK)); ax.add_patch(Rectangle((68, 70), 8, 2, fc="#6B4E2E"))
    labels = [("Capacete da salvação", (50, 93), (66, 95)), ("Couraça da justiça", (55, 60), (70, 80)),
              ("Cinto da verdade", (60, 44), (76, 46)), ("Espada do Espírito:\na Palavra de Deus", (73, 50), (77, 60)),
              ("Escudo da fé", (22, 62), (4, 80)), ("Calçados do Evangelho\nda paz", (44, 6), (4, 14))]
    for t, a, b in labels:
        ax.annotate(t, xy=a, xytext=b, fontsize=8.2, color=NAVY, fontweight="bold",
                    ha="left" if b[0] > 50 else "left", arrowprops=dict(arrowstyle="-", color=GREY, lw=1))
    ax.text(4, 36, "+ ORAÇÃO\nem todo tempo\n(Ef 6.18)", fontsize=9, color=OLIVE, fontweight="bold")
    fig.text(0.5, 0.95, "A armadura de Deus", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.915, "Efésios 6.10-18 · inspirada no soldado romano que Paulo via na prisão", ha="center", fontsize=8.5, color=GREY)
    save(fig, "armadura")

def fig_criacao():
    left = [("Dia 1", "Luz e trevas"), ("Dia 2", "Céu e águas"), ("Dia 3", "Terra seca e plantas")]
    right = [("Dia 4", "Sol, lua e estrelas"), ("Dia 5", "Aves e peixes"), ("Dia 6", "Animais e o ser humano")]
    fig, ax = canvas(9, 5.0)
    ax.text(25, 52, "DEUS FORMA (reinos)", ha="center", fontsize=10, fontweight="bold", color=NAVY)
    ax.text(75, 52, "DEUS ENCHE (habitantes)", ha="center", fontsize=10, fontweight="bold", color=OLIVE)
    for i, ((a, b), (c, d)) in enumerate(zip(left, right)):
        y = 40 - i * 12
        rbox(ax, 5, y, 40, 9, "#EEF2F7", NAVY); rbox(ax, 55, y, 40, 9, PALE := "#EEF3E8", OLIVE)
        ax.text(9, y + 4.5, a, fontsize=9, fontweight="bold", color=NAVY, va="center"); ax.text(20, y + 4.5, b, fontsize=9, color=INK, va="center")
        ax.text(59, y + 4.5, c, fontsize=9, fontweight="bold", color=OLIVE, va="center"); ax.text(70, y + 4.5, d, fontsize=9, color=INK, va="center")
        arrow(ax, (46, y + 4.5), (54, y + 4.5), c=GOLD, lw=2)
    rbox(ax, 25, 1.5, 50, 6.5, GOLD)
    ax.text(50, 4.7, "Dia 7: Deus descansa e abençoa (Gn 2.1-3)", ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")
    title(fig, "Os seis dias da criação (Gênesis 1)", "Ordem, propósito e bondade: “e viu Deus que era muito bom” (1.31)")
    save(fig, "criacao")

def fig_atributos():
    inc = ["Eterno", "Imutável", "Onipotente", "Onisciente", "Onipresente", "Soberano"]
    com = ["Santo", "Justo", "Bom", "Amoroso", "Sábio", "Fiel", "Verdadeiro", "Misericordioso"]
    fig = plt.figure(figsize=(8.6, 5.6), facecolor=CREAM)
    ax = fig.add_axes([0, 0.02, 1, 0.84]); ax.set_xlim(-2.5, 2.5); ax.set_ylim(-1.4, 1.4); ax.axis("off"); ax.set_aspect("equal")
    for cx, items, c, t in [(-1.1, inc, NAVY, "Só Deus é assim\n(incomunicáveis)"), (1.1, com, WINE, "Deus é assim e nos\nfaz parecidos com Ele\n(comunicáveis)")]:
        ax.add_patch(Circle((cx, 0), 0.42, fc=c)); ax.text(cx, 0, t, ha="center", va="center", color="white", fontsize=7, fontweight="bold")
        n = len(items)
        for i, it in enumerate(items):
            a = math.radians(90 - i * 360 / n); x, y = cx + 0.95 * math.cos(a), 0.95 * math.sin(a)
            ax.plot([cx + 0.42 * math.cos(a), x - 0.2 * math.cos(a)], [0.42 * math.sin(a), y - 0.2 * math.sin(a)], color=c, lw=1, alpha=0.5)
            ax.add_patch(FancyBboxPatch((x - 0.3, y - 0.1), 0.6, 0.2, boxstyle="round,pad=0.02", fc="white", ec=c, lw=1))
            ax.text(x, y, it, ha="center", va="center", fontsize=7.4, color=c, fontweight="bold")
    fig.text(0.5, 0.95, "Os atributos de Deus", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.91, "Breve Catecismo 4: “Deus é Espírito, infinito, eterno e imutável em seu ser, sabedoria, poder, santidade, justiça, bondade e verdade”",
             ha="center", fontsize=7.6, color=GREY)
    save(fig, "atributos")

def fig_conversao():
    fig, ax = canvas(9, 4.2, top=0.8)
    ax.add_patch(FancyArrowPatch((10, 40), (60, 40), arrowstyle="-|>", mutation_scale=18, color=GREY, lw=5))
    ax.text(35, 46, "a vida de costas para Deus", ha="center", fontsize=8.5, color=GREY)
    ax.add_patch(Arc((60, 28), 24, 24, theta1=-90, theta2=90, color=GOLD, lw=5))
    ax.add_patch(FancyArrowPatch((60, 16), (12, 16), arrowstyle="-|>", mutation_scale=18, color=OLIVE, lw=5))
    ax.text(36, 9, "a vida voltada para Deus, seguindo Jesus", ha="center", fontsize=8.5, color=OLIVE, fontweight="bold")
    ax.text(77, 34, "ARREPENDIMENTO\nvirar as costas ao pecado", fontsize=8, color=WINE, fontweight="bold")
    ax.text(77, 18, "FÉ\nvoltar-se e confiar em Cristo", fontsize=8, color=NAVY, fontweight="bold")
    ax.text(50, 54, "O Espírito Santo dá o novo coração (regeneração) → a pessoa se converte (Ez 36.26; At 11.18; 1Ts 1.9)", ha="center", fontsize=7.6, color=INK)
    title(fig, "Conversão: uma meia-volta", "Arrependimento e fé são os dois lados da mesma moeda", y=0.94)
    save(fig, "conversao")

def fig_marcas():
    fig, ax = canvas(9, 3.8)
    items = [("Pregação fiel\nda Palavra", "2Tm 4.2", NAVY), ("Batismo e Ceia\ncorretamente ministrados", "Mt 28.19; 1Co 11.23-26", GOLD),
             ("Disciplina\nexercida com amor", "Mt 18.15-17; Gl 6.1", WINE)]
    for i, (t, r, c) in enumerate(items):
        x = 5 + i * 31
        ax.add_patch(Polygon([(x, 10), (x + 26, 10), (x + 26, 42), (x + 13, 52), (x, 42)], fc=c, ec="white", lw=2))
        ax.text(x + 13, 30, t, ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        ax.text(x + 13, 14, r, ha="center", color="white", fontsize=7.2)
    title(fig, "As marcas de uma igreja verdadeira", "Confissão Belga, art. 29 · a igreja local é a família onde crescemos")
    save(fig, "marcas")

def fig_milagres():
    import collections
    from appendices import MILAGRES
    cnt = collections.Counter(t for t, _, _ in MILAGRES)
    labels = ["Natureza", "Cura", "Libertação", "Morte"]; vals = [cnt[k] for k in labels]
    fig = plt.figure(figsize=(8, 4.2), facecolor=CREAM)
    ax = fig.add_axes([0.24, 0.14, 0.7, 0.66]); ax.set_facecolor(CREAM)
    cols = [TEAL, OLIVE, PLUM, WINE]
    ax.barh(labels[::-1], vals[::-1], color=cols[::-1], height=0.62)
    for i, v in enumerate(vals[::-1]): ax.text(v + 0.3, i, str(v), va="center", fontsize=10, fontweight="bold", color=INK)
    names = ["Poder sobre a natureza", "Poder sobre a doença", "Poder sobre os demônios", "Poder sobre a morte"]
    ax.set_yticks(range(4)); ax.set_yticklabels(names[::-1], fontsize=9)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    ax.set_xlabel("número de milagres registrados (apêndice D)", fontsize=8, color=GREY)
    fig.text(0.5, 0.93, "Os milagres de Jesus por tipo de poder", ha="center", fontsize=14, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.875, "Sinais de que o Reino chegou (Mt 11.4-5)", ha="center", fontsize=8.5, color=GREY)
    save(fig, "milagres")

def fig_nt_plano():
    import ntplan
    from collections import OrderedDict
    order = OrderedDict()
    for d in ntplan.PLAN: order[d["book"]] = order.get(d["book"], 0) + 1
    groups = {"Mateus": GOLD, "Marcos": GOLD, "Lucas": GOLD, "João": GOLD, "Atos": TEAL, "Hebreus": "#4F6D8C", "Tiago": "#4F6D8C",
              "1 Pedro": "#4F6D8C", "2 Pedro": "#4F6D8C", "1 João": "#4F6D8C", "2 João": "#4F6D8C", "3 João": "#4F6D8C", "Judas": "#4F6D8C", "Apocalipse": WINE}
    fig = plt.figure(figsize=(10, 3.6), facecolor=CREAM)
    ax = fig.add_axes([0.03, 0.18, 0.94, 0.5]); ax.set_xlim(0, 364); ax.set_ylim(0, 1); ax.axis("off")
    x = 0
    for i, (b, n) in enumerate(order.items()):
        c = groups.get(b, PLUM)
        ax.add_patch(Rectangle((x, 0.2), n, 0.6, fc=c, ec="white", lw=0.6))
        if n >= 14: ax.text(x + n / 2, 0.5, b, ha="center", va="center", color="white", fontsize=7, fontweight="bold", rotation=90 if n < 25 else 0)
        x += n
    for wk in range(0, 53, 4):
        ax.text(wk * 7, 0.05, f"sem {wk if wk else 1}", fontsize=6.3, color=GREY, ha="center")
    fig.text(0.5, 0.88, "O Novo Testamento em 52 semanas", ha="center", fontsize=14, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.80, "260 capítulos em 364 dias · Evangelhos (dourado) · Atos (verde) · Paulo (roxo) · cartas gerais (azul) · Apocalipse",
             ha="center", fontsize=8, color=GREY)
    save(fig, "nt_plano")

if __name__ == "__main__":
    for f in [fig_mapa_abraao, fig_mapa_exodo, fig_jerusalem, fig_festas, fig_aliancas, fig_ordo, fig_oficios, fig_ja_ainda,
              fig_usos_lei, fig_duas_naturezas, fig_vida_jesus, fig_aparicoes, fig_atos18, fig_semeador, fig_videira,
              fig_armadura, fig_criacao, fig_atributos, fig_conversao, fig_marcas, fig_milagres, fig_nt_plano]:
        f(); print("ok", f.__name__)
