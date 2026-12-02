#!/usr/bin/env python3
"""Folha de contato com miniaturas do catálogo para escolher cenas.

Uso: python3 gerador/folha.py saida.jpg ID1 ID2 ...      (ou: --tema praia --tema spa)
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))


def thumb(mid, info):
    urls = [info["thumb"]] if info.get("thumb") else \
        [f"https://assets.mixkit.co/videos/{mid}/{mid}-thumb-{q}-0.jpg" for q in ("360", "720")]
    for u in urls:
        r = subprocess.run(["curl", "-s", "-L", "-m", "30", u], capture_output=True)
        try:
            return Image.open(io.BytesIO(r.stdout)).convert("RGB")
        except Exception:
            continue
    return Image.new("RGB", (320, 180), "gray")


def main():
    saida, args = sys.argv[1], sys.argv[2:]
    cat = json.load(open(os.path.join(AQUI, "catalogo.json")))
    ids = []
    i = 0
    while i < len(args):
        if args[i] == "--tema":
            ids += [k for k, v in cat.items() if v["tema"] == args[i + 1]]
            i += 2
        else:
            ids.append(args[i])
            i += 1
    cols, tw, th = 6, 320, 200
    rows = (len(ids) + cols - 1) // cols
    folha = Image.new("RGB", (cols * tw, rows * th), "black")
    d = ImageDraw.Draw(folha)
    f = ImageFont.truetype(os.path.join(os.path.dirname(AQUI), "fonts", "Montserrat-Bold.ttf"), 20)
    for n, mid in enumerate(ids):
        im = thumb(mid, cat.get(mid, {}))
        im.thumbnail((tw - 4, th - 4))
        x, y = (n % cols) * tw, (n // cols) * th
        folha.paste(im, (x + 2, y + 2))
        d.rectangle([x + 2, y + 2, x + 12 * len(mid) + 10, y + 28], fill="black")
        d.text((x + 6, y + 4), mid, font=f, fill="yellow")
    folha.save(saida, quality=85)
    print(saida, len(ids))


if __name__ == "__main__":
    main()
