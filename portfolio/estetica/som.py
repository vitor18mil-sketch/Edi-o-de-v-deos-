#!/usr/bin/env python3
"""Trilha da estética, 120 BPM. Uso: python3 som.py pasta_sons saida.wav
Freesound CC0: bateria 484643, grave 484623, spray 774636, bolhas 683100, brilho 878614, woosh 683096,
quick 683101, riser 685256, impact 177242, pop 202230, click 881018, rip 535361, cam 431588, swish 59995."""
import subprocess, sys, wave
import numpy as np
D, OUT = sys.argv[1:3]; SR, DUR = 48000, 18.5
mix = np.zeros((int(SR * DUR), 2), np.float32)


def le(n, apara=True):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/{n}.mp3", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.float32).reshape(-1, 2).copy(); a /= np.abs(a).max() + 1e-9
    return a[int(np.argmax(np.abs(a).max(1) > .02)):] if apara else a


def poe(n, t, vol, pico=False, corta=None, pan=0, fim=.05):
    a = le(n)
    if corta: a = a[:int(corta * SR)].copy()
    k = min(int(fim * SR), len(a)); a[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t * SR) - (int(np.argmax(np.abs(a).max(1))) if pico else 0)
    if i < 0: a, i = a[-i:], 0
    a = a[:len(mix) - i]; mix[i:i + len(a)] += a * vol * [1 - max(pan, 0), 1 + min(pan, 0)]


for k in range(3): poe("bateria", k * 8, .34, corta=8.0, fim=.01); poe("grave", k * 8, .30, corta=8.0, fim=.01)
q = np.arange(len(mix)) / SR
mix *= np.interp(q, [2.45, 2.55, 3.0, 3.05, 7.3, 7.32, 7.48, 7.5, 15.3, 15.5, 17.6, 18.5], [1, .25, .25, 1, 1, .1, .1, 1, 1, .6, .6, 0])[:, None]
poe("impact", 0, .55, corta=2, fim=1); poe("brilho", .85, .26); poe("click", .73, .1); poe("click", .97, .1); poe("pop", 1.2, .25)
poe("spray", 2.4, .42, corta=1.5, fim=.5); poe("bolhas", 3.2, .3); poe("pop", 4.0, .28); poe("spray", 4.5, .36, corta=1.1, fim=.4)
poe("woosh", 5.55, .4, True); poe("brilho", 6.2, .14); poe("riser", 7.5, .3, True); poe("impact", 7.5, .5, corta=1.8, fim=1); poe("quick", 7.5, .5, True)
for i in range(9): poe("pop", (236 + i * 2) / 30, .11, pan=.6 if i % 2 else -.6)
poe("brilho", 8.73, .26)
for k in range(4): poe("cam", 10.5 + k * .5, .4); poe("swish", 10.5 + k * .5, .2, True)
poe("rip", 12.5, .5, True); poe("woosh", 13.0, .3, True); poe("swish", 13.9, .3, True); poe("brilho", 14.36, .28)
for i in range(11): poe("click", (381 + i * 1.4 + (24 if i > 4 else 0)) / 30, .11)
poe("quick", 15.5, .6, True); poe("impact", 15.6, .55, corta=2.6, fim=1.8); poe("pop", 16.4, .32)
mix = np.tanh(mix * 1.1)
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype("<i2").tobytes())
