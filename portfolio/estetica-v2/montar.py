#!/usr/bin/env python3
"""Estética automotiva v2: comercial de 22 s, 1080x1920, 30 fps. Pulso da trilha a cada 72 quadros, a partir do 12.
Uso: python3 montar.py clipes modelo_rvm.onnx [nomes de planos]   /   ... quadros 40,120,... (testes em PNG)"""
import subprocess, sys, os
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); W, H, N = 1080, 1920, 660; X0 = 84
CL, RVM = sys.argv[1:3]; cv2.setNumThreads(1)
# nome, começo, fim, clipe, segundo inicial, altura de leitura, janela inicial e final (centro x, centro y, largura) em fração do clipe
PL = [("farol", 0, 84, 6872070, 1.0, 2160, (.735, .50, .314), (.728, .505, .290)),
      ("homem", 84, 156, 6872466, 10.4, 2560, (.5, .5, .97), (.5, .49, .90)),
      ("anda", 156, 192, 6872476, 24.9, 2560, (.5, .5, .98), (.5, .5, .93)),
      ("jato", 192, 264, 6872073, .50, 2160, (.625, .5, .314), (.31, .5, .314)),
      ("porsche", 264, 300, 6872072, 8.0, 2560, (.46, .53, .88), (.45, .54, .82)),
      ("pincel", 300, 336, 6872065, 7.2, 2160, (.56, .5, .316), (.58, .5, .300)),
      ("esponja", 336, 354, 6872477, .1, 2560, (.5, .52, .92), (.5, .52, .88)),
      ("vidro", 354, 372, 6872068, 16.2, 2160, (.62, .5, .316), (.60, .5, .305)),
      ("esponja2", 372, 390, 6872477, 16.3, 2560, (.5, .52, .84), (.5, .52, .88)),
      ("braco", 390, 408, 6872068, 1.75, 2160, (.52, .5, .310), (.50, .5, .310)),
      ("seca", 408, 444, 6872066, 5.85, 2160, (.57, .5, .310), (.56, .5, .300)),
      ("capo", 444, 480, 6872093, 1.45, 2160, (.52, .5, .316), (.49, .5, .305)),
      ("coluna", 480, 516, 6872071, 3.3, 2560, (.5, .5, .97), (.5, .49, .91)),
      ("frente", 516, 588, 6872070, 5.0, 2160, (.5, .5, .57), (.5, .5, .53)),
      ("marca", 588, 660, None, 0, 0, None, None)]
TX = [(26, 84, 104, 1230, "Tem carro limpo."),
      (450, 480, 118, 1230, "Cada curva."), (486, 516, 118, 1230, "Cada reflexo."),
      (524, 578, 84, 1262, "Seu trabalho merece"), (534, 578, 84, 1362, "aparecer assim.")]
cl = lambda x: min(1., max(0., x)); sai = lambda t: 1 - (1 - cl(t)) ** 4; sua = lambda t: cl(t) ** 2 * (3 - 2 * cl(t))
FT = {}
def fonte(w, t): return FT.setdefault((w, t), ImageFont.truetype(f"{AQ}/assets/it{w}.ttf", t))
def palavra(s, t, w=600, esp=-.022):
    """Máscara de uma palavra, com espaçamento entre letras ajustado."""
    f = fonte(w, t); x = 0; pos = []
    for i, c in enumerate(s): pos.append(x); x += (f.getlength(s[i:i + 2]) - f.getlength(s[i + 1:i + 2])) + t * esp
    m = Image.new("L", (int(x) + 80, int(t * 1.6) + 80)); d = ImageDraw.Draw(m)
    for c, p in zip(s, pos): d.text((40 + p, 40 + t), c, font=f, fill=255, anchor="ls")
    return np.asarray(m, np.float32) / 255, x
def cola(im, m, x, y, a, cor=(1, 1, 1)):
    M = np.float32([[1, 0, x], [0, 1, y]]); q = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR) * a
    return im * (1 - q[..., None]) + q[..., None] * np.float32(cor[::-1])
def texto(im, f):
    for a, b, t, y, s in TX:
        if not a <= f < b: continue
        x = X0; fim = 1 - sua((f - b + 7) / 7) if b in (578,) else 1
        for i, p in enumerate(s.split()):
            m, w = palavra(p, t); k = sai((f - a - i * 4) / 16)
            if k > 0:
                r = (1 - k) * 9; mm = cv2.GaussianBlur(m, (0, 0), r) if r > .4 else m
                sb = cv2.GaussianBlur(m, (0, 0), 16); im = cola(im, sb, x - 40, y - 40 - t + 4, .45 * k * fim, (.02, .01, .04))
                im = cola(im, mm, x - 40, y - 40 - t + (1 - k) * 22, k * fim, (.97, .965, .975))
            x += w + t * .235
    if f < 582:
        m, _ = palavra("Demonstração de técnica", 26, 500, .012); im = cola(im, m, X0 - 40, 254 - 66, .62)
    return im
def curva(im):
    """Um só tratamento para todos os planos: abre o meio-tom, sombra levemente violeta, luz neutra e brilho suave."""
    im = np.clip(im, 0, None) ** .80; im = im * 1.16; im = im / (1 + np.maximum(im - .72, 0) * .75)
    im = np.clip(im, 0, 1); im = im * .72 + im * im * (3 - 2 * im) * .28
    L = im @ np.float32([.114, .587, .299]); s = (1 - L)[..., None] ** 3
    im = L[..., None] + (im - L[..., None]) * 1.06; im = im + s * np.float32([.020, .002, .010])
    p = cv2.resize(np.maximum(im - .66, 0), (270, 480), interpolation=cv2.INTER_AREA)
    return im + cv2.resize(cv2.GaussianBlur(p, (0, 0), 7) * .32 + cv2.GaussianBlur(p, (0, 0), 26) * .38, (W, H))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIN = (1 - .30 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .48) ** 2 * 1.2) * 1.5, 0, 1))[..., None]
BASE = (1 - .42 * np.clip((yy - 1000) / 500, 0, 1))[..., None]
def le(c, t0, n, alt):
    q = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f"{CL}/{c}.mp4"], capture_output=True, text=True).stdout.strip().split(",")
    h = alt; w = round(int(q[0]) * h / int(q[1]) / 2) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-ss", str(t0), "-i", f"{CL}/{c}.mp4", "-frames:v", str(n), "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
def luz(f):
    """Quanto o farol está aceso."""
    if f < 12: return 0
    if f < 84: return {12: .75, 13: .9, 14: .25, 15: .12, 16: .7}.get(f, 1)
    return 1 if f < 578 else {578: .55, 579: .16, 580: .3}.get(f, 0)
def marca(f):
    t = f - 588; im = np.zeros((H, W, 3), np.float32) + np.float32([.063, .039, .043])
    g = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 880) / 420) ** 2))[..., None]; im += g * np.float32([.20, .042, .096]) * sua(t / 30)
    l = cv2.imread(f"{AQ}/assets/logo-com-nome-fundo-escuro.png", -1).astype(np.float32) / 255; w = 780 * (1 + .02 * t / 72); h = w * l.shape[0] / l.shape[1]
    k = sai(t / 22); l[..., :3] *= l[..., 3:]; e = w / l.shape[1]
    l = cv2.GaussianBlur(l, (0, 0), max(.45 / e, (1 - k) * 26)); q = cv2.warpAffine(l, np.float32([[e, 0, 540 - w / 2], [0, e, 850 - h / 2]]), (W, H), flags=cv2.INTER_LINEAR)
    im = im * (1 - q[..., 3:] * k) + q[..., :3] * k
    for s, a, y, tm, wt, o in (("@vitorantonio.edita", 14, 1010, 42, 500, .92), ("Orçamento na DM", 22, 1078, 42, 600, 1)):
        m, w = palavra(s, tm, wt, 0); k = sai((t - a) / 16); im = cola(im, m, 540 - w / 2 - 40, y - 40 - tm + (1 - k) * 16, k * o, (.96, .96, .94) if wt == 500 else (.70, .57, 1.))
    return im
def plano(arg):
    p, so = arg; nome, a, b, c, t0, alt, j0, j1 = p; n = b - a; sf = f"{AQ}/saida/{nome}"
    if so is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-threads", "2", "-crf", "9", "-pix_fmt", "yuv444p", sf + ".mkv"], stdin=subprocess.PIPE)
    rng = np.random.default_rng(a)
    if nome == "homem":
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = 2; R = ort.InferenceSession(RVM, o); r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; ac = np.zeros(2); ant = None
        cuid, wc = palavra("cuidado", 262); cs, _ = palavra("E tem carro", 84)
    fr = le(c, t0, n, alt) if c else (None for _ in range(n)); ult = None
    for i in range(n):
        q = next(fr, ult); ult = q; f = a + i
        if so is not None and f > max(so): break
        faz = so is None or f in so
        if not faz and nome != "homem": continue
        if c:
            t = i / max(1, n - 1); k = sua((f - 229) / 26) if nome == "jato" else t
            x, y, w = (j0[z] + (j1[z] - j0[z]) * k for z in range(3)); hh, ww = q.shape[:2]; e = W / (w * ww); M = np.float32([[e, 0, 540 - x * ww * e], [0, e, 960 - y * hh * e]])
            g = cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_AREA if e < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
            if nome == "jato" and 231 < f < 253:           # borrão de movimento da câmera
                v = abs(sua((f - 228.5) / 26) - sua((f - 229.5) / 26)) * .315 * ww * e * .5; z = int(v) | 1
                if z > 2: g = cv2.blur(g, (z, 1))
            im = g.astype(np.float32) / 255; im = im + (im - cv2.GaussianBlur(im, (0, 0), 1.6)) * .55
            if nome == "homem":
                s = np.ascontiguousarray(g[..., ::-1]).astype(np.float32).transpose(2, 0, 1)[None] / 255
                _, al, *r = R.run(None, dict(src=s, r1i=r[0], r2i=r[1], r3i=r[2], r4i=r[3], downsample_ratio=np.float32([.35])))
                cz = cv2.resize(cv2.cvtColor(g[:640], cv2.COLOR_BGR2GRAY), (540, 320)).astype(np.float32)
                if ant is not None: d, _ = cv2.phaseCorrelate(ant, cz, cv2.createHanningWindow((540, 320), cv2.CV_32F)); ac += np.clip(np.array(d) * 2, -12, 12)
                ant = cz
                if not faz: continue
            if nome in ("farol", "frente"):
                l = luz(f); lu = cv2.GaussianBlur(im.max(2), (0, 0), 2)[..., None]; fora = im * .24 / (lu + .24) * np.float32([1.05, .96, .98]); im = fora + (im - fora) * l
                if nome == "farol" and 16 <= f < 40: im = im * (1 + .5 * np.exp(-(f - 16) / 6))
            im = curva(im)
            if nome == "homem":
                k = sai((f - 102) / 22); al = al[0, 0]
                if f > 88:
                    fundo = cv2.GaussianBlur(im, (0, 0), 5); m = cv2.GaussianBlur(cuid, (0, 0), max(.6, (1 - k) * 16))
                    z = cv2.warpAffine(m, np.float32([[1, 0, 592 - wc / 2 - 40 + ac[0]], [0, 1, 672 - 302 + ac[1] + (1 - k) * 30]]), (W, H)) * k
                    k2 = sai((f - 88) / 16); z = np.maximum(z, cv2.warpAffine(cs, np.float32([[1, 0, 592 - wc / 2 - 32 + ac[0]], [0, 1, 440 - 124 + ac[1] + (1 - k2) * 20]]), (W, H)) * k2) * (1 - al)
                    L = np.clip(fundo.mean(2, keepdims=True), 0, 1); cor = np.float32([.99, .95, .96]) * (.80 + .35 * L)
                    im = im * (1 - z[..., None] * .96) + cor * z[..., None] * .96
            if nome == "frente":                            # carro inteiro: as bordas do clipe somem no preto
                hq = hh * e; y0 = 960 - y * hh * e; m = np.clip((yy - y0 - 10) / 260, 0, 1) * np.clip((y0 + hq - 10 - yy) / 300, 0, 1); m = m * m * (3 - 2 * m)
                im = im * m[..., None] + np.float32([.020, .010, .013]) * (1 - m[..., None])
            im = im * VIN * BASE
        else: im = marca(f)
        im = texto(im, f)
        im = im + cv2.resize(rng.normal(0, .017, (H // 2 * 1, W // 2)).astype(np.float32), (W, H))[..., None] * (1 if c else .4)
        g = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
        if so is None: enc.stdin.write(g.tobytes())
        else: cv2.imwrite(f"{AQ}/saida/t_{f:03d}.png", g)
    if so is None: enc.stdin.close(); enc.wait()
    return nome
if __name__ == "__main__":
    ar = sys.argv[3:]; so = [int(v) for v in ar[1].split(",")] if ar[:1] == ["quadros"] else None
    ps = [p for p in PL if (any(p[1] <= f < p[2] for f in so) if so else not ar or p[0] in ar)]
    ps.sort(key=lambda p: -(p[2] - p[1]) - (100 if p[0] == "homem" else 0))
    with Pool(4) as po:
        for r in po.imap_unordered(plano, [(p, [f for f in so if p[1] <= f < p[2]] if so else None) for p in ps], 1): print(r, end=" ", flush=True)
    open(f"{AQ}/saida/l.txt", "w").writelines(f"file '{p[0]}.mkv'\n" for p in PL)
