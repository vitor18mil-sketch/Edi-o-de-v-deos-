#!/usr/bin/env python3
"""Recorta a pessoa do fundo verde e rastreia rosto e contorno.

Uso: python3 preparar.py clipe.mp4 face_landmarker.task pasta_assets
Gera assets/p/NNN.png (1300x1080, com transparência) e assets/dados.json.
Para gravação com fundo real, troque a função `alfa` por um recorte automático (RobustVideoMatting).
"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np, mediapipe as mp

CLIPE, MODELO, SAIDA = sys.argv[1:4]
FPS, X0, LARG = 30, 335, 1300
# (início no vídeo final, fim, início no clipe)
TRECHOS = [(0, 80, 4.4), (80, 140, 8.6), (140, 220, 11.9), (220, 280, 0.6)]


def alfa(f):
    f = f.astype(np.float32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    a = 1 - np.clip((g - np.maximum(r, b) - 14) / 80, 0, 1)
    a = np.clip((a - .12) / .8, 0, 1)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), .8)
    f[..., 1] = np.minimum(g, np.maximum(r, b))       # tira o verde refletido
    return np.dstack([np.clip(f, 0, 255), a * 255]).astype(np.uint8)


cap = cv2.VideoCapture(CLIPE)
fps = cap.get(cv2.CAP_PROP_FPS)
want = {}
for a, b, src in TRECHOS:
    for i in range(a, b):
        want.setdefault(round((src + (i - a) / FPS) * fps), []).append(i)
o = mp.tasks.vision.FaceLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODELO), num_faces=1)
det = mp.tasks.vision.FaceLandmarker.create_from_options(o)
rosto, contorno = {}, {}


def grava(i, f):
    im = alfa(f)
    cv2.imwrite(f"{SAIDA}/p/{i:03d}.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    if i >= 220:
        m = cv2.dilate((im[..., 3] > 128).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        m = cv2.GaussianBlur(m * 255, (0, 0), 9)
        cs, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)[:, 0]
        c = c[c[:, 1] < 1076]
        k = int(np.argmax(np.abs(np.diff(c, axis=0, append=c[:1])).sum(1)))   # começa na base
        contorno[i] = np.roll(c, -k - 1, axis=0)[::9].tolist()


with ThreadPoolExecutor(4) as ex:
    n = 0
    while n <= max(want):
        ok = cap.grab()
        if not ok:
            break
        if n in want:
            f = cap.retrieve()[1][:, X0:X0 + LARG].copy()
            for i in want[n]:
                if 80 <= i < 145:
                    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
                    if r.face_landmarks:
                        rosto[i] = [[round(p.x * LARG, 1), round(p.y * 1080, 1)] for p in r.face_landmarks[0]]
                ex.submit(grava, i, f)
        n += 1
json.dump({"rosto": rosto, "contorno": contorno}, open(f"{SAIDA}/dados.json", "w"))
print("quadros", sum(map(len, want.values())), "rostos", len(rosto), "contornos", len(contorno))
