#!/usr/bin/env python3
"""Monta um vídeo vertical 1080x1920 a partir de um roteiro JSON (sem áudio: o som entra no TikTok).

Uso: python3 gerador/montar.py roteiros/2026-12-02/01-paris.json

Roteiro:
{
  "saida": "videos/2026-12-02/01-paris.mp4",
  "grade": "quente" | "noite" | "suave" | "natural",
  "cenas": [ {"id": "4353", "ini": 1.0, "dur": 2.5, "x": 0.5, "pan": 0.04}, ... ],
  "textos": [ {"de": 0, "ate": 3, "texto": "linha 1\\nlinha *destaque*", "y": 0.30,
               "tam": 66, "estrelas": true}, ... ]
}
- x: posição horizontal do assunto no clipe original (0 = esquerda, 1 = direita); pan: deslocamento suave durante a cena.
- *palavra* no texto sai em Playfair itálico (destaque).

Modo foto (post de foto/carrossel): {"formato": "foto", "saida": "videos/D/02-tema.jpg", "grade": "suave",
  "slides": [{"id": "pbf123", "x": 0.5, "y": 0.5, "textos": [{"texto": "...", "y": 0.25}]},
             {"id": "4368", "ini": 2.0, "textos": [...]}]}   -> 02-tema-1.jpg, 02-tema-2.jpg, ...
"""
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTES = os.path.join(RAIZ, "fonts")
CACHE = os.environ.get("CLIPES", os.path.join(RAIZ, ".clipes"))
W, H, FPS = 1080, 1920, 30

GRADES = {
    "natural": "eq=contrast=1.05:saturation=1.05",
    "quente": "eq=contrast=1.06:saturation=1.08:gamma=0.98,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03",
    "noite": "eq=contrast=1.10:saturation=1.10:brightness=-0.03,colorbalance=rs=0.03:bs=-0.02:rh=0.04:bh=-0.03",
    "suave": "eq=contrast=0.96:saturation=0.92:brightness=0.02,colorbalance=rs=0.03:gs=0.01:bs=-0.01",
}
CREME = (255, 249, 228, 255)


_CATALOGO = None


def item(mid):
    global _CATALOGO
    if _CATALOGO is None:
        _CATALOGO = json.load(open(os.path.join(RAIZ, "gerador", "catalogo.json")))
    return _CATALOGO.get(mid, {})


def baixar(mid):
    os.makedirs(CACHE, exist_ok=True)
    info = item(mid)
    ext = ".jpg" if info.get("tipo") == "foto" else ".mp4"
    dst = os.path.join(CACHE, f"{mid}{ext}")
    if os.path.exists(dst) and os.path.getsize(dst) > 20000:
        return dst
    if info.get("url"):  # Pixabay (ou qualquer item com URL direta)
        for tentativa in range(5):
            subprocess.run(["curl", "-s", "-L", "-m", "300", "-o", dst, info["url"]])
            if os.path.exists(dst) and os.path.getsize(dst) > 20000:
                return dst
            time.sleep(30 + 30 * tentativa)  # 429 do CDN: espera e tenta de novo
        raise SystemExit(f"não consegui baixar {mid}")
    for q in ("1080", "720"):
        subprocess.run(["curl", "-s", "-m", "300", "-o", dst, f"https://assets.mixkit.co/videos/{mid}/{mid}-{q}.mp4"])
        if os.path.exists(dst) and os.path.getsize(dst) > 50000:
            return dst
    raise SystemExit(f"não consegui baixar o clipe {mid}")


def tamanho(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    w, h = o.strip().split(",")[:2]
    return int(w), int(h)


def fonte(nome, tam):
    return ImageFont.truetype(os.path.join(FONTES, nome), tam)


def estrela(d, cx, cy, r, cor):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=cor)


def render_texto(t, path):
    """PNG RGBA 1080x1920 com o texto centralizado, sombra suave e estrelas opcionais."""
    tam = t.get("tam", 72)
    base = fonte(t.get("fonte", "Montserrat-Bold.ttf"), tam)
    dest = fonte("PlayfairDisplay-BoldItalic.ttf", int(tam * 1.18))
    esp = fonte("Montserrat-Bold.ttf", tam).getlength(" ")
    maxw = W - 2 * 110

    # quebra em linhas: respeita \n e quebra palavras que passarem da largura
    linhas = []
    for bruta in t["texto"].split("\n"):
        atual, larg, em_dest = [], 0, False
        for pal in bruta.split(" "):
            if not pal:
                continue
            if pal.startswith("*"):
                em_dest = True
            f = dest if em_dest else base
            if pal.endswith("*"):
                em_dest = False
            limpa = pal.strip("*")
            lw = f.getlength(limpa)
            if atual and larg + esp + lw > maxw:
                linhas.append(atual)
                atual, larg = [], 0
            atual.append((limpa, f))
            larg += (esp if len(atual) > 1 else 0) + lw
        linhas.append(atual)

    alt_linha = int(tam * 1.32)
    total = alt_linha * len(linhas)
    y0 = int(H * t.get("y", 0.30) - total / 2)

    camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc, ds = ImageDraw.Draw(camada), ImageDraw.Draw(sombra)
    caixas = []
    for i, ln in enumerate(linhas):
        largura = sum(f.getlength(p) for p, f in ln) + esp * (len(ln) - 1)
        x = (W - largura) / 2
        yb = y0 + i * alt_linha + int(tam * 1.0)  # linha de base
        for p, f in ln:
            for dd, cor in ((ds, (0, 0, 0, 200)), (dc, CREME)):
                dd.text((x, yb), p, font=f, fill=cor, anchor="ls")
            x += f.getlength(p) + esp
        caixas.append(((W - largura) / 2, (W + largura) / 2))
    if t.get("estrelas", True) and caixas:
        rnd = random.Random(t["texto"])
        esq = min(c[0] for c in caixas)
        dir_ = max(c[1] for c in caixas)
        locais = [(esq - 45, y0 - 10, 20), (dir_ + 40, y0 + 25, 13), (esq + 30, y0 + total + 25, 15),
                  (dir_ - 20, y0 + total + 40, 22), (W / 2 + rnd.randint(-120, 120), y0 - 45, 11)]
        for cx, cy, r in locais:
            cx = min(max(cx, 40), W - 40)
            estrela(ds, cx, cy, r, (0, 0, 0, 160))
            estrela(dc, cx, cy, r, CREME)
    sombra = sombra.filter(ImageFilter.GaussianBlur(9))
    Image.alpha_composite(sombra, camada).save(path)


def cena_foto(c, src, out, grade):
    """Foto parada vira cena com zoom lento (Ken Burns). c["kb"] = quanto aproxima (padrão 0.08)."""
    sw, sh = tamanho(src)
    esc = max(2 * W / sw, 2 * H / sh)
    nw, nh = int(sw * esc) // 2 * 2, int(sh * esc) // 2 * 2
    x0 = int(min(max(c.get("x", 0.5) * nw - W, 0), nw - 2 * W))
    y0 = int(min(max(c.get("y", 0.5) * nh - H, 0), nh - 2 * H))
    n = int(c["dur"] * FPS)
    kb = c.get("kb", 0.08)
    z = f"1+{kb}*on/{n}" if kb >= 0 else f"{1 - kb}+{kb}*on/{n}"
    vf = (f"scale={nw}:{nh}:flags=lanczos,crop={2 * W}:{2 * H}:{x0}:{y0},"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          f"{GRADES[grade]},format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "fast", "-crf", "16", out], check=True)
    return out


def cena(c, idx, tmp, grade):
    src = baixar(c["id"])
    if src.endswith(".jpg"):
        return cena_foto(c, src, os.path.join(tmp, f"c{idx:02d}.mp4"), grade)
    sw, sh = tamanho(src)
    esc = max(W / sw, H / sh) * c.get("zoom", 1.06)
    nw, nh = int(sw * esc) // 2 * 2, int(sh * esc) // 2 * 2
    dur = c["dur"]
    # x = posição horizontal do assunto no clipe original (0..1); o recorte se centra nele
    x0 = min(max(c.get("x", 0.5) * nw - W / 2, 0), nw - W)
    pan = (nw - W) * c.get("pan", 0.0)
    xa = f"max(0,min({nw - W},{x0:.1f}+({pan:.1f})*(t/{dur})-({pan / 2:.1f})))"
    ya = f"{(nh - H) * c.get('y', 0.5):.1f}"
    vel = c.get("vel", 1.0)
    vf = (f"setpts=PTS/{vel},scale={nw}:{nh}:flags=lanczos,crop={W}:{H}:'{xa}':'{ya}',"
          f"fps={FPS},{GRADES[grade]},format=yuv420p")
    out = os.path.join(tmp, f"c{idx:02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c.get("ini", 0)), "-i", src, "-an",
                    "-vf", vf, "-t", str(dur), "-c:v", "libx264", "-preset", "fast", "-crf", "16", out], check=True)
    return out


def fotos(r, saida, grade):
    """Modo foto (post de foto/carrossel do TikTok): cada slide vira um JPG 1080x1920 com texto.
    Slide: {"id": "pbf123" ou id de vídeo, "ini": 2.0 (quadro do vídeo), "x": 0.5, "y": 0.5, "textos": [...]}"""
    base_saida = saida[:-4] if saida.endswith((".jpg", ".mp4")) else saida
    with tempfile.TemporaryDirectory() as tmp:
        for n, s in enumerate(r["slides"], 1):
            src = baixar(s["id"])
            sw, sh = tamanho(src)
            esc = max(W / sw, H / sh)
            nw, nh = int(sw * esc) // 2 * 2, int(sh * esc) // 2 * 2
            x0 = int(min(max(s.get("x", 0.5) * nw - W / 2, 0), nw - W))
            y0 = int(min(max(s.get("y", 0.5) * nh - H / 2, 0), nh - H))
            fundo = os.path.join(tmp, f"f{n}.png")
            pre = [] if src.endswith(".jpg") else ["-ss", str(s.get("ini", 1))]
            subprocess.run(["ffmpeg", "-v", "error", "-y", *pre, "-i", src, "-frames:v", "1", "-vf",
                            f"scale={nw}:{nh}:flags=lanczos,crop={W}:{H}:{x0}:{y0},{GRADES[grade]},"
                            "vignette=angle=PI/5", fundo], check=True)
            im = Image.open(fundo).convert("RGBA")
            for i, t in enumerate(s.get("textos", [])):
                png = os.path.join(tmp, f"s{n}t{i}.png")
                render_texto(t, png)
                im = Image.alpha_composite(im, Image.open(png))
            dst = f"{base_saida}-{n}.jpg"
            im.convert("RGB").save(dst, quality=92)
            print(dst)


def main(roteiro):
    r = json.load(open(roteiro))
    saida = os.path.join(RAIZ, r["saida"])
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    grade = r.get("grade", "natural")
    if r.get("formato") == "foto":
        return fotos(r, saida, grade)
    with tempfile.TemporaryDirectory() as tmp:
        partes = [cena(c, i, tmp, grade) for i, c in enumerate(r["cenas"])]
        lista = os.path.join(tmp, "lista.txt")
        open(lista, "w").write("".join(f"file '{p}'\n" for p in partes))
        base = os.path.join(tmp, "base.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista,
                        "-c", "copy", base], check=True)
        total = sum(c["dur"] for c in r["cenas"])

        entradas, filtros = ["-i", base], []
        # vinheta leve + granulado para o visual "aesthetic"
        filtros.append("[0:v]vignette=angle=PI/5,noise=alls=3:allf=t[v0]")
        ultimo = "v0"
        for i, t in enumerate(r.get("textos", [])):
            png = os.path.join(tmp, f"t{i}.png")
            render_texto(t, png)
            d = t["ate"] - t["de"]
            entradas += ["-loop", "1", "-framerate", str(FPS), "-t", str(d), "-i", png]
            filtros.append(f"[{i + 1}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,"
                           f"fade=t=out:st={max(d - 0.2, 0):.2f}:d=0.2:alpha=1,setpts=PTS+{t['de']}/TB[t{i}]")
            filtros.append(f"[{ultimo}][t{i}]overlay=0:0:eof_action=pass[v{i + 1}]")
            ultimo = f"v{i + 1}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros),
                        "-map", f"[{ultimo}]", "-t", str(total), "-r", str(FPS), "-c:v", "libx264",
                        "-preset", "slow", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        saida], check=True)
        capa = saida[:-4] + "-capa.jpg"
        tc = r.get("capa_em", min(1.2, total / 2))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(tc), "-i", saida, "-frames:v", "1",
                        "-q:v", "3", capa], check=True)
    print(saida)


if __name__ == "__main__":
    for arq in sys.argv[1:]:
        main(arq)
