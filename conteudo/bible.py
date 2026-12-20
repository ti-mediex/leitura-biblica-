"""Bíblia Livre (BLIVRE), CC BY 4.0 Brasil — Diego Santos, Mario Sérgio e Marco Teles, fev. 2018.
Parser de referências em português e extração do texto."""
import json, re, os

_HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = json.load(open(os.path.join(_HERE, "..", "biblias", "BLIVRE.json")))
BIB = {b["abbrev"]: b["chapters"] for b in _DATA}

FULL2AB = {
 "Gênesis": "Gn", "Êxodo": "Êx", "Levítico": "Lv", "Números": "Nm", "Deuteronômio": "Dt", "Josué": "Js",
 "Juízes": "Jz", "Rute": "Rt", "1 Samuel": "1Sm", "2 Samuel": "2Sm", "1 Reis": "1Rs", "2 Reis": "2Rs",
 "1 Crônicas": "1Cr", "2 Crônicas": "2Cr", "Esdras": "Ed", "Neemias": "Ne", "Ester": "Et", "Jó": "Jó",
 "Salmo": "Sl", "Salmos": "Sl", "Provérbios": "Pv", "Eclesiastes": "Ec", "Cantares": "Ct", "Isaías": "Is",
 "Jeremias": "Jr", "Lamentações": "Lm", "Ezequiel": "Ez", "Daniel": "Dn", "Oseias": "Os", "Joel": "Jl",
 "Amós": "Am", "Obadias": "Ob", "Jonas": "Jn", "Miqueias": "Mq", "Naum": "Na", "Habacuque": "Hc",
 "Sofonias": "Sf", "Ageu": "Ag", "Zacarias": "Zc", "Malaquias": "Ml", "Mateus": "Mt", "Marcos": "Mc",
 "Lucas": "Lc", "João": "Jo", "Atos": "At", "Romanos": "Rm", "1 Coríntios": "1Co", "2 Coríntios": "2Co",
 "Gálatas": "Gl", "Efésios": "Ef", "Filipenses": "Fp", "Colossenses": "Cl", "1 Tessalonicenses": "1Ts",
 "2 Tessalonicenses": "2Ts", "1 Timóteo": "1Tm", "2 Timóteo": "2Tm", "Tito": "Tt", "Filemom": "Fm",
 "Hebreus": "Hb", "Tiago": "Tg", "1 Pedro": "1Pe", "2 Pedro": "2Pe", "1 João": "1Jo", "2 João": "2Jo",
 "3 João": "3Jo", "Judas": "Jd", "Apocalipse": "Ap",
}
EXTRA = {"1 Tm": "1Tm", "2 Tm": "2Tm", "1 Pe": "1Pe", "2 Pe": "2Pe", "1 Co": "1Co", "2 Co": "2Co", "1 Jo": "1Jo",
         "1 Ts": "1Ts", "2 Ts": "2Ts", "1 Sm": "1Sm", "2 Sm": "2Sm", "1 Rs": "1Rs", "2 Rs": "2Rs"}
NAMES = {}
NAMES.update({k: v for k, v in FULL2AB.items()})
NAMES.update({v: v for v in FULL2AB.values()})
NAMES.update(EXTRA)
_bre = "|".join(sorted((re.escape(n) for n in NAMES), key=len, reverse=True))
RX = re.compile(r"^\s*(" + _bre + r")\s+(\d.*)$")
SINGLE_CH = {"Fm", "Jd", "Ob", "2Jo", "3Jo"}

def _clean(t):
    return re.sub(r"\s+", " ", t).strip()

def parse(ref):
    """Return (abbrev, [(ch, v1, v2), ...]) for one reference like 'Isaías 52.13-53.12' or 'Salmo 22.1, 16-18'.
    v2=None means to end of chapter; v1=None means whole chapter."""
    ref = re.sub(r"\(.*?\)", "", ref).strip()
    m = RX.match(ref)
    if not m:
        return None
    ab = NAMES[m.group(1)]
    rest = m.group(2).replace(" ", "")
    if ab in SINGLE_CH and "." not in rest:
        rest = "1." + rest
    spans = []
    cur_ch = None
    for part in rest.split(","):
        if not part:
            continue
        mm = re.match(r"^(\d+)\.(\d+)-(\d+)\.(\d+)$", part)
        if mm:  # cross-chapter
            c1, v1, c2, v2 = map(int, mm.groups())
            spans.append((c1, v1, None))
            for c in range(c1 + 1, c2):
                spans.append((c, None, None))
            spans.append((c2, 1, v2)); cur_ch = c2; continue
        mm = re.match(r"^(\d+)\.(\d+)(?:-(\d+))?$", part)
        if mm:
            c, v1, v2 = int(mm.group(1)), int(mm.group(2)), mm.group(3)
            spans.append((c, v1, int(v2) if v2 else v1)); cur_ch = c; continue
        mm = re.match(r"^(\d+)-(\d+)$", part)
        if mm and cur_ch is None:  # chapters range e.g. Deuteronômio 6-8
            for c in range(int(mm.group(1)), int(mm.group(2)) + 1):
                spans.append((c, None, None))
            continue
        if mm and cur_ch is not None:
            spans.append((cur_ch, int(mm.group(1)), int(mm.group(2)))); continue
        mm = re.match(r"^(\d+)$", part)
        if mm:
            if cur_ch is None:
                spans.append((int(part), None, None)); cur_ch = -1
            else:
                spans.append((cur_ch, int(part), int(part)))
            continue
        return None
    return ab, spans

def verses(ref):
    """List of (chapter, verse, text)."""
    p = parse(ref)
    if not p:
        return None
    ab, spans = p
    out = []
    chs = BIB[ab]
    for c, v1, v2 in spans:
        if c < 1 or c > len(chs):
            return None
        vs = chs[c - 1]
        a = 1 if v1 is None else v1
        b = len(vs) if v2 is None else min(v2, len(vs))
        for v in range(a, b + 1):
            out.append((c, v, _clean(vs[v - 1])))
    return out

def multi(refstr):
    """Handle 'A; B' with book carry-over: 'Atos 2.33-35; Hebreus 1.3', 'Mateus 26.15; 27.9-10'."""
    res = []
    last = None
    for part in refstr.split(";"):
        p = part.strip()
        if not p:
            continue
        if not RX.match(re.sub(r"\(.*?\)", "", p)) and last:
            p = f"{last} {p}"
        pr = parse(p)
        if pr:
            last = pr[0]
        res.append((p, verses(p)))
    return res

if __name__ == "__main__":
    for r in ["Isaías 52.13-53.12", "Salmo 22.1, 16-18", "Filemom 1-25", "Judas 1.20-25", "Deuteronômio 6-8",
              "Colossenses 3.22-4.1", "Mateus 27.35, 46", "Salmo 103", "1 João 1.5-2.2", "Gênesis 3 (Adão)", "1Tm 2.5"]:
        v = verses(r)
        print(r, "->", None if v is None else (len(v), v[0][:2], v[-1][:2]))
