"""Plano: Novo Testamento completo em 364 dias (52 semanas x 7), começando pelos Evangelhos.
Capítulos com até 32 versículos = 1 dia; capítulos maiores divididos em partes iguais."""
import math, datetime as dt
import bible

NT = [("Mt", "Mateus"), ("Mc", "Marcos"), ("Lc", "Lucas"), ("Jo", "João"), ("At", "Atos"), ("Rm", "Romanos"),
      ("1Co", "1 Coríntios"), ("2Co", "2 Coríntios"), ("Gl", "Gálatas"), ("Ef", "Efésios"), ("Fp", "Filipenses"),
      ("Cl", "Colossenses"), ("1Ts", "1 Tessalonicenses"), ("2Ts", "2 Tessalonicenses"), ("1Tm", "1 Timóteo"),
      ("2Tm", "2 Timóteo"), ("Tt", "Tito"), ("Fm", "Filemom"), ("Hb", "Hebreus"), ("Tg", "Tiago"), ("1Pe", "1 Pedro"),
      ("2Pe", "2 Pedro"), ("1Jo", "1 João"), ("2Jo", "2 João"), ("3Jo", "3 João"), ("Jd", "Judas"), ("Ap", "Apocalipse")]
TH = 32

def build_plan():
    days = []
    for ab, name in NT:
        for ci, ch in enumerate(bible.BIB[ab], start=1):
            n = len(ch); parts = max(1, math.ceil(n / TH))
            size = math.ceil(n / parts)
            for p in range(parts):
                a = p * size + 1; b = min(n, (p + 1) * size)
                if a > n:
                    continue
                if parts == 1:
                    ref = f"{name} {ci}" if ab not in bible.SINGLE_CH else f"{name} 1-{n}"
                else:
                    ref = f"{name} {ci}.{a}-{b}"
                days.append({"ref": ref, "verses": [(ci, v, bible._clean(ch[v - 1])) for v in range(a, b + 1)],
                             "book": name})
    return days

PLAN = build_plan()
assert len(PLAN) == 364, len(PLAN)

if __name__ == "__main__":
    START = dt.date(2026, 12, 18)
    for i in [0, 1, 7, 98, 100, 150, 363]:
        print(i + 1, START + dt.timedelta(days=i), PLAN[i]["ref"], len(PLAN[i]["verses"]))
    # where each book starts
    seen = set()
    for i, d in enumerate(PLAN):
        if d["book"] not in seen:
            seen.add(d["book"]); print(d["book"], "dia", i + 1, "semana", i // 7 + 1)
