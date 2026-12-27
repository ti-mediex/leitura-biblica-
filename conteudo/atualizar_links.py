"""Atualiza só os links de louvores e vídeos em web/data/content.json.

Use quando mudar apenas links: não precisa dos arquivos da Bíblia e das figuras
que o export_json.py exige. Rode: python3 conteudo/atualizar_links.py"""
import json, os
import musicas as MU, vozes as VZ

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web", "data", "content.json")
content = json.load(open(ARQ, encoding="utf-8"))

for w in content["weeks"]:
    n = w["n"]; ab, fim, sem = MU.PLANO[n]
    pares = [(w["music"]["open"], ab), (w["music"]["close"], fim), *zip(w["music"]["week"], sem)]
    for item, key in pares:
        assert item["title"] == MU.S[key][0], (n, item["title"], key)
        item["url"] = MU.url(key)
    assert [v["query"] for v in w["videos"]] == [q for _, q in VZ.VID[n]], n
    for v in w["videos"]:
        v["url"] = VZ.yt(v["query"])

with open(ARQ, "w", encoding="utf-8") as f:
    json.dump(content, f, ensure_ascii=False, separators=(",", ":"))
print("links atualizados")
