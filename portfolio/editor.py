#!/usr/bin/env python3
"""Editor dos vídeos de portfólio: cortes na batida, câmera, cor, tipografia, texto atrás da pessoa e som.

Uso: python3 editor.py PROJETO PASTA_FONTES PASTA_SONS PASTA_LETRAS SAIDA [--comparar] [--quadros N]
--comparar gera o vídeo do site: cru à esquerda, editado à direita, sem som.
--quadros N salva só uma folha com N quadros, para conferir antes de renderizar.
"""
import argparse
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from projetos import PROJETOS

FPS = 24000 / 1001
W, H = 1080, 1920
CY, CH = 440, 1230  # moldura colorida: topo e altura da imagem
cv2.setNumThreads(1)


def suave(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


def expo(x):
    return 1 if x >= 1 else 0 if x <= 0 else 1 - 2 ** (-10 * x)


class Fonte:
    """Lê uma tomada já recortada em 9:16, com folga para o zoom, e interpola câmera lenta."""

    def __init__(self, pasta, src, ini, dur, cx, cartao=False):
        cam = f'{pasta}/{src}.mp4'
        w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                                        'stream=width,height', '-of', 'csv=p=0', cam],
                                       capture_output=True, text=True).stdout.strip().strip(',').split(',')[:2])
        cw = min(w, int(h * (W / CH if cartao else 9 / 16)) // 2 * 2)
        x = int(min(max(cx * w - cw / 2, 0), w - cw))
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ini), '-t', str(dur + .2), '-i', cam, '-vf',
                            f'crop={cw}:{h}:{x}:0,' + (f'scale={W}:{CH}:flags=lanczos,pad={W}:{H}:0:{CY}' if cartao else
                                                       f'scale={W}:{H}:flags=lanczos'), '-f', 'rawvideo', '-pix_fmt',
                            'rgb24', '-'], capture_output=True)
        self.q = np.frombuffer(p.stdout, 'uint8').reshape(-1, H, W, 3)

    def pega(self, t):
        f = min(max(t * FPS, 0), len(self.q) - 1)
        a, r = int(f), f - int(f)
        if r < .08 or a + 1 >= len(self.q):
            return self.q[a]
        return cv2.addWeighted(self.q[a], 1 - r, self.q[a + 1], r, 0)


def cor(im, g):
    x = im.astype(np.float32) / 255
    x = np.clip((x - g['preto']) / (g['branco'] - g['preto']), 0, 1) ** g['gama']
    lum = x @ np.array([.299, .587, .114], np.float32)
    lum = lum[..., None]
    x = lum + (x - lum) * g['sat']
    x *= np.array(g['temp'], np.float32)
    x += (1 - lum) ** 2 * np.array(g['sombra'], np.float32) + lum ** 2 * np.array(g['luz'], np.float32)
    x = np.clip(x, 0, 1)
    c = g['contraste']
    x = x * (1 - c) + x * x * (3 - 2 * x) * c
    p = cv2.resize(x, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    p = cv2.GaussianBlur(np.clip(p - .62, 0, 1), (0, 0), 9)
    x += cv2.resize(p, (W, H)) * g['brilho'] * np.array([1.1, .95, .8], np.float32)
    n = cv2.GaussianBlur(x, (0, 0), 2)
    return np.clip(x + (x - n) * .45, 0, 1)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VINHETA = (1 - .42 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2 * 1.7) * 1.5, 0, 1))[..., None]
BASE = (1 - .38 * np.clip((yy / H - .45) / .55, 0, 1))[..., None]


_m = Image.new('L', (W, H), 0)
ImageDraw.Draw(_m).rounded_rectangle((50, CY + 25, W - 50, CY + CH - 25), 70, fill=255)
MOLDURA = (np.asarray(_m).astype(np.float32) / 255)[..., None]


class Recorte:
    def __init__(self, modelo):
        import mediapipe as mp
        v = mp.tasks.vision
        self.mp = mp
        self.s = v.ImageSegmenter.create_from_options(v.ImageSegmenterOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=modelo), output_confidence_masks=True))

    def pessoa(self, im):
        """im em 0..1, já com cor. Devolve a máscara da pessoa, com a borda ajustada à imagem."""
        u = (np.clip(im ** .7, 0, 1) * 255).astype('uint8')
        r = self.s.segment(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(u)))
        m = 1 - np.squeeze(r.confidence_masks[0].numpy_view())
        s = (W // 2, H // 2)
        m = cv2.resize(m, s).astype(np.float32)
        g = cv2.resize(im, s).mean(2).astype(np.float32)
        k, e = (25, 25), 4e-4
        mg, mm = cv2.boxFilter(g, -1, k), cv2.boxFilter(m, -1, k)
        a = (cv2.boxFilter(g * m, -1, k) - mg * mm) / (cv2.boxFilter(g * g, -1, k) - mg * mg + e)
        b = mm - a * mg
        m = cv2.boxFilter(a, -1, k) * g + cv2.boxFilter(b, -1, k)
        return cv2.resize(np.clip((m - .3) / .4, 0, 1), (W, H))[..., None]


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def desenha_texto(tx, t, letras, comp):
    """Letras sobem de trás de uma linha invisível, uma após a outra, e saem rápido."""
    ini, fim = tx['ini'], tx['fim']
    if not ini <= t < fim:
        return None
    esc = .74 if comp else 1
    tam = int(tx['tam'] * esc)
    ft = ImageFont.truetype(f"{letras}/{tx['fonte']}.ttf", tam)
    esp = tx.get('esp', 0) * tam
    larg = [ft.getlength(c) + esp for c in tx['txt']]
    total = sum(larg) - esp
    x = 290 + tx['x'] * .72 if comp else tx['x']
    limite = W - 50
    x -= {'e': 0, 'm': total / 2, 'd': total}[tx.get('al', 'e')]
    if x + total > limite:
        x = limite - total
    asc, desc = ft.getmetrics()
    alt = asc + desc
    y = tx['y']
    cam = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    faixa = Image.new('RGBA', (W, alt + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(faixa)
    sai = suave((t - (fim - .16)) / .16)
    for i, c in enumerate(tx['txt']):
        k = expo((t - ini - i * tx.get('passo', .022)) / .5)
        if k > 0:
            d.text((x, 10 + (1 - k) * alt * 1.05 - sai * alt * 1.05), c, font=ft, fill=rgb(tx['cor']) + (255,))
        x += larg[i]
    cam.paste(faixa, (0, int(y)))
    if tx.get('linha'):
        k = expo((t - ini - .35) / .6) * (1 - sai)
        x0 = x - sum(larg)
        ImageDraw.Draw(cam).rectangle((x0, y + alt + 14, x0 + total * k, y + alt + 14 + 9), fill=rgb(tx['linha']) + (255,))
    a = np.asarray(cam).astype(np.float32) / 255
    return a[..., :3], a[..., 3:]


def poe(im, txt, mascara=None, sombra=True):
    c, a = txt
    if sombra:
        s = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4)), (0, 0), 9), (W, H))[..., None]
        s = s * .55
        if mascara is not None:
            s = s * (1 - mascara)
        im = im * (1 - s)
    if mascara is not None:
        a = a * (1 - mascara)
    return im * (1 - a) + c * a


def zoom(im, z, dx=0., dy=0., cy=.5):
    m = np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H * cy * (1 - z) + dy]])
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Filme:
    def __init__(self, a):
        self.a, self.p = a, PROJETOS[a.projeto]
        u = self.u = self.p['u']
        self.toma, t = [], 0
        for s in self.p['tomadas']:
            d = s['u'] * u
            v = s.get('vel', 1)
            self.toma.append(dict(s, t0=t, d=d, vel=v))
            t += d
        self.total = t
        self.textos = [dict(x, ini=x['de'] * u, fim=x['ate'] * u) for x in self.p['textos']]
        self.rec = Recorte(f'{a.sons}/seg.tflite') if any(x.get('atras') for x in self.textos) else None
        self.cache = {}

    def fonte(self, i):
        if i not in self.cache:
            for k in [k for k in self.cache if k < i - 1]:
                del self.cache[k]
            s = self.toma[i]
            self.cache[i] = Fonte(self.a.fontes, s['src'], s['ini'], s['d'] * s['vel'] + .3, s['cx'],
                                  bool(s.get('fundo')))
        return self.cache[i]

    def quadro(self, n):
        t = n / FPS
        i = max(k for k, s in enumerate(self.toma) if s['t0'] <= t + 1e-6)
        s = self.toma[i]
        r = t - s['t0']
        cru = self.fonte(i).pega(r * s['vel'])
        z0, z1 = s.get('z', (1.03, 1.1))
        z = z0 + (z1 - z0) * r / s['d']
        dx = 0
        tr = s.get('tr', 'soco')
        if i and tr == 'soco':
            z *= 1 + .09 * (1 - expo(r / .3))
        im = cru
        borra = 0
        if i and tr == 'chicote' and r < .17:
            k = 1 - r / .17
            dx, borra = 420 * k ** 2, int(170 * k)
        prox = self.toma[i + 1] if i + 1 < len(self.toma) else None
        falta = s['d'] - r
        if prox and prox.get('tr') == 'chicote' and falta < .13:
            k = 1 - falta / .13
            dx, borra = -420 * k ** 2, int(170 * k)
        cy = s.get('cy', (CY + CH / 2) / H if s.get('fundo') else .5)
        im = cor(zoom(im, z, dx, 0, cy), {**self.p['cor'], **s.get('cor', {})})
        if borra > 3:
            im = cv2.blur(im, (borra, 1))
        if i and tr == 'clarao':
            k = max(0, 1 - r / .22) ** 2
            im = im + k * np.array([.95, .72, .45], np.float32)
        fundo = s.get('fundo')
        if fundo:
            im = im * MOLDURA + np.array(rgb(fundo), np.float32) / 255 * (1 - MOLDURA)
        else:
            im = im * VINHETA
        ativos = [x for x in self.textos if x['ini'] <= t < x['fim']]
        if not fundo and any(not x.get('atras') for x in ativos):
            im = im * BASE
        masc = None
        for x in sorted(ativos, key=lambda x: not x.get('atras')):
            tx = desenha_texto(x, t, self.a.letras, self.a.comparar)
            if x.get('atras') and masc is None:
                masc = self.rec.pessoa(np.clip(im, 0, 1).astype(np.float32))
            im = poe(im, tx, masc if x.get('atras') else None, not x.get('atras') and not fundo)
        if not self.a.comparar:
            im = poe(im, self.selo(1745 if fundo else 1660), None, False)
        rng = np.random.default_rng(n)
        gr = cv2.resize(rng.normal(0, .02, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
        im = np.clip(im + gr, 0, 1)
        if n < 3 and not self.a.comparar:
            im = im * (.55 + .15 * n)
        return cru, (im * 255).astype('uint8')

    def selo(self, y):
        if not hasattr(self, '_s'):
            c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(c)
            f = ImageFont.truetype(f'{self.a.letras}/m600.ttf', 30)
            t = 'projeto demonstrativo  •  @vitorantonio.edita'
            m = d.textlength(t, font=f) / 2 + 26
            d.rounded_rectangle((W / 2 - m, y - 28, W / 2 + m, y + 28), 14, fill=(11, 10, 16, 190))
            d.text((W / 2, y), t, anchor='mm', font=f, fill=(255, 255, 255, 255))
            x = np.asarray(c).astype(np.float32) / 255
            self._s = x[..., :3], x[..., 3:]
        return self._s

    def som(self, saida):
        tx = 44100

        def le(nome):
            r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{self.a.sons}/{nome}.mp3', '-f', 'f32le', '-ac', '2',
                                '-ar', str(tx), '-'], capture_output=True)
            return np.frombuffer(r.stdout, np.float32).reshape(-1, 2)
        n = int(self.total * tx)
        mix = np.zeros((n, 2), np.float32)
        nome, ini = self.p['musica']
        m = le(nome)[int(ini * tx):][:n]
        m = m / (np.sqrt((m ** 2).mean()) + 1e-6) * .13
        mix[:len(m)] += m
        for e, em, vol, corte, dur in self.p['efeitos']:
            a = le(e)[int(corte * tx):][:int(dur * tx)].copy()
            a = a / (abs(a).max() + 1e-6) * vol
            f = min(len(a), int(.12 * tx))
            a[-f:] *= np.linspace(1, 0, f)[:, None]
            p = max(0, int(em * self.u * tx))
            a = a[:n - p]
            mix[p:p + len(a)] += a
        f = int(.45 * tx)
        mix[-f:] *= np.linspace(1, 0, f)[:, None]
        mix = np.tanh(mix * 1.1)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(tx), '-i', '-', '-af',
                        'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', '44100', saida], input=mix.tobytes(), check=True)


def main():
    p = argparse.ArgumentParser()
    for x in ('projeto', 'fontes', 'sons', 'letras', 'saida'):
        p.add_argument(x)
    p.add_argument('--comparar', action='store_true')
    p.add_argument('--quadros', type=int, default=0)
    a = p.parse_args()
    f = Filme(a)
    n = int(round(f.total * FPS))
    if a.quadros:
        l, col = 216, 10
        s = Image.new('RGB', (l * col, 384 * math.ceil(a.quadros / col)))
        for k in range(a.quadros):
            q = f.quadro(int((k + .5) * n / a.quadros))[1]
            s.paste(Image.fromarray(q).resize((l, 384), Image.LANCZOS), (k % col * l, k // col * 384))
        s.save(a.saida)
        return
    w, h = (1440, 1280) if a.comparar else (W, H)
    ent = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24000/1001', '-i', '-']
    if a.comparar:
        extra = ['-crf', '27', '-an']
    else:
        som = a.saida + '.wav'
        f.som(som)
        ent += ['-i', som]
        extra = ['-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    o = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', *ent, '-c:v', 'libx264', '-preset', 'medium', '-threads', '2',
                          '-pix_fmt', 'yuv420p', *extra, '-movflags', '+faststart', a.saida], stdin=subprocess.PIPE)
    for k in range(n):
        cru, ed = f.quadro(k)
        if a.comparar:
            ed = np.hstack([cv2.resize(x, (720, 1280), interpolation=cv2.INTER_AREA) for x in (cru, ed)])
        o.stdin.write(ed.tobytes())
    o.stdin.close()
    o.wait()
    if not a.comparar:
        os.remove(a.saida + '.wav')
    print(a.saida, round(f.total, 1), 's')


main()
