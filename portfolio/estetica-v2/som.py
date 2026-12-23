#!/usr/bin/env python3
"""Som da v2. Uso: python3 som.py pasta saida.wav. Freesound, todos CC0:
pulso 529136, pulso2 529137, luz 486536, boom 268084, riser 715353, w10 648729, w15 649445, sub 856174, esponja 517160, hat 679538,
botas 770085, jato 532823, spray 852533, vidro 272477, pano 269760, mov 391551, gotas 696438, caverna 553080."""
import subprocess, sys, wave
import numpy as np
D, OUT = sys.argv[1:3]; SR = 48000; N = 678; mus = np.zeros((N * SR // 30, 2), np.float32); fx = mus.copy(); q = np.arange(len(mus)) / SR * 30
def le(n, ini=0, dur=None):
    a = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini)] + (["-t", str(dur)] if dur else []) + ["-i", f"{D}/{n}.mp3", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(a, np.float32).reshape(-1, 2).copy(); return a / (np.abs(a).max() + 1e-9)
def poe(b, n, f, v, ini=0, dur=None, ent=.004, fim=.08, pico=False, pan=0, corte=None):
    """Coloca o som no quadro f; pico=True alinha o ponto mais forte com o quadro."""
    a = le(n, ini, dur)
    if corte:                                               # filtro simples: tira graves de sons de textura
        F = np.fft.rfft(a, axis=0); w = np.fft.rfftfreq(len(a), 1 / SR); F *= (1 / (1 + (corte / np.maximum(w, 1)) ** 4))[:, None]; a = np.fft.irfft(F, len(a), axis=0).astype(np.float32); a /= np.abs(a).max() + 1e-9
    k = max(1, int(ent * SR)); a[:k] *= np.linspace(0, 1, k)[:, None]; k = min(len(a), int(fim * SR)); a[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
    i = int(f / 30 * SR) - (int(np.abs(a).max(1).argmax()) if pico else 0)
    if i < 0: a = a[-i:]; i = 0
    a = a[:len(b) - i]; b[i:i + len(a)] += a * v * [1 - max(pan, 0), 1 + min(pan, 0)]
for k in range(3): poe(mus, "pulso", 12 + 288 * k, .50, fim=.02)
for k in range(2): poe(mus, "pulso2", 228 + 288 * k, .34, ent=.3, fim=.02)
poe(mus, "hat", 264, .20, dur=8.4)
mus *= np.interp(q, [0, 186, 194, 226, 228, 516, 522, 572, 580, 588, 625, 658], [1, 1, .22, .10, 1.1, 1.1, .8, .8, .12, 1, .8, 0])[:, None]
poe(fx, "caverna", 0, .10, dur=20.5, ent=.05, fim=1)
poe(fx, "luz", 12, .50, ini=.06); poe(fx, "luz", 16, .75, ini=.06); poe(fx, "boom", 16, .50, dur=3, fim=1.5)
poe(fx, "mov", 88, .22, pico=True); poe(fx, "w15", 104, .16, pico=True)
for i, f in enumerate((158, 176)): poe(fx, "botas", f, .26, ini=1.0 + i * .75, dur=.6, fim=.2)
poe(fx, "riser", 228, .42, pico=True, fim=1.2); poe(fx, "boom", 228, .60, dur=3, fim=1.5); poe(fx, "w10", 240, .30, pico=True, pan=-.3)
poe(fx, "jato", 228, .34, dur=2.4, ent=.02, fim=.2, corte=250); poe(fx, "spray", 226, .30, ini=2, dur=2.7, ent=.05, fim=.3, corte=300)
poe(fx, "spray", 300, .10, ini=6, dur=1.2, ent=.1, fim=.4, corte=500)
for f, i, v in ((302, 5.2, .22), (336, 3.6, .34), (354, 5.3, .34), (372, 5.9, .34)): poe(fx, "esponja", f, v, ini=i, dur=.7, fim=.25, corte=200)
for f, i in ((338, .9), (356, 3.2), (374, 5.4)): poe(fx, "vidro", f, .10, ini=i, dur=.5, ent=.03, fim=.25)
poe(fx, "mov", 399, .34, pico=True); poe(fx, "w10", 408, .16, pico=True)
for f, i in ((410, 1), (446, 5), (482, 9.5)): poe(fx, "pano", f, .24, ini=i, dur=1.1, ent=.05, fim=.3, corte=250)
for f in (444, 480): poe(fx, "mov", f, .22, pico=True)
poe(fx, "w15", 516, .30, pico=True, fim=1); poe(fx, "sub", 512, .20, dur=2.2, fim=.6)
poe(fx, "luz", 578, .70, ini=.06); poe(fx, "boom", 588, .50, dur=2.4, fim=1.6); poe(fx, "luz", 588, .45, ini=.06); poe(fx, "w10", 600, .22, pico=True); poe(fx, "mov", 620, .22, pico=True); poe(fx, "gotas", 606, .12, ini=.8, dur=1.7, fim=.5)
def alta(a, c):
    F = np.fft.rfft(a, axis=0); w = np.fft.rfftfreq(len(a), 1 / SR); return np.fft.irfft(F * (1 / (1 + (c / np.maximum(w, 1)) ** 4))[:, None], len(a), axis=0).astype(np.float32)
# celular não toca grave: harmônicos do pulso e sons das ações em primeiro plano
m = np.tanh(mus * .62 + alta(np.tanh(mus * 3.2), 170) * .34 + fx * .55 + alta(fx, 220) * 1.75); m[-SR // 4:] *= np.linspace(1, 0, SR // 4)[:, None]
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32000).astype("<i2").tobytes())
