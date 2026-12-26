"""Endereços no YouTube dos louvores e vídeos (usados pelo livro e pelo app).

youtube.json guarda os vídeos já conferidos: id e título. Quando não há um vídeo
conferido, o link abre uma busca no YouTube, que nunca fica quebrada.
Para trocar um vídeo, mude o id no youtube.json e rode atualizar_links.py."""
import json, os
from urllib.parse import quote

_ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "youtube.json")
IDS = json.load(open(_ARQ, encoding="utf-8"))

def link(grupo, chave, busca):
    v = IDS[grupo].get(chave)
    if v: return "https://www.youtube.com/watch?v=" + v["id"]
    return "https://www.youtube.com/results?search_query=" + quote(busca)
