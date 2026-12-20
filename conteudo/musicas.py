from urllib.parse import quote

# título, intérprete (ou "hino" para hinos tradicionais, que têm muitas gravações)
S = {
 "noite": ("Noite de Paz", "hino"), "vinde": ("Ó Vinde, Fiéis", "hino"), "anjos": ("Eis dos Anjos a Harmonia", "hino"),
 "firme": ("Firme nas Promessas", "hino"), "doxo": ("Doxologia (A Deus, supremo Benfeitor)", "hino"),
 "santo3": ("Santo, Santo, Santo", "hino"), "grandioso": ("Grandioso És Tu", "hino"), "contabencaos": ("Conta as Bênçãos", "hino"),
 "abraao": ("Ao Deus de Abraão Louvai", "hino"), "fiel": ("Tu És Fiel, Senhor", "hino"), "graca": ("Maravilhosa Graça", "hino"),
 "rudecruz": ("Rude Cruz", "hino"), "tudo": ("Tudo Entregarei", "hino"), "maisperto": ("Mais Perto Quero Estar", "hino"),
 "saudai": ("Saudai o Nome de Jesus", "hino"), "vencendo": ("Vencendo Vem Jesus", "hino"), "ressuscitou": ("Cristo Já Ressuscitou", "hino"),
 "elevive": ("Porque Ele Vive", "hino"), "feliz": ("Sou Feliz com Jesus", "hino"), "mestre": ("Mestre, o Mar se Revolta", "hino"),
 "cuidara": ("Deus Cuidará de Ti", "hino"), "alvo": ("Alvo Mais que a Neve", "hino"), "castelo": ("Castelo Forte", "hino"),
 "brilha": ("Brilha, Jesus", "cântico"),
 "explica": ("Ninguém Explica Deus", "Preto no Branco"), "precisodeti": ("Preciso de Ti", "Diante do Trono"),
 "lugar": ("Lugar Secreto", "Gabriela Rocha"), "quaogrande": ("Quão Grande é o Meu Deus", "Soraya Moraes"),
 "teunome": ("Teu Santo Nome", "Gabriela Rocha"), "raridade": ("Raridade", "Anderson Freire"), "deusmeama": ("Deus Me Ama", "Thalles Roberto"),
 "aguas": ("Águas Purificadoras", "Diante do Trono"), "humano": ("Sou Humano", "Bruna Karla"), "restitui": ("Restitui", "Toque no Altar"),
 "promessas": ("Deus de Promessas", "Toque no Altar"), "jireh": ("Jeová Jireh", "Aline Barros"), "sangue": ("Nada Além do Sangue", "Fernandinho"),
 "altopreco": ("Alto Preço", "Asaph Borba"), "pescruz": ("Aos Pés da Cruz", "Kleber Lucas"), "lindo": ("Lindo És", "Livres para Adorar"),
 "sonda": ("Sonda-me, Usa-me", "Aline Barros"), "braços": ("Em Teus Braços", "Laura Souguellis"), "agradeco": ("Te Agradeço", "Diante do Trono"),
 "galileu": ("Galileu", "Fernandinho"), "aclame": ("Aclame ao Senhor", "Diante do Trono"), "novahist": ("Uma Nova História", "Fernandinho"),
 "grandes": ("Grandes Coisas", "Fernandinho"), "deusedeus": ("Deus é Deus", "Delino Marçal"), "ressuscitame": ("Ressuscita-me", "Aline Barros"),
 "milagre": ("Faz um Milagre em Mim", "Régis Danese"), "ousado": ("Ousado Amor", "Isaias Saad"), "ninguemama": ("Ninguém Te Ama Como Eu", "Martinha"),
 "bondade": ("Bondade de Deus", "Isaias Saad"), "rendido": ("Rendido Estou", "Aline Barros"), "espirito": ("Santo Espírito", "Laura Souguellis"),
 "chover": ("Faz Chover", "Fernandinho"), "atos2": ("Atos 2", "Gabriela Rocha"), "oceanos": ("Oceanos", "Ana Nóbrega"),
 "cuida": ("Deus Cuida de Mim", "Kleber Lucas"), "advogado": ("Advogado Fiel", "Bruna Karla"), "bom": ("Ele Continua Sendo Bom", "Paulo César Baruk"),
 "aele": ("A Ele a Glória", "Diante do Trono"),
}

# semana: (abertura do encontro, encerramento, [para ouvir na semana])
PLANO = {
 1: ("noite", "vinde", ["anjos", "explica"]), 2: ("firme", "doxo", ["precisodeti", "lugar"]),
 3: ("santo3", "grandioso", ["quaogrande", "teunome"]), 4: ("contabencaos", "doxo", ["raridade", "deusmeama"]),
 5: ("aguas", "graca", ["humano", "restitui"]), 6: ("abraao", "fiel", ["promessas", "jireh"]),
 7: ("sangue", "rudecruz", ["altopreco", "pescruz"]), 8: ("tudo", "doxo", ["lindo", "sonda"]),
 9: ("maisperto", "santo3", ["braços", "agradeco"]), 10: ("saudai", "vencendo", ["galileu", "aclame"]),
 11: ("saudai", "grandioso", ["explica", "lindo"]), 12: ("vencendo", "doxo", ["novahist", "grandes"]),
 13: ("deusedeus", "fiel", ["ressuscitame", "milagre"]), 14: ("maisperto", "rudecruz", ["galileu", "altopreco"]),
 15: ("rudecruz", "graca", ["pescruz", "sangue"]), 16: ("ressuscitou", "elevive", ["ressuscitame", "galileu"]),
 17: ("graca", "feliz", ["ousado", "ninguemama"]), 18: ("tudo", "doxo", ["milagre", "novahist"]),
 19: ("feliz", "fiel", ["deusmeama", "bondade"]), 20: ("rudecruz", "sangue", ["altopreco", "agradeco"]),
 21: ("saudai", "vencendo", ["rendido", "deusedeus"]), 22: ("espirito", "doxo", ["chover", "atos2"]),
 23: ("maisperto", "contabencaos", ["lugar", "precisodeti"]), 24: ("firme", "doxo", ["sonda", "braços"]),
 25: ("santo3", "grandioso", ["aclame", "teunome"]), 26: ("mestre", "cuidara", ["oceanos", "cuida"]),
 27: ("brilha", "doxo", ["sonda", "rendido"]), 28: ("tudo", "alvo", ["aguas", "humano"]),
 29: ("graca", "feliz", ["ninguemama", "ousado"]), 30: ("maisperto", "tudo", ["lindo", "galileu"]),
 31: ("espirito", "doxo", ["braços", "sonda"]), 32: ("castelo", "alvo", ["advogado", "restitui"]),
 33: ("graca", "rudecruz", ["restitui", "humano"]), 34: ("tudo", "doxo", ["rendido", "lindo"]),
 35: ("contabencaos", "feliz", ["ousado", "bondade"]), 36: ("feliz", "fiel", ["bom", "cuida"]),
 37: ("castelo", "doxo", ["aclame", "agradeco"]), 38: ("tudo", "doxo", ["sonda", "grandes"]),
 39: ("contabencaos", "fiel", ["bondade", "agradeco"]), 40: ("maisperto", "doxo", ["braços", "promessas"]),
 41: ("alvo", "tudo", ["aguas", "sonda"]), 42: ("contabencaos", "doxo", ["jireh", "agradeco"]),
 43: ("santo3", "maisperto", ["sonda", "lindo"]), 44: ("brilha", "doxo", ["ousado", "galileu"]),
 45: ("vencendo", "tudo", ["grandes", "deusedeus"]), 46: ("brilha", "vencendo", ["atos2", "novahist"]),
 47: ("castelo", "vencendo", ["advogado", "deusedeus"]), 48: ("grandioso", "contabencaos", ["quaogrande", "agradeco"]),
 49: ("vencendo", "elevive", ["galileu", "oceanos"]), 50: ("santo3", "feliz", ["aclame", "lindo"]),
 51: ("firme", "fiel", ["braços", "bom"]), 52: ("grandioso", "doxo", ["aele", "noite"]),
}
assert len(PLANO) == 52 and all(k in S for v in PLANO.values() for k in [v[0], v[1]] + v[2])

def url(key):
    t, a = S[key]
    q = f"{t} hino" if a == "hino" else (t if a == "cântico" else f"{t} {a}")
    return "https://open.spotify.com/search/" + quote(q)

def label(key):
    t, a = S[key]
    return f"{t}" + ("" if a in ("hino", "cântico") else f" — {a}") + (" (hino)" if a == "hino" else "")
