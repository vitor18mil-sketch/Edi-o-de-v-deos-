#!/usr/bin/env python3
"""Coleta clipes do Mixkit por tema e guarda só os com "Mixkit Stock Video Free License"
(uso comercial liberado, sem crédito obrigatório). Os de "Restricted License" são descartados.

Uso: python3 gerador/coletar.py [tema1 tema2 ...]
Atualiza gerador/catalogo.json  ->  {id: {"slug", "tema", "titulo"}}
"""
import json
import os
import re
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
CAT = os.path.join(AQUI, "catalogo.json")
LIVRE = "Mixkit Stock Video Free License"

TEMAS_PADRAO = [
    "paris", "eiffel-tower", "travel", "airplane", "airport", "beach", "sea", "sunset", "tropical",
    "pool", "hotel", "luxury", "champagne", "wine", "city", "night", "new-york", "italy", "venice",
    "woman", "girl", "fashion", "shopping", "beauty", "skin-care", "spa", "bath", "candle",
    "flowers", "coffee", "breakfast", "yoga", "meditation", "journal", "writing", "book",
    "stars", "sky", "clouds", "moon", "car", "dance", "friends", "party", "christmas", "fireworks",
    "money", "success", "laptop", "gym", "fitness", "running", "mountain", "lake", "snow", "rain",
]


def get(url):
    out = ""
    for tentativa in range(6):
        r = subprocess.run(["curl", "-s", "-m", "40", "-L", "-w", "\n%{http_code}", url],
                           capture_output=True, text=True, errors="ignore")
        corpo, _, cod = r.stdout.rpartition("\n")
        if cod == "200":
            return corpo
        if cod == "404":
            return ""
        out = corpo
        time.sleep(5 + tentativa * 10)
    return out


def itens(html):
    """VideoObjects do JSON-LD da página de busca: (id, slug, nome, licença)."""
    for m in re.finditer(r'"@id":"https://mixkit\.co/free-stock-video/([a-z0-9-]+-(\d+))/#video",'
                         r'"name":"([^"]*)","copyrightNotice":"([^"]*)"', html):
        yield m.group(2), m.group(1), m.group(3), m.group(4)


def main():
    temas = sys.argv[1:] or TEMAS_PADRAO
    cat = json.load(open(CAT)) if os.path.exists(CAT) else {}
    antes = len(cat)
    for tema in temas:
        vistos = set()
        for pag in range(1, 6):
            html = get(f"https://mixkit.co/free-stock-video/{tema}/" + (f"?page={pag}" if pag > 1 else ""))
            achados = list(itens(html))
            ids = {a[0] for a in achados}
            if not ids or ids <= vistos:
                break
            vistos |= ids
            for mid, slug, nome, lic in achados:
                if lic == LIVRE and mid not in cat:
                    cat[mid] = {"slug": slug, "tema": tema, "titulo": nome}
            time.sleep(1.5)
        print(f"{tema}: {len(vistos)} vistos", flush=True)
    json.dump(cat, open(CAT, "w"), indent=1, ensure_ascii=False, sort_keys=True)
    print(f"catálogo: {len(cat)} clipes livres (+{len(cat) - antes})")


if __name__ == "__main__":
    main()
