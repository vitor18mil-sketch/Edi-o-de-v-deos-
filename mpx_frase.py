#!/usr/bin/env python3
"""Vídeo estilo "Eu vou vencer": montagem de clipes de luxo cortados na batida,
grade escura laranja/preto e UMA frase fixa na tela.

Uso: python3 mpx_frase.py <musica.wav> <pasta_clipes> <pasta_fontes> <saida.mp4> [preview_segundos]
"""
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MUSIC, CLIPS, FONTS, OUT = sys.argv[1:5]
PREVIEW = sys.argv[5] if len(sys.argv) > 5 else None
W, H, FPS = 1080, 1920, 30

# --- música (som "Me Quedo" do TikTok, trecho 0:12 → fim) ---
A_START = 12.0
END = 28.54
DUR = END - A_START
DROP = 16.25 - A_START
# cortes (tempo no SOM) – batidas detectadas a 95,7 BPM
CUTS_SOUND = [12.0, 13.26, 14.44, 16.25, 17.6, 18.85, 20.11, 21.36, 22.62, 23.87, 25.12, 26.35, 27.61, END]
CUTS = [c - A_START for c in CUTS_SOUND]
BEATS = [b - A_START for b in (12.0, 12.63, 13.26, 13.86, 14.44, 15.05, 15.65, 16.25, 16.97, 17.6, 18.23, 18.85,
                               19.48, 20.11, 20.74, 21.36, 21.99, 22.62, 23.24, 23.87, 24.5, 25.12, 25.75,
                               26.35, 26.98, 27.61, 28.23)]

# (id do clipe Mixkit, início no clipe, centro do recorte 0..1)
SEQ = [
    (40101, 2.5, 0.50),  # janela do avião
    (28888, 2.0, 0.48),  # relógio no pulso
    (75, 2.0, 0.55),     # conversível na garagem escura (pausa antes do drop)
    (52427, 1.0, 0.21),  # DROP: esportivo vermelho na estrada
    (4045, 2.0, 0.50),   # piscina de luxo
    (18304, 1.0, 0.45),  # maço de dólares
    (4280, 2.0, 0.60),   # iate
    (44070, 1.0, 0.84),  # relógio na caixa
    (42342, 2.0, 0.60),  # cidade à noite
    (41241, 0.5, 0.80),  # jantar com vinho
    (2883, 2.0, 0.55),   # Maldivas / hidroavião
    (51549, 5.0, 0.55),  # champanhe estourando
    (44500, 3.0, 0.70),  # pôr do sol no terraço (fim)
]
assert len(SEQ) == len(CUTS) - 1

LINE1 = "UM DIA VOCÊ VAI ENTENDER"
LINE2 = "POR QUE EU SUMI."
ORANGE = np.array([255, 122, 24], np.float32) / 255
WHITE = np.array([0.97, 0.96, 0.94], np.float32)


def build_background(path):
    k = 0.42
    tint = (1.2, 0.55, 0.16)
    lw = (0.3, 0.59, 0.11)
    m = [[k * t * l + ((1 - k) * 0.85 if i == j else 0) for j, l in enumerate(lw)] for i, t in enumerate(tint)]
    ccm = "colorchannelmixer=" + ":".join(f"{c}{d}={m[i][j]:.3f}" for i, c in enumerate("rgb") for j, d in enumerate("rgb"))
    grade = f"{ccm},curves=all='0/0 0.3/0.2 0.7/0.68 1/0.97',eq=contrast=1.08:saturation=1.1"
    inputs, fc = [], []
    for n, ((cid, ss, cx), a, b) in enumerate(zip(SEQ, CUTS, CUTS[1:])):
        frames = round(b * FPS) - round(a * FPS)
        inputs += ["-ss", str(ss), "-i", f"{CLIPS}/{cid}.mp4"]
        cw = 608
        x = int(min(max(cx * 1920 - cw / 2, 0), 1920 - cw))
        # leve zoom-in contínuo em cada clipe
        z = f"scale=w='1080*(1+0.06*t/{max(b - a, 0.1):.3f})':h=-2:eval=frame,crop=1080:1920"
        fc.append(f"[{n}:v]fps={FPS},crop={cw}:1080:{x}:0,scale=1080:1920:flags=lanczos,{z},unsharp=5:5:0.5,"
                  f"{grade},trim=end_frame={frames},setpts=PTS-STARTPTS,format=yuv420p[v{n}]")
    fc.append("".join(f"[v{n}]" for n in range(len(SEQ))) + f"concat=n={len(SEQ)}:v=1:a=0[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", path], check=True)


class Text:
    def __init__(self, text, font, size, spacing, color, glow=0):
        f = ImageFont.truetype(font, size)
        ws = [f.getlength(c) for c in text]
        pad = 60
        img = Image.new("L", (int(sum(ws) + spacing * (len(text) - 1)) + 2 * pad, size * 2 + 2 * pad))
        d = ImageDraw.Draw(img)
        x = pad
        for c, w in zip(text, ws):
            d.text((x, pad), c, font=f, fill=255)
            x += w + spacing
        img = img.crop(img.getbbox()) if img.getbbox() else img
        img2 = Image.new("L", (img.width + 2 * pad, img.height + 2 * pad))
        img2.paste(img, (pad, pad))
        self.m = np.asarray(img2, np.float32) / 255
        self.shadow = np.asarray(img2.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        self.glow = np.asarray(img2.filter(ImageFilter.GaussianBlur(glow)), np.float32) / 255 if glow else None
        self.color = color

    def draw(self, f, cx, cy, a=1.0):
        h, w = self.m.shape
        x0, y0 = int(cx - w / 2), int(cy - h / 2)
        r = f[y0:y0 + h, x0:x0 + w]
        r *= 1 - 0.75 * np.clip(self.shadow * 1.8, 0, 1)[..., None] * a
        if self.glow is not None:
            r += self.glow[..., None] * self.color * 0.55 * a
        ma = self.m[..., None] * a
        r[:] = r * (1 - ma) + self.color * ma


T1 = Text(LINE1, f"{FONTS}/f3.ttf", 50, 7, WHITE)
T2 = Text(LINE2, f"{FONTS}/f4.ttf", 66, 8, ORANGE, glow=16)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.7 * np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2, 0, 1))[..., None]
yv = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]
SHADE = 1 - 0.35 * np.exp(-((yv + 0.02) / 0.22) ** 2)
del xx, yy, yv
rng = np.random.default_rng(3)
GRAIN = [np.kron(rng.normal(0, 0.016, (H // 2, W // 2)).astype(np.float32), np.ones((2, 2), np.float32))[..., None]
         for _ in range(6)]


def pulse(t):
    past = [t - b for b in BEATS if 0 <= t - b < 0.4 and b >= DROP - 0.01]
    return float(np.exp(-past[-1] * 10)) if past else 0.0


def compose(bg, i):
    t = i / FPS
    f = bg.astype(np.float32) / 255 * SHADE * 0.95 * VIG
    p = pulse(t)
    # flash curto no drop e brilho leve nos cortes
    for c in CUTS[1:-1]:
        if 0 <= t - c < 0.2:
            f += ORANGE * np.exp(-(t - c) * 18) * (0.55 if abs(c - DROP) < 0.01 else 0.12)
    cy = H * 0.5
    T1.draw(f, W / 2, cy - 48)
    T2.draw(f, W / 2, cy + 40, 1.0)
    if p > 0.01:  # pulso de brilho no texto laranja na batida
        T2.draw(f, W / 2, cy + 40, 0.35 * p)
    f += GRAIN[i % len(GRAIN)]
    f *= min(1.0, (DUR - t) / 0.35, 0.35 + t / 0.15)  # fade-out curto; começa quase direto
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


def main():
    bgp = OUT + ".bg.mp4"
    build_background(bgp)
    n = round(DUR * FPS)
    if PREVIEW:
        for s in PREVIEW.split(","):
            i = int(float(s) * FPS)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(i / FPS), "-i", bgp, "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            Image.fromarray(compose(np.frombuffer(raw, np.uint8).reshape(H, W, 3), i)).save(f"{OUT}_{s}.jpg", quality=88)
        return
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", bgp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-ss", str(A_START), "-t", f"{DUR:.3f}", "-i", MUSIC,
                           "-af", f"afade=t=out:st={DUR - 0.3:.3f}:d=0.3",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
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
