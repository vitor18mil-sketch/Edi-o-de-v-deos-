#!/usr/bin/env python3
"""Extrai e recorta os quadros. Uso: python3 preparar.py pasta_clipes pasta_modelos assets carro|video
q/NNN.jpg = quadro inteiro 1080x1920; r/NNN.png = recorte com transparência (carro ou pessoa)."""
import sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np, onnxruntime as ort
C, M, A, PARTE = sys.argv[1:5]
SO = sys.argv[5:]                       # opcional: só estes clipes
FPS = 30
# início, fim (quadros do vídeo final), clipe, segundo inicial, velocidade, centro x (0-1), escurecer
CENAS = [(90, 150, "esp", 3.0, 1.6, .5, .92), (150, 225, "det", 2.0, .95, .5, .95), (225, 315, "pol", 3.9, 1, .5, .66),
         (315, 330, "esponja", 7.0, 1.3, .5, 1.05), (330, 345, "vap", 8.0, 1, .5, .9), (345, 360, "pre", 1.2, 1.5, .82, 1.1),
         (360, 375, "vap", 3.75, 1, .5, .9)]


def quadros(clipe, tempos):
    cap = cv2.VideoCapture(f"{C}/{clipe}.mp4"); fps = cap.get(cv2.CAP_PROP_FPS)
    ids = [round(t * fps) for t in tempos]; n = 0; f = None
    for k, i in enumerate(ids):
        while n <= i:
            ok = cap.grab(); n += 1
            if not ok: break
            if n > i: f = cap.retrieve()[1]
        yield k, f


def cor(f, e):
    f = f.astype(np.float32) / 255
    y = f @ np.array([.11, .59, .3], np.float32)
    g = f[..., 1] - np.maximum(f[..., 0], f[..., 2])                       # verde do cenário perde força
    k = np.clip(g * 5, 0, .8)[..., None]
    f = f * (1 - k) + y[..., None] * k
    f = np.clip(f * e, 0, 1); f = f * f * (3 - 2 * f) * .45 + f * .55
    s = (1 - np.clip(y * 2.2, 0, 1))[..., None]
    f += s * np.array([.045, .008, .022], np.float32)                      # sombra puxando para o roxo
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def vertical(f, cx):
    h, w = f.shape[:2]; l = min(w, round(h * 9 / 16)); x = int(np.clip(cx * w - l / 2, 0, w - l))
    return cv2.resize(f[:, x:x + l], (1080, 1920), interpolation=cv2.INTER_LANCZOS4)


ex = ThreadPoolExecutor(3)
if PARTE == "video":
    o = ort.SessionOptions(); o.intra_op_num_threads = 3
    for a, b, clipe, t0, v, cx, e in [c for c in CENAS if not SO or c[2] in SO]:
        r = [np.zeros((1, 1, 1, 1), np.float32)] * 4
        s = ort.InferenceSession(f"{M}/rvm_mobilenetv3_fp32.onnx", o) if clipe in ("det", "pol") else None
        for k, f in quadros(clipe, [t0 + i / FPS * v for i in range(b - a)]):
            q = vertical(f, cx); g = cor(q, e)
            ex.submit(cv2.imwrite, f"{A}/q/{a+k:03d}.jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 94])
            if s:
                x = (q[:, :, ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
                _, p, *r = s.run(None, dict(src=x, r1i=r[0], r2i=r[1], r3i=r[2], r4i=r[3], downsample_ratio=np.array([.3], np.float32)))
                al = np.clip((p[0, 0] - .12) / .8, 0, 1)
                ex.submit(cv2.imwrite, f"{A}/r/{a+k:03d}.png", np.dstack([g, (al * 255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 2])
else:                                                                     # carro preto: a borda é a linha do teto
    o = ort.SessionOptions(); o.intra_op_num_threads = 4
    s = ort.InferenceSession(f"{M}/isnet.onnx", o); n = s.get_inputs()[0].name
    N, T0 = 92, 8.0; F, L = [], []
    for k, f in quadros("pre", [T0 + i / FPS for i in range(N)]):
        F.append(f.copy())
        if k % 3 == 0 or k == N - 1:
            x = (cv2.resize(f, (1024, 1024))[:, :, ::-1].astype(np.float32) / 255 - .5).transpose(2, 0, 1)[None]
            p = s.run(None, {n: x})[0][0, 0]; m = cv2.resize((p - p.min()) / (p.max() - p.min()), (1280, 720))
            y = np.argmax(m > .5, axis=0).astype(np.float32); y[m.max(0) <= .5] = np.nan
            L.append((k, y[250:960]))
    X = np.arange(250, 960); ks = np.array([k for k, _ in L]); P = []
    for _, y in L:
        ok = np.isfinite(y); c = np.polyfit(X[ok] / 1000, y[ok], 5)
        for _ in range(4):
            e = np.abs(np.polyval(c, X / 1000) - y); w = ok & (e < 5)
            if w.sum() > 200: c = np.polyfit(X[w] / 1000, y[w], 5)
        P.append(np.polyval(c, X / 1000))
    P = np.array(P); print("erro mediano da curva (px):", round(float(np.nanmedian(np.abs(P - np.array([y for _, y in L])))), 2))
    for k in range(N):
        y = np.array([np.interp(k, ks, P[:, i]) for i in range(len(X))])
        f = cor(F[k][:, 250:960], 1.12); f = cv2.resize(f, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
        yy = cv2.resize(y[None].astype(np.float32), (f.shape[1], 1))[0] * 2
        al = np.clip((np.arange(f.shape[0])[:, None] - yy[None] - 1.5) / 2.5, 0, 1)
        ex.submit(cv2.imwrite, f"{A}/r/{k:03d}.png", np.dstack([f, (al * 255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 2])
ex.shutdown(); print("ok", PARTE)
