"""Exporta todo o conteúdo do livro 'Conhecendo Jesus' para o app: web/data/content.json + web/img/*.webp"""
import os, re, json, datetime as dt
os.environ["LIMIT"] = "0"          # importa build2 sem montar as semanas do PDF
import build2 as B2
import build as B
from content1 import UNITS, WEEKS
import appendices as AP, extras as EX, catecismo as CAT, ntplan, bible, musicas as MU, vozes as VZ
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web")
os.makedirs(f"{OUT}/data", exist_ok=True); os.makedirs(f"{OUT}/img", exist_ok=True)

ALLOWED = re.compile(r"</?(b|i|u|br/?)>")
def clean(t):
    """Mantém só <b>, <i>, <u>, <br>; remove marcações de PDF (<font>, <a>, <super>)."""
    if t is None: return ""
    t = re.sub(r"<font[^>]*>|</font>|<super>|</super>|<a [^>]*>|</a>", "", t)
    t = re.sub(r"<(?!/?(b|i|u|br)\b)[^>]+>", "", t)
    return t.replace("&nbsp;", " ").strip()

def verses(ref):
    v = bible.verses(ref) or []
    return [[c, n, t] for c, n, t in v]

def multi(ref, maxv=8):
    out = []
    for r, vs in bible.multi(ref):
        if vs: out.append({"ref": r, "v": [[c, n, t] for c, n, t in vs[:maxv]], "cut": len(vs) > maxv})
    return out

def song(key):
    t, a = MU.S[key]
    return {"title": t, "artist": None if a in ("hino", "cântico") else a, "kind": a if a in ("hino", "cântico") else "contemporâneo",
            "url": MU.url(key)}

def bible_url(ref):
    return B.url_for(ref)

# ---- figuras
FIGS = {}
for f in sorted(os.listdir("fig")):
    if not f.endswith(".png"): continue
    name = f[:-4]
    im = Image.open(f"fig/{f}").convert("RGB")
    w = 1200 if im.width > 1200 else im.width
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    im.save(f"{OUT}/img/{name}.webp", "WEBP", quality=82, method=6)
    FIGS[name] = {"file": f"img/{name}.webp", "title": B2.FIG_TITLES.get(name, name), "caption": B.FIGCAP.get(name, "")}

START = dt.date(2026, 12, 18)
weeks = []
for w in WEEKS:
    n = w["n"]; unit = next(u for u in UNITS if u[3] <= n <= u[4]); s0 = START + dt.timedelta(days=7 * (n - 1))
    D = B2.DISC.get(n, {}); C = B2.CAS.get(n, {})
    days = []
    for i, (ref, ttl, q) in enumerate(w["days"]):
        d = s0 + dt.timedelta(days=i); di = (d - START).days; nt = ntplan.PLAN[di]
        days.append({"index": i + 1, "date": d.isoformat(), "dayOfYear": di + 1,
                     "theme": {"ref": ref, "title": ttl, "question": q, "url": bible_url(ref), "verses": verses(ref),
                               "commentary": B2.DIAS[n][i]},
                     "nt": {"ref": nt["ref"], "url": bible_url(nt["ref"]), "verses": [[c, v, t] for c, v, t in nt["verses"]]}})
    links = list(w["links"]) + B2.TEO.get(n, [])
    ab, fim, sem = MU.PLANO[n]
    q, autor, nota = VZ.V[n]
    cq = CAT.POR_SEMANA[n]
    table = None
    if w.get("table"):
        title, header, rows = w["table"]; table = {"title": title, "header": header, "rows": rows}
    figs = ([w["fig"]] if w.get("fig") else []) + B2.EXTRA_FIGS.get(n, [])
    weeks.append({
        "n": n, "unit": unit[0], "title": w["title"], "subtitle": w["sub"],
        "start": s0.isoformat(), "end": (s0 + dt.timedelta(days=6)).isoformat(), "meeting": (s0 + dt.timedelta(days=7)).isoformat(),
        "keyVerse": {"ref": w["key_ref"], "url": bible_url(w["key_ref"]), "text": " ".join(t for c, v, t in (bible.verses(w["key_ref"]) or []))},
        "beginner": clean(D.get("COMECANDO", "")), "intro": [clean(p) for p in w["intro"]],
        "box": ({"title": EX.QUADROS[n][0], "text": clean(EX.QUADROS[n][1])} if n in EX.QUADROS else None),
        "quote": {"text": q, "author": autor, "note": nota},
        "terms": [{"term": a, "def": clean(b)} for a, b in D.get("termos", [])],
        "illustration": clean(D.get("ILUSTRACAO", "")),
        "figures": figs, "table": table,
        "deeper": [clean(x) for x in EX.APROFUNDAR.get(n, [])],
        "history": ({"title": EX.HISTORIA[n][0], "text": clean(EX.HISTORIA[n][1])} if n in EX.HISTORIA else None),
        "connections": [{"ot": a, "nt": b, "note": clean(c), "otText": multi(a), "ntText": multi(b),
                         "otUrl": bible_url(a), "ntUrl": bible_url(b)} for a, b, c in links],
        "days": days,
        "jesus": {"situation": clean(w["jesus"][0]), "response": clean(w["jesus"][1])},
        "doctrine": clean(w["doctrine"]),
        "catechism": {"n": cq, "q": CAT.BC[cq][0], "a": CAT.BC[cq][1]},
        "hardQuestion": ({"q": clean(D["PERGUNTA"]), "a": clean(D["RESPOSTA"])} if D.get("PERGUNTA") else None),
        "questions": [clean(x) for x in w["questions"]],
        "couple": {"talk": clean(C.get("DOIS", "")), "exercise": clean(C.get("EXERCICIO", ""))},
        "challenge": clean(w["challenge"]), "prayer": clean(w["prayer"]),
        "music": {"open": song(ab), "close": song(fim), "week": [song(k) for k in sem]},
        "videos": [{"channel": c, "query": qq, "url": VZ.yt(qq)} for c, qq in VZ.VID[n]],
    })

units = [{"n": u[0], "title": u[1], "subtitle": u[2], "from": u[3], "to": u[4], "description": u[5]} for u in UNITS]

appendix = {
    "prophecies": [{"prophecy": p, "ot": a, "nt": b, "otText": multi(a, 4), "otUrl": bible_url(a), "ntUrl": bible_url(b)} for p, a, b in AP.PROFECIAS],
    "iAm": [{"saying": a, "ref": b, "meaning": c, "otRoot": d, "url": bible_url(b)} for a, b, c, d in AP.EU_SOU],
    "parables": [{"title": a, "refs": b, "teaching": c} for a, b, c in AP.PARABOLAS],
    "miracles": [{"type": a, "title": b, "refs": c} for a, b, c in AP.MILAGRES],
    "glossary": [{"term": a, "def": clean(b)} for a, b in sorted(AP.GLOSSARIO + EX.GLOSSARIO_EXTRA)],
    "books": [{"title": a, "author": b, "why": c} for a, b, c in AP.LIVROS], "booksNote": AP.LIVROS_NOTA,
    "resources": [{"title": a, "why": b} for a, b in AP.EXTRAS],
    "solas": [{"sola": a, "meaning": b, "summary": c, "ref": d, "weeks": e} for a, b, c, d, e in AP.SOLAS],
    "catechismAll": [{"week": w, "n": q, "q": CAT.BC[q][0], "a": CAT.BC[q][1]} for w, q in sorted(CAT.POR_SEMANA.items())],
    "confessions": [{"theme": a, "weeks": b, "wcf": c, "lbcf": d} for a, b, c, d in AP.CONFISSOES + [["O Evangelho e o alcance da sua graça", "17, 46", "—", "20"]]],
    "baptismQuestion": {
        "westminster": "O batismo não deve ser ministrado aos que estão fora da igreja visível, até que professem a sua fé em Cristo e a sua obediência a Ele; mas os filhos dos que são membros da igreja visível devem ser batizados. (Breve Catecismo, P. 95)",
        "baptist": "O batismo deve ser ministrado somente aos que professam efetivamente arrependimento para com Deus, fé em nosso Senhor Jesus Cristo e obediência a Ele, e a nenhum outro. (Catecismo Batista de Keach)"},
}

front = {
    "letter": [clean(t) for t in B2.carta],
    "method": "Jesus formou os Doze chamando-os para estar com Ele (Mc 3.14), abrindo as Escrituras (Lc 24.27), fazendo perguntas (Mt 16.15), contando histórias (Mt 13.34), indo ao coração (Mc 7.21), tendo paciência com dúvidas e quedas (Jo 21.15-17), ensinando a orar (Lc 11.1), cantando com eles (Mt 26.30), ensinando pela prática (Lc 10.1-20) e prometendo o Espírito (Jo 16.13). Este app segue esse caminho, junto com a igreja local.",
    "meetingScript": [["5 min", "Chegada", "Cada um responde: “Como você está, de verdade, nesta semana?”. Quem ouve não aconselha, só ouve."],
                      ["5 min", "Louvor de abertura", "Cantem a música de abertura da semana."],
                      ["5 min", "Abertura", "Quem conduz faz uma oração curta."],
                      ["5 min", "Versículo-chave", "Cada um recita o versículo de memória."],
                      ["15 min", "O que Deus me mostrou", "Fala primeiro quem tem menos tempo de fé."],
                      ["15 min", "Perguntas do encontro", "Escolham duas ou três."],
                      ["5 min", "Para conversar a dois", "A pergunta relacional da semana."],
                      ["10-15 min", "Exercício prático", "A atividade da semana."],
                      ["5 min", "O que Jesus faria? e desafio", "Combinem o desafio dos próximos dias."],
                      ["5 min", "Oração", "Orem um pelo outro."],
                      ["3 min", "Louvor final", "Encerrem cantando."]],
    "agreements": ["Quem conduz alterna a cada semana.", "O Mestre é o Espírito Santo, pela Palavra: quem tem mais tempo de fé fala menos e pergunta mais.",
                   "Cada versículo se aplica primeiro a mim; nunca usem um texto para cobrar o outro.", "Direito de passar: “passo por hoje”.",
                   "Liberdade de consciência: ninguém diz o que ainda não crê (Mc 9.24); nenhuma decisão por pressão.",
                   "A fé de cada um não depende do namoro: cada um tenha um(a) discipulador(a) do mesmo sexo (Tt 2.3-5).",
                   "Lugar do encontro tranquilo, mas não isolado.", "Assuntos pesados vão para o pastor ou um conselheiro.",
                   "Uma vez por unidade, conversem com o casal mentor ou o pastor."],
}

content = {
    "meta": {"title": "Conhecendo Jesus: 52 semanas a dois", "edition": "2ª edição", "version": "2.0.0",
             "start": START.isoformat(), "end": "2027-12-17", "generated": dt.date.today().isoformat(),
             "bible": "Bíblia Livre (BLIVRE), © Diego Santos, Mario Sérgio e Marco Teles, fev. 2018, CC BY 4.0 Brasil",
             "tradition": "Fé reformada: Confissão de Westminster (1647) e Confissão Batista de Londres (1689)"},
    "front": front, "units": units, "weeks": weeks, "figures": FIGS, "appendix": appendix,
    "ntPlan": [{"day": i + 1, "date": (START + dt.timedelta(days=i)).isoformat(), "ref": d["ref"], "book": d["book"]} for i, d in enumerate(ntplan.PLAN)],
}
json.dump(content, open(f"{OUT}/data/content.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", os.path.getsize(f"{OUT}/data/content.json") // 1024, "KB;", len(FIGS), "figuras")
