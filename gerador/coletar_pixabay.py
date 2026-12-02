#!/usr/bin/env python3
"""Acrescenta vídeos e fotos do Pixabay ao gerador/catalogo.json pela API oficial.

Precisa da variável de ambiente PIXABAY_KEY (chave gratuita em https://pixabay.com/api/docs/).
Uso: python3 gerador/coletar_pixabay.py [--fotos] "skincare" "candle bath" "paris night" ...

Licença Pixabay: uso gratuito, inclusive comercial, sem crédito obrigatório. Não pode revender o
arquivo isolado nem sugerir endosso de pessoas ou marcas que apareçam.
Entradas no catálogo: id "pbv<id>" (vídeo) ou "pbf<id>" (foto), com "url" para download.
"""
import json
import os
import subprocess
import sys
import time
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
CAT = os.path.join(AQUI, "catalogo.json")


def api(caminho, **params):
    chave = os.environ.get("PIXABAY_KEY")
    if not chave:
        raise SystemExit("defina PIXABAY_KEY (configurações do ambiente) para usar o Pixabay")
    params.update(key=chave, safesearch="true", per_page=60)
    url = f"https://pixabay.com/api/{caminho}?{urllib.parse.urlencode(params)}"
    for tentativa in range(4):
        r = subprocess.run(["curl", "-s", "-m", "40", url], capture_output=True, text=True)
        try:
            return json.loads(r.stdout).get("hits", [])
        except json.JSONDecodeError:
            time.sleep(3 + tentativa * 5)
    print("falhou:", r.stdout[:200])
    return []


def main():
    args = sys.argv[1:]
    fotos = "--fotos" in args
    termos = [a for a in args if a != "--fotos"]
    cat = json.load(open(CAT)) if os.path.exists(CAT) else {}
    antes = len(cat)
    for termo in termos:
        n = 0
        for h in api("videos/", q=termo):
            v = h["videos"].get("large") or h["videos"].get("medium")
            if not v or not v.get("url") or h.get("duration", 0) < 4:
                continue
            mid = f"pbv{h['id']}"
            if mid not in cat:
                cat[mid] = {"fonte": "pixabay", "tipo": "video", "tema": termo, "titulo": h.get("tags", ""),
                            "url": v["url"], "thumb": v.get("thumbnail", ""), "pagina": h.get("pageURL", ""),
                            "w": v.get("width"), "h": v.get("height")}
                n += 1
        if fotos:
            for h in api("", q=termo, image_type="photo", orientation="vertical"):
                mid = f"pbf{h['id']}"
                if mid not in cat:
                    cat[mid] = {"fonte": "pixabay", "tipo": "foto", "tema": termo, "titulo": h.get("tags", ""),
                                "url": h["largeImageURL"], "thumb": h.get("webformatURL", ""),
                                "pagina": h.get("pageURL", ""), "w": h.get("imageWidth"), "h": h.get("imageHeight")}
                    n += 1
        print(f"{termo}: +{n}", flush=True)
        time.sleep(1)
    json.dump(cat, open(CAT, "w"), indent=1, ensure_ascii=False, sort_keys=True)
    print(f"catálogo: {len(cat)} itens (+{len(cat) - antes})")


if __name__ == "__main__":
    main()
