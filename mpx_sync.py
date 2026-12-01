#!/usr/bin/env python3
"""Montagem rápida de clipes de luxo cortados nos ataques da voz/melodia,
cor natural escurecida e uma frase fixa em branco.

Uso: python3 mpx_sync.py <musica.wav> <cuts.json> <pasta_clipes> <pasta_fontes> <saida.mp4> [preview_segundos]
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MUSIC, CUTS_JSON, CLIPS, FONTS, OUT = sys.argv[1:6]
PREVIEW = sys.argv[6] if len(sys.argv) > 6 else None
W, H, FPS = 1080, 1920, 30
A_START = float(os.environ.get("A_START", 12.0))  # início no som do TikTok
CUTS = json.load(open(CUTS_JSON))   # cortes no tempo do vídeo
DUR = CUTS[-1]
DROP = float(os.environ.get("DROP", 4.25))  # -1 desliga o flash
NO_TEXT = os.environ.get("NO_TEXT") == "1"
BEATS = [b - A_START for b in (16.25, 16.97, 17.6, 18.23, 18.85, 19.48, 20.11, 20.74, 21.36, 21.99, 22.62,
                               23.24, 23.87, 24.5, 25.12, 25.75, 26.35, 26.98, 27.61, 28.23)]

# (arquivo, início no clipe, centro do recorte 0..1)
SEQ = [
    ("40101", 4.0, 0.50),      # janela do avião
    ("28888", 2.0, 0.48),      # relógio no pulso
    ("px5778858", 3.0, 0.50),  # festa no jato particular
    ("4196", 3.0, 0.50),       # suíte de hotel
    ("px6230465", 4.0, 0.50),  # Rolex azul
    ("px14109774", 6.0, 0.50), # jatos particulares
    ("75", 2.0, 0.55),         # conversível na garagem (pausa antes do drop)
    ("px17051328", 4.0, 0.45), # DROP: Lamborghini branca
    ("px16580831", 6.0, 0.50), # mansão com piscina (drone)
    ("18304", 1.0, 0.45),      # dólares
    ("px7727416", 5.0, 0.52),  # Lamborghini preta
    ("px7586817", 4.0, 0.50),  # iates no porto (drone)
    ("px17197593", 2.0, 0.50), # Rolex verde
    ("px10975123", 4.0, 0.50), # villa vista de cima
    ("px14052063", 1.5, 0.40), # Lamborghini laranja
    ("4045", 2.0, 0.50),       # piscina de luxo
    ("51549", 5.0, 0.55),      # champanhe
    ("px6346159", 2.0, 0.45),  # iate no mar azul
    ("42342", 2.0, 0.60),      # cidade à noite
    ("px7727415", 3.0, 0.50),  # Lamborghini de frente
    ("2883", 2.0, 0.55),       # Maldivas
    ("44070", 1.0, 0.84),      # relógio na caixa
    ("4280", 2.0, 0.60),       # iate
    ("41241", 0.5, 0.80),      # jantar com vinho
    ("2862", 2.0, 0.55),       # barras de ouro
    ("74", 0.5, 0.30),         # esportivo vermelho na garagem
    ("44500", 3.0, 0.70),      # pôr do sol no terraço (fim)
]
if os.environ.get("SEQ_JSON"):
    SEQ = [tuple(x) for x in json.load(open(os.environ["SEQ_JSON"]))]
assert len(SEQ) == len(CUTS) - 1, (len(SEQ), len(CUTS))

LINE1 = "DEFINA SUAS METAS,"
LINE2 = "EXECUTE SEUS PLANOS."
WHITE = np.array([0.97, 0.97, 0.97], np.float32)


def build_background(path):
    grade = os.environ.get("GRADE") or "eq=brightness=-0.05:saturation=0.85:contrast=1.06,curves=all='0/0 0.5/0.4 1/0.92'"
    inputs, fc = [], []
    for n, ((cid, ss, cx), a, b) in enumerate(zip(SEQ, CUTS, CUTS[1:])):
        frames = round(b * FPS) - round(a * FPS)
        inputs += ["-ss", str(ss), "-i", f"{CLIPS}/{cid}.mp4"]
        z = f"scale=w='1080*(1+0.05*t/{max(b - a, 0.1):.3f})':h=-2:eval=frame,crop=1080:1920"
        fc.append(f"[{n}:v]fps={FPS},scale=1920:1080,crop=608:1080:'min(max({cx}*1920-304,0),1312)':0,"
                  f"scale=1080:1920:flags=lanczos,{z},unsharp=5:5:0.5,{grade},"
                  f"trim=end_frame={frames},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v{n}]")
    fc.append("".join(f"[v{n}]" for n in range(len(SEQ))) + f"concat=n={len(SEQ)}:v=1:a=0[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", path], check=True)


class Text:
    def __init__(self, text, font, size, spacing):
        f = ImageFont.truetype(font, size)
        ws = [f.getlength(c) for c in text]
        pad = 60
        img = Image.new("L", (int(sum(ws) + spacing * (len(text) - 1)) + 2 * pad, size * 2 + 2 * pad))
        d = ImageDraw.Draw(img)
        x = pad
        for c, w in zip(text, ws):
            d.text((x, pad), c, font=f, fill=255)
            x += w + spacing
        img = img.crop(img.getbbox())
        big = Image.new("L", (img.width + 2 * pad, img.height + 2 * pad))
        big.paste(img, (pad, pad))
        self.m = np.asarray(big, np.float32) / 255
        self.shadow = np.asarray(big.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        self.glow = np.asarray(big.filter(ImageFilter.GaussianBlur(12)), np.float32) / 255

    def draw(self, f, cx, cy, glow=0.0):
        h, w = self.m.shape
        x0, y0 = int(cx - w / 2), int(cy - h / 2)
        r = f[y0:y0 + h, x0:x0 + w]
        r *= 1 - 0.75 * np.clip(self.shadow * 1.8, 0, 1)[..., None]
        if glow > 0:
            r += self.glow[..., None] * WHITE * 0.35 * glow
        ma = self.m[..., None]
        r[:] = r * (1 - ma) + WHITE * ma


T1 = Text(LINE1, f"{FONTS}/f3.ttf", 54, 7)
T2 = Text(LINE2, f"{FONTS}/f4.ttf", 60, 7)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.65 * np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2, 0, 1))[..., None]
yv = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]
SHADE = 1 - 0.3 * np.exp(-((yv + 0.0) / 0.2) ** 2)
del xx, yy, yv
rng = np.random.default_rng(5)
GRAIN = [np.kron(rng.normal(0, 0.014, (H // 2, W // 2)).astype(np.float32), np.ones((2, 2), np.float32))[..., None]
         for _ in range(6)]


def pulse(t):
    past = [t - b for b in BEATS if 0 <= t - b < 0.4]
    return float(np.exp(-past[-1] * 10)) if past else 0.0


FX = os.environ.get("FX") == "1"   # modo frenético: punch-zoom, flash, RGB split e tremida em cada corte
BAR_CUTS = set(round(x, 3) for x in json.load(open(os.environ["BAR_CUTS"]))) if os.environ.get("BAR_CUTS") else set()


def fx(f, t, i):
    past = [c for c in CUTS[1:-1] if 0 <= t - c < 0.5]
    if not past:
        return f
    c = past[-1]
    d = t - c
    bar = round(c, 3) in BAR_CUTS
    z = 1 + (0.14 if bar else 0.08) * np.exp(-d * 11)
    if z > 1.004:
        img = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
        nw, nh = int(W * z), int(H * z)
        ox = int((nw - W) / 2 + (np.sin(i * 7.3) * 14 * np.exp(-d * 16) if bar else 0))
        oy = int((nh - H) / 2 + (np.cos(i * 5.1) * 14 * np.exp(-d * 16) if bar else 0))
        f = np.asarray(img.resize((nw, nh), Image.BILINEAR).crop((ox, oy, ox + W, oy + H)), np.float32) / 255
    f = f + np.exp(-d * 20) * (0.38 if bar else 0.10)
    if bar:
        sh = int(16 * np.exp(-d * 12))
        if sh:
            f = f.copy()
            f[..., 0] = np.roll(f[..., 0], sh, axis=1)
            f[..., 2] = np.roll(f[..., 2], -sh, axis=1)
    return f


def compose(bg, i):
    t = i / FPS
    f = bg.astype(np.float32) / 255 * SHADE * (0.95 if FX else 0.85) * VIG
    if FX:
        f = fx(f, t, i)
    if 0 <= t - DROP < 0.2:  # flash branco curto no drop
        f += np.exp(-(t - DROP) * 18) * 0.45
    cy = H * 0.5
    if not NO_TEXT:
        T1.draw(f, W / 2, cy - 42)
        T2.draw(f, W / 2, cy + 42, glow=pulse(t))
    f += GRAIN[i % len(GRAIN)]
    f *= min(1.0, (DUR - t) / 0.3, 0.4 + t / 0.12)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


def main():
    bgp = OUT + ".bg.mp4"
    build_background(bgp)
    if PREVIEW:
        for s in PREVIEW.split(","):
            i = int(float(s) * FPS)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(i / FPS), "-i", bgp, "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            Image.fromarray(compose(np.frombuffer(raw, np.uint8).reshape(H, W, 3), i)).save(f"{OUT}_{s}.jpg", quality=88)
        return
    n = round(DUR * FPS)
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", bgp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-ss", str(A_START), "-t", f"{DUR:.3f}", "-i", MUSIC,
                           "-af", f"afade=t=out:st={DUR - 0.3:.3f}:d=0.3",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k", "-shortest", OUT],
                          stdin=subprocess.PIPE)
    last = None
    for i in range(n):
        raw = rd.stdout.read(W * H * 3)
        if len(raw) == W * H * 3:
            last = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        wr.stdin.write(compose(last, i).tobytes())
    wr.stdin.close()
    wr.wait()
    rd.kill()
    print("ok", OUT)


if __name__ == "__main__":
    main()
