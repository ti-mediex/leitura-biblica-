import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import (FancyBboxPatch, Rectangle, Circle, Polygon,
                                Wedge, FancyArrowPatch, Arc, Ellipse)

GF = "/usr/share/fonts/truetype/google-fonts/"
for f in ["Poppins-Regular.ttf", "Poppins-Bold.ttf", "Poppins-Medium.ttf", "Poppins-Italic.ttf"]:
    fm.fontManager.addfont(GF + f)
CR = GF + "ofl/crimsontext/"
for f in ["CrimsonText-Regular.ttf", "CrimsonText-Italic.ttf", "CrimsonText-Bold.ttf", "CrimsonText-SemiBold.ttf"]:
    fm.fontManager.addfont(CR + f)
plt.rcParams["font.family"] = ["Poppins", "DejaVu Sans"]

NAVY = "#1F3A5F"; GOLD = "#C9A227"; WINE = "#8C2F39"; OLIVE = "#5E7F3E"
CREAM = "#FBF6EC"; SAND = "#EAD9B5"; SEA = "#B9D3E3"; INK = "#2B2B2B"; GREY = "#8A8A8A"
TEAL = "#2E7D7A"; PLUM = "#6A4C7D"; ORANGE = "#C46A2B"

OUT = "fig"
os.makedirs(OUT, exist_ok=True)

def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)

# ------------------------------------------------------------------ MAPA
COAST = [(33.62, 35.40), (33.56, 35.37), (33.40, 35.25), (33.27, 35.19), (33.09, 35.10), (32.92, 35.07),
         (32.84, 35.00), (32.82, 34.96), (32.70, 34.93), (32.50, 34.89), (32.30, 34.84), (32.08, 34.77),
         (31.95, 34.70), (31.80, 34.63), (31.67, 34.55), (31.52, 34.44), (31.35, 34.30), (31.20, 34.22)]
GALILEE = [(32.89, 35.59), (32.88, 35.625), (32.86, 35.645), (32.82, 35.652), (32.76, 35.645), (32.72, 35.62),
           (32.705, 35.585), (32.72, 35.555), (32.76, 35.53), (32.80, 35.515), (32.845, 35.52), (32.875, 35.545)]
DEAD = [(31.78, 35.50), (31.76, 35.56), (31.62, 35.585), (31.45, 35.575), (31.30, 35.545), (31.12, 35.51),
        (31.03, 35.45), (31.10, 35.40), (31.30, 35.41), (31.50, 35.46), (31.66, 35.46)]
JORDAN_N = [(33.25, 35.63), (33.15, 35.62), (33.07, 35.615), (32.98, 35.61), (32.89, 35.60)]
JORDAN_S = [(32.705, 35.57), (32.62, 35.57), (32.52, 35.575), (32.42, 35.56), (32.30, 35.555), (32.18, 35.545),
            (32.05, 35.535), (31.93, 35.545), (31.82, 35.555), (31.775, 35.545)]
HULA = [(33.10, 35.60), (33.08, 35.63), (33.05, 35.625), (33.06, 35.60)]

CITIES = {
    "Jerusalém": (31.778, 35.235, "l", 1), "Belém": (31.705, 35.207, "r", 1), "Betânia": (31.755, 35.262, "r", 0),
    "Jericó": (31.857, 35.444, "l", 1), "Emaús (local incerto)": (31.84, 34.99, "l", 0),
    "Nazaré": (32.70, 35.30, "l", 1), "Caná": (32.75, 35.34, "l", 1), "Cafarnaum": (32.88, 35.575, "l", 1),
    "Betsaida": (32.91, 35.63, "r", 0), "Naim": (32.63, 35.35, "l", 0),
    "Cesareia de Filipe": (33.25, 35.69, "r", 0), "Sicar\n(poço de Jacó)": (32.21, 35.28, "r", 0),
    "Samaria": (32.28, 35.19, "l", 0), "Cesareia": (32.50, 34.89, "l", 0), "Jope": (32.05, 34.75, "l", 0),
    "Tiro": (33.27, 35.20, "l", 0), "Sidom": (33.56, 35.37, "l", 0), "Gadara": (32.65, 35.68, "r", 0),
    "Gerasa": (32.28, 35.89, "r", 0), "Gaza": (31.52, 34.44, "l", 0),
}
REGIONS = {"GALILEIA": (32.97, 35.30), "SAMARIA": (32.42, 35.02), "JUDEIA": (31.55, 34.95),
           "PEREIA": (31.95, 35.75), "DECÁPOLIS": (32.50, 35.95), "IDUMEIA": (31.25, 34.75), "FENÍCIA": (33.42, 35.12)}

def _poly(ax, pts, **kw):
    ax.add_patch(Polygon([(lo, la) for la, lo in pts], closed=True, **kw))

def _line(ax, pts, **kw):
    ax.plot([lo for la, lo in pts], [la for la, lo in pts], **kw)

def map_base(ax, x0, x1, y0, y1):
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    ax.set_aspect(1 / math.cos(math.radians(32)))
    ax.set_facecolor(SAND)
    sea = [(y1 + 1, x0 - 1)] + COAST + [(y0 - 1, COAST[-1][1]), (y0 - 1, x0 - 1)]
    _poly(ax, sea, facecolor=SEA, edgecolor="#7FA7C2", lw=1.2, zorder=1)
    for p in (GALILEE, DEAD, HULA):
        _poly(ax, p, facecolor=SEA, edgecolor="#5E8DAE", lw=1, zorder=2)
    for r in (JORDAN_N, JORDAN_S):
        _line(ax, r, color="#5E8DAE", lw=1.8, zorder=2)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(NAVY); s.set_linewidth(1.5)

def fig_mapa():
    fig = plt.figure(figsize=(6.2, 8.4), facecolor=CREAM)
    ax = fig.add_axes([0.03, 0.06, 0.94, 0.86])
    map_base(ax, 34.15, 36.1, 31.0, 33.65)
    # Mt Carmel / hills shading hint
    for name, (la, lo) in REGIONS.items():
        ax.text(lo, la, name, fontsize=9.5, color=WINE, alpha=0.55, ha="center", va="center",
                fontweight="bold", zorder=3)
    for name, (la, lo, side, major) in CITIES.items():
        ax.plot(lo, la, "o", ms=6 if major else 4, color=NAVY if major else INK,
                mec="white", mew=0.8, zorder=5)
        dx = 0.035 if side == "r" else -0.035
        ax.text(lo + dx, la, name, fontsize=8.6 if major else 7.4, ha="left" if side == "r" else "right",
                va="center", color=NAVY if major else INK, fontweight="bold" if major else "normal", zorder=6)
    ax.text(34.42, 32.55, "Mar\nMediterrâneo\n(Grande Mar)", fontsize=9, color="#3F6E8F",
            ha="center", style="italic")
    ax.text(35.70, 32.72, "Mar da\nGalileia", fontsize=7.5, color="#3F6E8F", ha="left", style="italic")
    ax.text(35.66, 31.40, "Mar\nMorto", fontsize=8, color="#3F6E8F", ha="left", style="italic")
    ax.text(35.60, 32.25, "Rio Jordão", fontsize=7.2, color="#3F6E8F", rotation=-88, ha="left", style="italic")
    # scale bar ~ 20 km
    km_lon = 20 / (111.32 * math.cos(math.radians(31.1)))
    ax.plot([35.62, 35.62 + km_lon], [31.08, 31.08], color=INK, lw=2.5)
    ax.text(35.62 + km_lon / 2, 31.11, "20 km", fontsize=7, ha="center")
    ax.annotate("N", xy=(36.0, 33.55), xytext=(36.0, 33.38), ha="center", fontsize=11, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.8), color=NAVY)
    fig.text(0.5, 0.955, "A terra de Israel no tempo de Jesus", ha="center", fontsize=15,
             fontweight="bold", color=NAVY)
    fig.text(0.5, 0.925, "Regiões e lugares citados nos Evangelhos (mapa esquemático)", ha="center",
             fontsize=8.5, color=GREY)
    fig.text(0.5, 0.025, "Cidades em azul-escuro: lugares centrais da vida de Jesus. Distâncias aproximadas.",
             ha="center", fontsize=7.5, color=GREY)
    save(fig, "mapa")

def fig_mapa_galileia():
    fig = plt.figure(figsize=(6.6, 5.6), facecolor=CREAM)
    ax = fig.add_axes([0.03, 0.06, 0.94, 0.82])
    map_base(ax, 35.18, 35.78, 32.58, 33.0)
    pts = {"Cafarnaum": (32.881, 35.575, "r"), "Betsaida": (32.910, 35.631, "r"), "Corazim": (32.912, 35.564, "l"),
           "Magdala": (32.825, 35.515, "l"), "Tiberíades": (32.79, 35.53, "l"), "Caná": (32.75, 35.34, "r"),
           "Nazaré": (32.70, 35.30, "l"), "Naim": (32.63, 35.35, "r"), "Monte Tabor": (32.687, 35.39, "r"),
           "Gadara": (32.655, 35.68, "r"), "Cursi (gadarenos?)": (32.825, 35.65, "r")}
    for n, (la, lo, s) in pts.items():
        ax.plot(lo, la, "^" if "Monte" in n else "o", ms=6, color=WINE if "Monte" in n else NAVY,
                mec="white", mew=0.8, zorder=5)
        ax.text(lo + (0.012 if s == "r" else -0.012), la, n, fontsize=8.5, ha="left" if s == "r" else "right",
                va="center", color=INK, zorder=6)
    notes = [
        (35.40, 32.945, "Sermão do Monte\n(tradição: Monte das\nBem-aventuranças, perto\nde Cafarnaum)", WINE),
        (35.21, 32.78, "Primeiro milagre:\nágua em vinho (Jo 2)", OLIVE),
        (35.21, 32.66, "Infância de Jesus;\nrejeitado na sinagoga (Lc 4)", OLIVE),
        (35.40, 32.60, "Ressurreição do filho\nda viúva (Lc 7)", OLIVE),
        (35.66, 32.96, "Multiplicação dos pães\n(região, Lc 9.10)", OLIVE),
    ]
    for x, y, t, c in notes:
        ax.text(x, y, t, fontsize=6.6, color=c, ha="left", va="center", style="italic",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=c, lw=0.6, alpha=0.85), zorder=7)
    ax.text(35.585, 32.79, "Mar da\nGalileia", fontsize=8, color="#3F6E8F", ha="center", style="italic", zorder=4)
    km_lon = 5 / (111.32 * math.cos(math.radians(32.6)))
    ax.plot([35.62, 35.62 + km_lon], [32.60, 32.60], color=INK, lw=2.5)
    ax.text(35.62 + km_lon / 2, 32.607, "5 km", fontsize=7, ha="center")
    fig.text(0.5, 0.94, "A Galileia: o centro do ministério de Jesus", ha="center", fontsize=14,
             fontweight="bold", color=NAVY)
    fig.text(0.5, 0.905, "Cafarnaum foi a “cidade de Jesus” (Mt 9.1). Locais aproximados.", ha="center",
             fontsize=8.5, color=GREY)
    save(fig, "mapa_galileia")

# ------------------------------------------------------------------ BIBLIOTECA
def fig_biblioteca():
    groups = [
        ("Pentateuco (Lei)", NAVY, ["Gn", "Êx", "Lv", "Nm", "Dt"]),
        ("Históricos", TEAL, ["Js", "Jz", "Rt", "1Sm", "2Sm", "1Rs", "2Rs", "1Cr", "2Cr", "Ed", "Ne", "Et"]),
        ("Poéticos / Sabedoria", OLIVE, ["Jó", "Sl", "Pv", "Ec", "Ct"]),
        ("Profetas Maiores", WINE, ["Is", "Jr", "Lm", "Ez", "Dn"]),
        ("Profetas Menores", ORANGE, ["Os", "Jl", "Am", "Ob", "Jn", "Mq", "Na", "Hc", "Sf", "Ag", "Zc", "Ml"]),
        ("Evangelhos", GOLD, ["Mt", "Mc", "Lc", "Jo"]),
        ("História", TEAL, ["At"]),
        ("Cartas de Paulo", PLUM, ["Rm", "1Co", "2Co", "Gl", "Ef", "Fp", "Cl", "1Ts", "2Ts", "1Tm", "2Tm", "Tt", "Fm"]),
        ("Cartas Gerais", "#4F6D8C", ["Hb", "Tg", "1Pe", "2Pe", "1Jo", "2Jo", "3Jo", "Jd"]),
        ("Profecia", WINE, ["Ap"]),
    ]
    fig = plt.figure(figsize=(9, 5.6), facecolor=CREAM)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.84]); ax.set_xlim(0, 100); ax.set_ylim(8, 63); ax.axis("off")
    fig.text(0.5, 0.95, "A Bíblia: uma biblioteca de 66 livros", ha="center", fontsize=16, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.91, "~40 autores · ~1.500 anos · 3 idiomas · 1 grande história: Jesus", ha="center",
             fontsize=9.5, color=GREY)
    shelves = [("ANTIGO TESTAMENTO · 39 livros · a promessa", groups[:5], 45),
               ("NOVO TESTAMENTO · 27 livros · o cumprimento", groups[5:], 14)]
    for title, gs, ybase in shelves:
        ax.text(1, ybase + 15.5, title, fontsize=10.5, fontweight="bold", color=INK)
        ax.add_patch(Rectangle((0.5, ybase - 1.2), 99, 1.0, color="#7A5A3A"))
        x = 1.0
        total = sum(len(b) for _, _, b in gs)
        w = 97.5 / total
        for name, col, books in gs:
            x_start = x
            for i, b in enumerate(books):
                h = 12.5 + (i % 3) * 0.9
                ax.add_patch(FancyBboxPatch((x + 0.12, ybase), w - 0.3, h, boxstyle="round,pad=0,rounding_size=0.4",
                                            fc=col, ec="white", lw=0.6))
                ax.text(x + w / 2, ybase + 1.3, b, rotation=90, fontsize=7.2 if len(b) < 3 else 6.4,
                        color="white", ha="center", va="bottom", fontweight="bold")
                x += w
            ax.text((x_start + x) / 2, ybase - 3.4, name, fontsize=7.3, ha="center", color=col, fontweight="bold")
    save(fig, "biblioteca")

# ------------------------------------------------------------------ TRINDADE
def fig_trindade():
    fig = plt.figure(figsize=(6.4, 6.0), facecolor=CREAM)
    ax = fig.add_axes([0, 0, 1, 0.9]); ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.45, 1.55); ax.axis("off")
    ax.set_aspect("equal")
    P = {"PAI": (0, 1.15), "FILHO": (-1.05, -0.65), "ESPÍRITO\nSANTO": (1.05, -0.65), "DEUS": (0, 0)}
    cols = {"PAI": NAVY, "FILHO": WINE, "ESPÍRITO\nSANTO": OLIVE, "DEUS": GOLD}
    outer = ["PAI", "FILHO", "ESPÍRITO\nSANTO"]
    for i in range(3):
        a, b = P[outer[i]], P[outer[(i + 1) % 3]]
        ax.plot([a[0], b[0]], [a[1], b[1]], color=GREY, lw=2.2, zorder=1)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        off = 0.11
        nx, ny = -(b[1] - a[1]), (b[0] - a[0]); n = math.hypot(nx, ny); nx, ny = nx / n * off, ny / n * off
        if my + ny < my: nx, ny = -nx, -ny
        if i == 1: nx, ny = 0, -off
        ax.text(mx + nx, my + ny, "não é", rotation=ang, ha="center", va="center", fontsize=10,
                color=WINE, fontweight="bold")
    for k in outer:
        a = P[k]
        ax.plot([a[0], 0], [a[1], 0], color=GOLD, lw=2.2, zorder=1)
        mx, my = a[0] * 0.5, a[1] * 0.5
        ang = math.degrees(math.atan2(a[1], a[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        ax.text(mx + (0.09 if a[0] == 0 else 0), my + (0 if a[0] == 0 else 0.1), "é", ha="center", va="center",
                fontsize=12, color=OLIVE, fontweight="bold")
    for k, (x, y) in P.items():
        r = 0.36 if k != "DEUS" else 0.32
        ax.add_patch(Circle((x, y), r, fc=cols[k], ec="white", lw=3, zorder=3))
        ax.text(x, y, k, ha="center", va="center", color="white", fontsize=11 if "\n" not in k else 9,
                fontweight="bold", zorder=4)
    fig.text(0.5, 0.95, "A Trindade: um só Deus em três Pessoas", ha="center", fontsize=14, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.915, "Diagrama clássico conhecido como “Escudo da Fé” (c. 1200)", ha="center", fontsize=8.5, color=GREY)
    fig.text(0.5, 0.035, "O Pai é Deus, o Filho é Deus, o Espírito Santo é Deus; mas o Pai não é o Filho,\n"
                         "o Filho não é o Espírito, o Espírito não é o Pai. Mt 28.19 · 2Co 13.13 · Jo 1.1 · At 5.3-4",
             ha="center", fontsize=8.2, color=INK)
    save(fig, "trindade")

# ------------------------------------------------------------------ GRANDE HISTÓRIA
def fig_grande_historia():
    fig = plt.figure(figsize=(9, 4.6), facecolor=CREAM)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.8]); ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")
    fig.text(0.5, 0.93, "A Grande História da Bíblia em quatro atos", ha="center", fontsize=16, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.875, "Toda a Escritura conta uma única história, cujo herói é Deus e cujo centro é Jesus",
             ha="center", fontsize=9, color=GREY)
    import numpy as np
    xs = np.linspace(6, 94, 300)
    def y_of(x):
        # high at creation, dips at fall, deep at cross then rises to consummation
        return 33 - 18 * np.exp(-((x - 38) / 16) ** 2) + 0.12 * (x - 50) * (x > 50) + 4 * np.exp(-((x - 8) / 6) ** 2)
    ys = y_of(xs)
    ax.plot(xs, ys, color=GOLD, lw=4, zorder=1, solid_capstyle="round")
    acts = [(8, "CRIAÇÃO", "Deus cria tudo bom;\nhomem e mulher à\nsua imagem", "Gn 1–2", NAVY),
            (30, "QUEDA", "O pecado entra;\nmorte e separação\nde Deus", "Gn 3", WINE),
            (58, "REDENÇÃO", "Promessa, Êxodo, Lei,\nreis, profetas... e Jesus:\ncruz e ressurreição", "Gn 12 → Atos", OLIVE),
            (90, "CONSUMAÇÃO", "Jesus volta e faz\nnovas todas as coisas", "Ap 21–22", PLUM)]
    for x, t, d, ref, c in acts:
        y = float(y_of(np.array([x]))[0])
        ax.plot(x, y, "o", ms=20, color=c, mec="white", mew=2.5, zorder=3)
        ax.text(x, y + 5.0, t, ha="center", fontsize=11, fontweight="bold", color=c)
        ax.text(x, 13.5, d, ha="center", va="top", fontsize=7.8, color=INK, linespacing=1.25)
        ax.text(x, 1.0, ref, ha="center", fontsize=7.5, color=c, fontweight="bold")
    xc = 52; yc = float(y_of(np.array([xc]))[0])
    ax.plot([xc, xc], [yc - 3.6, yc + 3.6], color=INK, lw=2.6, zorder=4)
    ax.plot([xc - 1.8, xc + 1.8], [yc + 1.5, yc + 1.5], color=INK, lw=2.6, zorder=4)
    ax.text(xc + 3, yc - 3.8, "a cruz", fontsize=7.5, color=INK, style="italic")
    save(fig, "grande_historia")

# ------------------------------------------------------------------ LINHA DO TEMPO
def fig_linha_tempo():
    ev = [(-2000, "Abraão", "Gn 12", NAVY, 1), (-1800, "José no Egito", "Gn 37–50", NAVY, -1),
          (-1440, "Êxodo e Lei no Sinai*", "Êx", TEAL, 1), (-1400, "Conquista de Canaã", "Js", TEAL, -1),
          (-1050, "Saul, 1º rei", "1Sm", WINE, -1), (-1000, "Davi", "2Sm; Sl", WINE, 1),
          (-960, "Salomão: o templo", "1Rs", WINE, -1), (-930, "Reino dividido", "1Rs 12", WINE, 1),
          (-740, "Isaías", "Is", ORANGE, -1), (-722, "Queda de Israel (Assíria)", "2Rs 17", ORANGE, 1),
          (-586, "Exílio na Babilônia", "2Rs 25; Jr", ORANGE, -1), (-538, "Volta do exílio", "Ed; Ne", ORANGE, 1),
          (-430, "Malaquias: “silêncio” de 400 anos", "Ml", GREY, -1),
          (-5, "Nascimento de Jesus", "Mt 1–2; Lc 2", GOLD, 1), (30, "Cruz e ressurreição (c. 30)", "Evangelhos", GOLD, -1),
          (31, "Pentecostes e Igreja (c. 30)", "At 2", PLUM, 1), (60, "Cartas de Paulo", "Rm–Fm", PLUM, -1),
          (95, "Apocalipse", "Ap", PLUM, 1)]
    fig = plt.figure(figsize=(10, 5.2), facecolor=CREAM)
    ax = fig.add_axes([0.02, 0.1, 0.96, 0.72]); ax.axis("off")
    def X(y):  # compress: BC scale and AD scale
        return (y + 2100) / 2300 * 100 if y < 0 else 2100 / 2300 * 100 + y / 100 * 6
    ax.set_xlim(0, 100); ax.set_ylim(-11, 11)
    ax.plot([X(-2050), X(100)], [0, 0], color=INK, lw=2)
    for yr in [-2000, -1500, -1000, -500]:
        ax.plot([X(yr)] * 2, [-0.4, 0.4], color=INK, lw=1)
        ax.text(X(yr), -1.2, f"{-yr} a.C.", ha="center", fontsize=6.8, color=GREY)
    ax.text(X(0) - 1, -1.2, "a.C. | d.C.", ha="center", fontsize=6.8, color=GREY)
    lv = {}
    for yr, name, ref, c, side in ev:
        x = X(yr)
        k = (side,)
        lvl = 2.4 + (lv.get(side, 0) % 3) * 2.6
        lv[side] = lv.get(side, 0) + 1
        y = lvl * side
        ax.plot([x, x], [0, y - 0.6 * side], color=c, lw=1)
        ax.plot(x, 0, "o", color=c, ms=6, mec="white")
        ax.text(x, y, name, ha="center", va="center", fontsize=7.4, color=c, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=c, lw=0.6))
        ax.text(x, y + 1.0 * side, ref, ha="center", va="center", fontsize=6.2, color=GREY)
    ax.text(X(-2100) + 0.3, 10, "← Criação e Queda (Gn 1–11): antes da história datável", fontsize=7, color=GREY)
    fig.text(0.5, 0.93, "Linha do tempo da Bíblia", ha="center", fontsize=16, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.885, "Datas aproximadas; o trecho depois de Cristo está ampliado para caber", ha="center",
             fontsize=8.5, color=GREY)
    fig.text(0.5, 0.03, "* Alguns estudiosos datam o Êxodo por volta de 1260 a.C. O nascimento de Jesus é datado entre 6 e 4 a.C. "
                        "pelos ajustes do calendário.", ha="center", fontsize=7, color=GREY)
    save(fig, "linha_tempo")

# ------------------------------------------------------------------ TABERNÁCULO
def fig_tabernaculo():
    fig = plt.figure(figsize=(9, 5.2), facecolor=CREAM)
    ax = fig.add_axes([0.02, 0.04, 0.96, 0.8]); ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")
    ax.set_aspect("equal")
    fig.text(0.5, 0.93, "O Tabernáculo: o caminho até a presença de Deus", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.89, "Planta simplificada (vista de cima), segundo Êxodo 25–40 · cada peça aponta para Jesus",
             ha="center", fontsize=8.5, color=GREY)
    ax.add_patch(Rectangle((5, 4), 90, 40, fc="#F3E9D2", ec=NAVY, lw=2))
    ax.text(50, 45.2, "ÁTRIO (pátio) – cercado de linho branco", ha="center", fontsize=8.5, color=NAVY, fontweight="bold")
    ax.add_patch(Rectangle((3.5, 20), 3, 12, fc=WINE, ec="white"))
    ax.text(2.6, 26, "PORTA\nJo 10.9", ha="right", va="center", fontsize=7.5, color=WINE, fontweight="bold")
    ax.add_patch(Rectangle((16, 21), 10, 10, fc="#B07A3C", ec=INK, lw=1))
    ax.text(21, 26, "Altar de\nbronze", ha="center", va="center", fontsize=7.2, color="white", fontweight="bold")
    ax.text(21, 18.5, "Sacrifício → a cruz", ha="center", fontsize=7, color=INK)
    ax.add_patch(Circle((36, 26), 3.2, fc="#9DB8C9", ec=INK))
    ax.text(36, 26, "Pia", ha="center", va="center", fontsize=7.2, color=INK, fontweight="bold")
    ax.text(36, 20.6, "Purificação", ha="center", fontsize=7, color=INK)
    ax.add_patch(Rectangle((46, 16), 44, 20, fc="#E6D3A3", ec=NAVY, lw=1.6))
    ax.add_patch(Rectangle((46, 16), 29, 20, fc="#EBDDB6", ec=NAVY, lw=1.2))
    ax.text(60.5, 37.2, "LUGAR SANTO", ha="center", fontsize=8.5, color=NAVY, fontweight="bold")
    ax.text(82.5, 37.2, "SANTO DOS SANTOS", ha="center", fontsize=8.5, color=NAVY, fontweight="bold")
    ax.add_patch(Rectangle((51.5, 30), 11, 3.4, fc=GOLD, ec=INK, lw=0.8))
    ax.text(57, 31.7, "Mesa dos pães", ha="center", va="center", fontsize=6.4, color=INK)
    ax.text(57, 28.6, "Jo 6.35", ha="center", fontsize=6.3, color=GREY)
    ax.add_patch(Rectangle((51.5, 18.6), 11, 3.4, fc=GOLD, ec=INK, lw=0.8))
    ax.text(57, 20.3, "Candelabro", ha="center", va="center", fontsize=6.4, color=INK)
    ax.text(57, 23.2, "Jo 8.12", ha="center", fontsize=6.3, color=GREY)
    ax.add_patch(Rectangle((68, 24), 4, 4, fc=GOLD, ec=INK, lw=0.8))
    ax.text(70, 29.4, "Altar do\nincenso", ha="center", fontsize=6.3, color=INK)
    ax.text(70, 22.6, "Hb 7.25", ha="center", fontsize=6.3, color=GREY)
    ax.plot([75, 75], [16, 36], color=WINE, lw=4)
    ax.text(75, 14.5, "VÉU\nMc 15.38", ha="center", va="top", fontsize=7, color=WINE, fontweight="bold")
    ax.add_patch(Rectangle((79, 23.5), 7, 5, fc=GOLD, ec=INK, lw=1))
    ax.text(82.5, 26, "Arca", ha="center", va="center", fontsize=7.2, color=INK, fontweight="bold")
    ax.text(82.5, 21.6, "Propiciatório\nRm 3.25", ha="center", va="top", fontsize=6.4, color=INK)
    ar = FancyArrowPatch((8, 8.6), (86, 8.6), arrowstyle="-|>", mutation_scale=14, color=OLIVE, lw=1.8)
    ax.add_patch(ar)
    ax.text(47, 5.6, "O caminho do adorador: da porta à presença de Deus — aberto por Jesus (Hb 10.19-20)",
            ha="center", fontsize=7.6, color=OLIVE, fontweight="bold")
    save(fig, "tabernaculo")

# ------------------------------------------------------------------ SEMANA SANTA
def fig_semana_santa():
    days = [("SÁB", "Unção em\nBetânia", "Jo 12.1-11"), ("DOM", "Entrada triunfal", "Mt 21.1-11"),
            ("SEG", "Purifica o templo;\nfigueira", "Mc 11.12-19"), ("TER", "Debates; sermão\nprofético", "Mt 21–25"),
            ("QUA", "Judas combina\na traição", "Mt 26.14-16"), ("QUI", "Lava-pés, Ceia,\nGetsêmani,\nprisão", "Jo 13; Mt 26"),
            ("SEX", "Julgamentos,\ncruz, morte,\nsepultura", "Mt 27"), ("SÁB", "Silêncio no\ntúmulo", "Mt 27.62-66"),
            ("DOM", "RESSURREIÇÃO!", "Mt 28; Jo 20")]
    fig = plt.figure(figsize=(10, 3.9), facecolor=CREAM)
    ax = fig.add_axes([0.01, 0.03, 0.98, 0.75]); ax.set_xlim(0, 100); ax.set_ylim(0, 30); ax.axis("off")
    fig.text(0.5, 0.92, "A última semana de Jesus em Jerusalém", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.86, "Sequência tradicional; alguns detalhes de dia são discutidos pelos estudiosos",
             ha="center", fontsize=8.5, color=GREY)
    w = 100 / len(days)
    for i, (d, t, r) in enumerate(days):
        c = WINE if d == "SEX" and i == 6 else (GOLD if i == 8 else (NAVY if i != 7 else GREY))
        x = i * w
        ax.add_patch(FancyBboxPatch((x + 0.6, 3), w - 1.2, 24, boxstyle="round,pad=0,rounding_size=1.2",
                                    fc="white", ec=c, lw=1.6))
        ax.add_patch(FancyBboxPatch((x + 0.6, 21.5), w - 1.2, 5.5, boxstyle="round,pad=0,rounding_size=1.2",
                                    fc=c, ec=c))
        ax.text(x + w / 2, 24.2, d, ha="center", va="center", color="white", fontsize=10, fontweight="bold")
        ax.text(x + w / 2, 14.5, t, ha="center", va="center", fontsize=7.4, color=INK, linespacing=1.2,
                fontweight="bold" if i == 8 else "normal")
        ax.text(x + w / 2, 5.5, r, ha="center", va="center", fontsize=6.6, color=c)
    save(fig, "semana_santa")

# ------------------------------------------------------------------ PONTE
def fig_ponte():
    fig = plt.figure(figsize=(9, 4.8), facecolor=CREAM)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.82]); ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")
    fig.text(0.5, 0.93, "A Ponte: o Evangelho em um desenho", ha="center", fontsize=16, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.88, "Um jeito simples de explicar a boa notícia a alguém", ha="center", fontsize=9, color=GREY)
    ax.add_patch(Polygon([(0, 0), (0, 26), (30, 26), (36, 0)], fc="#C9B48A", ec="none"))
    ax.add_patch(Polygon([(100, 0), (100, 26), (70, 26), (64, 0)], fc="#C9B48A", ec="none"))
    ax.add_patch(Polygon([(36, 0), (64, 0), (60, 4), (40, 4)], fc="#6B5841", ec="none"))
    ax.text(50, 10, "ABISMO DO PECADO\n“o salário do pecado é a morte” (Rm 6.23)", ha="center", fontsize=8,
            color=WINE, fontweight="bold")
    ax.text(15, 31, "NÓS", ha="center", fontsize=14, fontweight="bold", color=INK)
    ax.text(15, 18, "Todos pecaram\n(Rm 3.23)\nTentativas humanas:\nboas obras, religião,\nmoralidade (Ef 2.8-9)",
            ha="center", fontsize=7.5, color=INK, va="center")
    ax.text(85, 31, "DEUS", ha="center", fontsize=14, fontweight="bold", color=NAVY)
    ax.text(85, 18, "Santo e amoroso\nVida eterna,\npaz com Deus\n(Jo 3.16; Rm 5.1)", ha="center", fontsize=7.5,
            color=NAVY, va="center")
    # bridge as cross
    ax.add_patch(Rectangle((28, 25.5), 44, 2.6, fc=GOLD, ec="#8A6E12"))
    ax.add_patch(Rectangle((48.6, 28.1), 2.8, 15, fc=GOLD, ec="#8A6E12"))
    ax.add_patch(Rectangle((44, 37.5), 12, 2.6, fc=GOLD, ec="#8A6E12"))
    ax.text(50, 22.3, "JESUS: morreu por nós e ressuscitou (1Pe 3.18; 1Tm 2.5)", ha="center", fontsize=8,
            color="#6E5608", fontweight="bold")
    for x in (25, 45):
        pass
    ax.add_patch(FancyArrowPatch((27, 31), (74, 31), arrowstyle="-|>", mutation_scale=16, color=OLIVE, lw=2,
                                 connectionstyle="arc3,rad=-0.25"))
    ax.text(50, 47.5, "RESPOSTA: arrependimento e fé, dons que o próprio Deus concede (Mc 1.15; Ef 2.8; At 11.18)", ha="center",
            fontsize=8.3, color=OLIVE, fontweight="bold")
    ax.text(1, 47, "1. Deus nos ama\n2. O pecado nos separa\n3. Jesus é a ponte\n4. Precisamos atravessar",
            fontsize=7.6, color=INK, va="top",
            bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=NAVY, lw=0.8))
    save(fig, "ponte")

# ------------------------------------------------------------------ FRUTO
def fig_fruto():
    items = [("Amor", "1Co 13.4"), ("Alegria", "Fp 4.4"), ("Paz", "Jo 14.27"), ("Paciência", "Cl 3.12"),
             ("Amabilidade", "Ef 4.32"), ("Bondade", "Rm 12.21"), ("Fidelidade", "Lc 16.10"),
             ("Mansidão", "Mt 11.29"), ("Domínio próprio", "Tt 2.12")]
    cols = [WINE, GOLD, TEAL, NAVY, ORANGE, OLIVE, PLUM, "#4F6D8C", "#9A5B3B"]
    fig = plt.figure(figsize=(6.4, 6.6), facecolor=CREAM)
    ax = fig.add_axes([0, 0.02, 1, 0.86]); ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.4, 1.4); ax.axis("off")
    ax.set_aspect("equal")
    n = len(items)
    for i, ((name, ref), c) in enumerate(zip(items, cols)):
        a0 = 90 - i * 360 / n
        ax.add_patch(Wedge((0, 0), 1.25, a0 - 360 / n + 1, a0 - 1, width=0.72, fc=c, ec="white", lw=2))
        am = math.radians(a0 - 180 / n)
        r = 0.89
        rot = math.degrees(am) - 90
        if math.sin(am) < -0.2: rot += 180
        ax.text(r * math.cos(am), r * math.sin(am), f"{name}\n{ref}", ha="center", va="center", fontsize=7.6,
                color="white", fontweight="bold", rotation=rot if abs(math.sin(am)) > 0.2 else rot, linespacing=1.1)
    ax.add_patch(Circle((0, 0), 0.5, fc=CREAM, ec=OLIVE, lw=2))
    ax.text(0, 0.07, "UM FRUTO", ha="center", va="center", fontsize=11, fontweight="bold", color=OLIVE)
    ax.text(0, -0.15, "Gálatas 5.22-23", ha="center", va="center", fontsize=8, color=INK)
    fig.text(0.5, 0.95, "O fruto do Espírito", ha="center", fontsize=16, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.915, "Nove sabores de um só caráter: o de Jesus (João 15.5)", ha="center", fontsize=9, color=GREY)
    save(fig, "fruto")

# ------------------------------------------------------------------ RITMO SEMANAL
def fig_ritmo():
    days = ["SEX", "SÁB", "DOM", "SEG", "TER", "QUA", "QUI"]
    fig = plt.figure(figsize=(6.6, 6.3), facecolor=CREAM)
    ax = fig.add_axes([0, 0.02, 1, 0.86]); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.45, 1.45); ax.axis("off")
    ax.set_aspect("equal")
    for i, d in enumerate(days):
        a = math.radians(90 - i * 360 / 8 - 360 / 8)
        x, y = 1.05 * math.cos(a), 1.05 * math.sin(a)
        ax.add_patch(Circle((x, y), 0.25, fc=NAVY, ec="white", lw=2))
        ax.text(x, y + 0.05, d, ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")
        ax.text(x, y - 0.1, f"dia {i+1}", ha="center", va="center", color=SAND, fontsize=6.5)
    a = math.radians(90)
    ax.add_patch(Circle((0, 1.05), 0.3, fc=GOLD, ec="white", lw=2))
    ax.text(0, 1.1, "SEX", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
    ax.text(0, 0.95, "ENCONTRO", ha="center", va="center", color="white", fontsize=6.3, fontweight="bold")
    ax.add_patch(Arc((0, 0), 1.55, 1.55, theta1=-260, theta2=60, color=GREY, lw=1.4, ls="--"))
    ax.text(0, 0.22, "1 Ler", ha="center", fontsize=11, color=NAVY, fontweight="bold")
    ax.text(0, 0.02, "2 Entender", ha="center", fontsize=11, color=TEAL, fontweight="bold")
    ax.text(0, -0.18, "3 Aplicar", ha="center", fontsize=11, color=OLIVE, fontweight="bold")
    ax.text(0, -0.38, "4 Orar", ha="center", fontsize=11, color=WINE, fontweight="bold")
    fig.text(0.5, 0.95, "O ritmo de cada semana", ha="center", fontsize=16, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.915, "7 dias de leitura pessoal (sexta a quinta) + 1 encontro a dois (sexta seguinte)",
             ha="center", fontsize=8.8, color=GREY)
    save(fig, "ritmo")

if __name__ == "__main__":
    for f in [fig_mapa, fig_mapa_galileia, fig_biblioteca, fig_trindade, fig_grande_historia, fig_linha_tempo,
              fig_tabernaculo, fig_semana_santa, fig_ponte, fig_fruto, fig_ritmo]:
        f(); print("ok", f.__name__)
