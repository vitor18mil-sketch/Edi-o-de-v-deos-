#!/usr/bin/env python3
"""Trilha do teste: batida de 90 BPM + efeitos nos cortes. Uso: python3 som.py pasta_sons saida.wav

Sons CC0 do Freesound (nome do arquivo: id): beat9 345267, woosh 683096, quick 683101, swish 59995,
riser 685256, impact 177242, pop 202230, click 881018, scan 547258, rip 535361, scribble 211247.
"""
import subprocess, sys, wave
import numpy as np
D, OUT = sys.argv[1:3]
SR, DUR = 48000, 12
mix = np.zeros((SR * DUR, 2), np.float32)


def le(n):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/{n}.mp3", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.float32).reshape(-1, 2).copy()
    a /= np.abs(a).max() + 1e-9
    i = int(np.argmax(np.abs(a).max(1) > .02))
    return a[i:]


def poe(n, t, vol, pico=False, corta=None, pan=0, fim=.05):
    """pico=True: o ponto mais forte do som cai em t; senão o som começa em t"""
    a = le(n)
    if corta: a = a[:int(corta * SR)].copy()
    k = min(int(fim * SR), len(a)); a[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t * SR) - (int(np.argmax(np.abs(a).max(1))) if pico else 0)
    if i < 0: a, i = a[-i:], 0
    a = a[:len(mix) - i]
    mix[i:i + len(a)] += a * vol * [1 - max(pan, 0), 1 + min(pan, 0)]


for k in range(3): poe("beat9", k * 16 / 3, .34, corta=5.36)
q = np.arange(len(mix)) / SR                      # a batida some na assinatura
mix *= np.interp(q, [9.2, 9.6, 11.3, 12], [1, .55, .55, 0])[:, None]
poe("impact", 0, .55, corta=2.2, fim=1.2); poe("woosh", .45, .35, True); poe("swish", 1.5, .16, True, pan=.5)
poe("quick", 8 / 3, .6, True)
poe("scan", 2.85, .16, corta=.6); poe("pop", 3.52, .4)
for f, *_ in [(84,), (93,), (100,)]: poe("click", f / 30, .12)
poe("riser", 14 / 3, .3, True); poe("impact", 14 / 3, .6, corta=2, fim=1.2); poe("woosh", 14 / 3, .35, True)
for i in range(12): poe("pop", (142 + i * 1.7) / 30, .13, pan=(-.6 if i % 2 else .6))
poe("rip", 22 / 3, .55, True); poe("scribble", 7.6, .3)
for i in range(11): poe("click", (226 + i * 1.7) / 30, .13)
poe("quick", 28 / 3, .6, True); poe("impact", 28 / 3 + .1, .6, corta=2.6, fim=1.8); poe("pop", 10.22, .35)
mix = np.tanh(mix * 1.1)
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix, -1, 1) * 32000).astype("<i2").tobytes())
