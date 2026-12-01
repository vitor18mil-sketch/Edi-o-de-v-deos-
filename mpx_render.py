#!/usr/bin/env python3
"""Gera um vídeo vertical (1080x1920) no estilo do perfil mpx.club:
fundo preto, partículas douradas, tipografia dourada sincronizada com a batida.

Uso: python3 mpx_render.py <musica.wav> <saida.mp4> <pasta_fontes>
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MUSIC, OUT, FONTS = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1080, 1920, 30
A_START = 10.0                      # trecho da música (s)
BEAT = 60 / 143.55                  # duração de uma batida
DROP = 13.51 - A_START              # drop dentro do vídeo (~4.25s)
DUR = DROP + 18 * BEAT + 0.05        # versão curta: termina na batida
N = int(DUR * FPS)

SERIF = f"{FONTS}/f1.ttf"           # Cinzel Bold
SANS_L = f"{FONTS}/f2.ttf"          # Montserrat Light
SANS_B = f"{FONTS}/f3.ttf"          # Montserrat SemiBold
SANS_X = f"{FONTS}/f4.ttf"          # Montserrat ExtraBold

# tema laranja e preto (nomes GOLD_* mantidos por compatibilidade)
GOLD_TOP = np.array([255, 196, 120], np.float32) / 255
GOLD_MID = np.array([255, 120, 20], np.float32) / 255
GOLD_BOT = np.array([200, 62, 0], np.float32) / 255
BG_VIDEO = os.environ.get("BG")  # vídeo de fundo já montado (1080x1920)
WHITE = np.array([0.96, 0.95, 0.92], np.float32)
rng = np.random.default_rng(7)


def ease_out(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


def b(n):
    """tempo (s) da n-ésima batida a partir do drop"""
    return DROP + n * BEAT


# ---------- camadas de texto pré-renderizadas ----------
class TextLayer:
    def __init__(self, text, font, size, gold=True, spacing=0, glow=18):
        f = ImageFont.truetype(font, size)
        # mede com espaçamento entre letras
        widths = [f.getlength(c) for c in text]
        tw = int(sum(widths) + spacing * (len(text) - 1)) + 4
        asc, desc = f.getmetrics()
        pad = glow * 3
        img = Image.new("L", (tw + 2 * pad, asc + desc + 2 * pad), 0)
        d = ImageDraw.Draw(img)
        x = pad
        for c, w in zip(text, widths):
            d.text((x, pad), c, font=f, fill=255)
            x += w + spacing
        bbox = img.getbbox()
        bx0, by0, bx1, by1 = bbox
        bx0, by0 = max(0, bx0 - pad), max(0, by0 - pad)
        bx1, by1 = min(img.width, bx1 + pad), min(img.height, by1 + pad)
        img = img.crop((bx0, by0, bx1, by1))
        self.mask = np.asarray(img, np.float32) / 255
        self.glow = np.asarray(img.filter(ImageFilter.GaussianBlur(glow)), np.float32) / 255 if glow else None
        h = self.mask.shape[0]
        if gold:
            t = np.linspace(0, 1, h)[:, None]
            col = np.where(t < 0.5,
                           GOLD_TOP + (GOLD_MID - GOLD_TOP) * (t / 0.5),
                           GOLD_MID + (GOLD_BOT - GOLD_MID) * ((t - 0.5) / 0.5))
            self.color = np.repeat(col[:, None, :], self.mask.shape[1], axis=1).astype(np.float32)
        else:
            self.color = np.broadcast_to(WHITE, self.mask.shape + (3,)).astype(np.float32)
        self.img_mask = img

    def draw(self, frame, cx, cy, alpha=1.0, scale=1.0, glow_amt=0.55, sweep=None):
        if alpha <= 0.003:
            return
        m, g, c = self.mask, self.glow, self.color
        if abs(scale - 1) > 0.004:
            nw = max(1, int(m.shape[1] * scale))
            nh = max(1, int(m.shape[0] * scale))
            m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((nw, nh), Image.BILINEAR), np.float32) / 255
            if g is not None:
                g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((nw, nh), Image.BILINEAR), np.float32) / 255
            c = np.asarray(Image.fromarray((c * 255).astype(np.uint8)).resize((nw, nh), Image.BILINEAR), np.float32) / 255
        h, w = m.shape
        x0, y0 = int(cx - w / 2), int(cy - h / 2)
        fx0, fy0 = max(0, x0), max(0, y0)
        fx1, fy1 = min(W, x0 + w), min(H, y0 + h)
        if fx1 <= fx0 or fy1 <= fy0:
            return
        sl = (slice(fy0 - y0, fy1 - y0), slice(fx0 - x0, fx1 - x0))
        region = frame[fy0:fy1, fx0:fx1]
        a = m[sl][..., None] * alpha
        col = c[sl]
        if sweep is not None:  # brilho que atravessa a palavra
            xs = np.arange(fx0 - x0, fx1 - x0)[None, :] / w
            ys = np.arange(fy0 - y0, fy1 - y0)[:, None] / h
            band = np.exp(-((xs + ys * 0.35 - sweep) ** 2) / 0.004)
            col = col + band[..., None] * 0.9
        if g is not None and BG_VIDEO:  # sombra escura para ler sobre vídeo claro
            region *= 1 - 0.6 * np.clip(g[sl][..., None] * 1.6, 0, 1) * alpha
        if g is not None and glow_amt > 0:
            region += g[sl][..., None] * GOLD_MID * glow_amt * alpha * (0.6 if BG_VIDEO else 1)
        region[:] = region * (1 - a) + np.minimum(col, 1.6) * a


# ---------- fundo: partículas douradas (bokeh) ----------
def make_sprite(r):
    s = int(r * 4)
    yy, xx = np.mgrid[-s:s + 1, -s:s + 1]
    d = np.sqrt(xx ** 2 + yy ** 2) / r
    core = np.clip(1.15 - d, 0, 1) ** 1.4
    halo = np.exp(-(d ** 2) / 3.0) * 0.35
    return (core + halo).astype(np.float32)


SPRITES = {r: make_sprite(r) for r in (2, 3, 5, 8, 13, 20)}
P = 90
p_r = rng.choice(list(SPRITES), P, p=[.3, .25, .18, .12, .09, .06])
p_x = rng.uniform(0, W, P)
p_y = rng.uniform(0, H, P)
p_vy = -rng.uniform(8, 45, P) * (1 + p_r / 10)
p_vx = rng.uniform(-6, 6, P)
p_ph = rng.uniform(0, 6.28, P)
p_br = rng.uniform(0.15, 0.6, P)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGNETTE = (1 - 0.75 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1))[..., None]
GLOW_C = np.exp(-(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - H * 0.48) / (H * 0.30)) ** 2))[..., None]
BASE = np.array([0.018, 0.014, 0.010], np.float32)
GRAIN = [rng.normal(0, 0.018, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
GRAIN = [np.kron(g, np.ones((2, 2), np.float32))[..., None] for g in GRAIN]
del xx, yy


_bg_proc = None
_bg_last = None


def bg_frame(i):
    """lê o quadro i do vídeo de fundo (leitura sequencial; preview usa -ss)"""
    global _bg_proc, _bg_last
    if PREVIEW:
        out = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(i / FPS), "-i", BG_VIDEO, "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    else:
        if _bg_proc is None:
            _bg_proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", BG_VIDEO, "-f", "rawvideo",
                                         "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        out = _bg_proc.stdout.read(W * H * 3)
    if len(out) == W * H * 3:
        _bg_last = np.frombuffer(out, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    return _bg_last if _bg_last is not None else np.zeros((H, W, 3), np.float32)


# escurece o centro (onde fica o texto) mais que as bordas
yy2 = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]
TEXT_SHADE = (1 - 0.45 * np.exp(-((yy2 + 0.06) / 0.28) ** 2)).astype(np.float32)
del yy2


def background(t, energy, i=0):
    f = np.empty((H, W, 3), np.float32)
    f[:] = BASE
    if BG_VIDEO:
        v = bg_frame(i)
        f = v * TEXT_SHADE * (0.62 + 0.12 * energy)
        f += GLOW_C * np.array([0.10, 0.04, 0.0], np.float32) * (0.4 + 0.8 * energy)
        return f
    f += GLOW_C * np.array([0.11, 0.075, 0.03], np.float32) * (0.55 + 0.9 * energy)
    for i in range(P):
        r = p_r[i]
        x = (p_x[i] + p_vx[i] * t) % W
        y = (p_y[i] + p_vy[i] * t) % H
        tw = 0.6 + 0.4 * np.sin(t * 2.1 + p_ph[i])
        spr = SPRITES[r]
        s = spr.shape[0] // 2
        x0, y0 = int(x) - s, int(y) - s
        fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + 2 * s + 1), min(H, y0 + 2 * s + 1)
        if fx1 <= fx0 or fy1 <= fy0:
            continue
        piece = spr[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0][..., None]
        f[fy0:fy1, fx0:fx1] += piece * GOLD_MID * p_br[i] * tw * (0.7 + 0.6 * energy)
    return f


# ---------- roteiro ----------
L = {
    "hook1": TextLayer("Ninguém viu o processo.", SANS_L, 66, gold=False, glow=0),
    "hook2": TextLayer("Todos vão ver o resultado.", SANS_B, 68, gold=True, glow=10),
    "META": TextLayer("META", SERIF, 200, spacing=16, glow=26),
    "PLANO": TextLayer("PLANO", SERIF, 175, spacing=12, glow=26),
    "EXEC": TextLayer("EXECUÇÃO", SERIF, 122, spacing=8, glow=26),
    "p1a": TextLayer("NÃO É SORTE.", SANS_X, 96, gold=False, spacing=6, glow=0),
    "p1b": TextLayer("É FOCO E DISCIPLINA.", SANS_X, 70, gold=True, spacing=4, glow=14),
    "p2a": TextLayer("QUEM FAZ ACONTECER", SANS_X, 78, gold=False, spacing=4, glow=0),
    "p2b": TextLayer("NÃO EXPLICA.", SERIF, 120, spacing=6, glow=20),
    "p3a": TextLayer("LUXO É", SANS_L, 92, gold=False, spacing=14, glow=0),
    "p3b": TextLayer("CONSEQUÊNCIA.", SERIF, 112, spacing=6, glow=22),
    "o1": TextLayer("•  META  •  PLANO  •  EXECUÇÃO  •", SANS_B, 40, gold=True, spacing=3, glow=8),
    "o2": TextLayer("mpx.club", SERIF, 120, spacing=6, glow=24),
    "n1": TextLayer("01", SANS_L, 38, gold=False, spacing=10, glow=0),
    "n2": TextLayer("02", SANS_L, 38, gold=False, spacing=10, glow=0),
    "n3": TextLayer("03", SANS_L, 38, gold=False, spacing=10, glow=0),
}
DIAMOND = TextLayer("◆", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 70, glow=18)

# segmentos (início, fim) em segundos
T_META = (b(0), b(4))
T_PLANO = (b(4), b(8))
T_EXEC = (b(8), b(12))
T_P1 = T_P2 = T_P3 = (DUR + 1, DUR + 1)  # frases removidas na versão curta
T_OUT = (b(12), DUR)
BEATS = [b(i) for i in range(-12, 50)]
CUTS = [T_META[0], T_PLANO[0], T_EXEC[0], T_OUT[0]]


def env(t, s, e, fin=0.18, fout=0.14):
    """envelope de opacidade dentro de um segmento"""
    return float(min(ease_out((t - s) / fin), 1 - ease_out((t - (e - fout)) / fout)) if s <= t < e else 0)


def beat_pulse(t):
    """1 logo na batida, decai rápido"""
    past = [t - x for x in BEATS if 0 <= t - x < 0.4]
    return float(np.exp(-past[-1] * 9)) if past else 0.0


def since(t, s):
    return t - s


def render(i):
    t = i / FPS
    after = t >= DROP
    pulse = beat_pulse(t) if after else beat_pulse(t) * 0.25
    energy = (0.55 if after else 0.15) + 0.45 * pulse
    f = background(t, energy, i)
    cx, cy = W / 2, H * 0.47

    # --- hook (antes do drop) ---
    if t < DROP:
        a1 = env(t, 0.1, DROP - 0.05, 0.5, 0.25)
        L["hook1"].draw(f, cx, cy - 60 + 30 * (1 - ease_out((t - 0.1) / 0.7)), a1 * 0.9)
        a2 = env(t, 1.5, DROP - 0.05, 0.5, 0.25)
        L["hook2"].draw(f, cx, cy + 50 + 30 * (1 - ease_out((t - 1.5) / 0.7)), a2,
                        sweep=((t - 2.0) / 1.2) * 1.6 - 0.2)
        # linha dourada que cresce até o drop
        k = ease_out((t - 0.1) / (DROP - 0.1))
        hw = int(260 * k)
        if hw > 0:
            f[int(cy + 125):int(cy + 128), int(cx - hw):int(cx + hw)] += GOLD_MID * 0.9

    # --- META / PLANO / EXECUÇÃO (punch no drop) ---
    for key, num, (s, e) in (("META", "n1", T_META), ("PLANO", "n2", T_PLANO), ("EXEC", "n3", T_EXEC)):
        if s <= t < e:
            d = since(t, s)
            sc = 1.35 - 0.35 * ease_out(d / 0.22) + 0.04 * pulse
            L[key].draw(f, cx, cy, env(t, s, e, 0.06, 0.1), sc, glow_amt=0.7 + 0.5 * pulse,
                        sweep=(d / (e - s)) * 1.8 - 0.3)
            L[num].draw(f, cx, cy + 190, env(t, s, e, 0.2, 0.1) * 0.6)

    # --- frases ---
    for (ka, kb, (s, e)) in (("p1a", "p1b", T_P1), ("p2a", "p2b", T_P2), ("p3a", "p3b", T_P3)):
        if s <= t < e:
            d = since(t, s)
            aa = env(t, s, e, 0.15, 0.15)
            L[ka].draw(f, cx, cy - 90 - 40 * (1 - ease_out(d / 0.35)), aa, 1 + 0.02 * pulse)
            s2 = s + 4 * BEAT
            if t >= s2:
                d2 = t - s2
                L[kb].draw(f, cx, cy + 60, env(t, s2, e, 0.08, 0.15),
                           1.25 - 0.25 * ease_out(d2 / 0.2) + 0.03 * pulse,
                           glow_amt=0.6 + 0.4 * pulse, sweep=(d2 / (e - s2)) * 1.8 - 0.3)

    # --- encerramento ---
    s, e = T_OUT
    if t >= s:
        d = since(t, s)
        a = ease_out(d / 0.3) * (1 - ease_out((t - (DUR - 0.6)) / 0.6))
        DIAMOND.draw(f, cx, cy - 170, a, 1 + 0.08 * pulse, glow_amt=0.9)
        L["o2"].draw(f, cx, cy, a, 1.15 - 0.15 * ease_out(d / 0.3), sweep=(d / 1.2) * 1.6 - 0.2)
        L["o1"].draw(f, cx, cy + 130, a * ease_out((d - 0.2) / 0.4))

    # --- flash nos cortes ---
    for c in CUTS:
        if 0 <= t - c < 0.25:
            fl = np.exp(-(t - c) * 16) * (0.85 if c == DROP else 0.35)
            f += np.array([1.0, 0.62, 0.25], np.float32) * fl

    # --- zoom leve do quadro inteiro + tremida no drop ---
    f *= VIGNETTE
    f += GRAIN[i % len(GRAIN)]
    if after:
        z = 1 + 0.025 * pulse
        if z > 1.002:
            img = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
            nw, nh = int(W * z), int(H * z)
            img = img.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
            f = np.asarray(img, np.float32) / 255
        if 0 <= t - DROP < 0.35:  # aberração cromática curta no drop
            sh = int(14 * np.exp(-(t - DROP) * 10))
            if sh:
                f = f.copy()
                f[..., 0] = np.roll(f[..., 0], sh, axis=1)
                f[..., 2] = np.roll(f[..., 2], -sh, axis=1)
    # fade in / fade out
    f *= min(1.0, t / 0.3, (DUR - t) / 0.5)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


def main():
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-ss", str(A_START), "-t", str(DUR), "-i", MUSIC,
        "-af", f"afade=t=in:d=0.25,afade=t=out:st={DUR - 1.2}:d=1.2,loudnorm=I=-14:TP=-1.0:LRA=11",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "256k", "-ar", "44100", "-shortest", OUT,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(render(i).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N}", flush=True)
    p.stdin.close()
    p.wait()
    print("ok", OUT)


PREVIEW = len(sys.argv) > 4

if __name__ == "__main__":
    if len(sys.argv) > 4:  # modo preview: salva quadros específicos
        for s in sys.argv[4].split(","):
            Image.fromarray(render(int(float(s) * FPS))).save(f"{OUT}_{s}.jpg", quality=88)
    else:
        main()
