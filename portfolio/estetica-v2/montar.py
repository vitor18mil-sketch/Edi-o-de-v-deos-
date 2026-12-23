#!/usr/bin/env python3
"""Estética automotiva v2: comercial de 22,6 s, 1080x1920, 30 fps. Pulso da trilha a cada 72 quadros, a partir do 12.
Uso: python3 montar.py clipes modelo_rvm.onnx [nomes de planos]   /   ... quadros 40,120,... (testes em PNG)"""
import subprocess, sys, os
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); W, H, N = 1080, 1920, 678; X0 = 84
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
      ("marca", 588, 678, None, 0, 0, None, None)]
# textos: começo, fim, largura máxima, altura da linha, frase (fonte do nicho: Archivo Expanded, lembra emblema de carro)
TX = [(26, 84, 850, 1240, "Tem carro limpo."), (450, 480, 700, 1240, "Cada curva."), (486, 516, 780, 1240, "Cada reflexo."),
      (524, 578, 860, 1262, "Seu trabalho merece"), (534, 578, 661, 1352, "aparecer assim.")]
cl = lambda x: min(1., max(0., x)); sai = lambda t: 1 - (1 - cl(t)) ** 4; sua = lambda t: cl(t) ** 2 * (3 - 2 * cl(t))
FT = {}
def fonte(w, t): return FT.setdefault((w, t), ImageFont.truetype(f"{AQ}/assets/{w}.ttf", t))
def palavra(s, t, w="frase", esp=-.012):
    """Máscara de uma palavra, com espaçamento entre letras ajustado."""
    f = fonte(w, t); x = 0; pos = []
    for i, c in enumerate(s): pos.append(x); x += (f.getlength(s[i:i + 2]) - f.getlength(s[i + 1:i + 2])) + t * esp
    m = Image.new("L", (int(x) + 80, int(t * 1.6) + 80)); d = ImageDraw.Draw(m)
    for c, p in zip(s, pos): d.text((40 + p, 40 + t), c, font=f, fill=255, anchor="ls")
    return np.asarray(m, np.float32) / 255, x
def cabe(s, larg, w="frase", esp=-.012):
    return int(100 * larg / sum(palavra(p, 100, w, esp)[1] + 26 for p in s.split()))
def cola(im, m, x, y, a, cor=(1, 1, 1)):
    M = np.float32([[1, 0, x], [0, 1, y]]); q = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR) * a
    return im * (1 - q[..., None]) + q[..., None] * np.float32(cor[::-1])
def texto(im, f):
    for a, b, lg, y, s in TX:
        if not a <= f < b: continue
        t = cabe(s, lg)
        x = X0; fim = 1 - sua((f - b + 7) / 7) if b in (578,) else 1
        for i, p in enumerate(s.split()):
            m, w = palavra(p, t); k = sai((f - a - i * 4) / 16)
            if k > 0:
                r = (1 - k) * 9; mm = cv2.GaussianBlur(m, (0, 0), r) if r > .4 else m
                sb = cv2.GaussianBlur(m, (0, 0), 16); im = cola(im, sb, x - 40, y - 40 - t + 4, .45 * k * fim, (.02, .01, .04))
                im = cola(im, mm, x - 40, y - 40 - t + (1 - k) * 22, k * fim, (.97, .965, .975))
            x += w + t * .26
    if f < 582:
        m, _ = palavra("Demonstração de técnica", 25, "m600", .02); im = cola(im, m, X0 - 40, 254 - 66, .62)
    return im
def curva(im):
    """Cor única: preto profundo, frios puxados para o violeta da marca, pele e esponja quentes, brilho suave."""
    im = np.clip(im, 0, None) ** .80 * 1.40; L = im @ np.float32([.114, .587, .299])
    n = np.where(L > .6, .6 + (1 - np.exp(-(L - .6) / .42)) * .40, L); n = n * .5 + .5 * n * n * (3 - 2 * n); n = np.maximum(n - .008, 0)
    im = np.clip(im * (n / np.maximum(L, 1e-3))[..., None], 0, 1); l, a, b = cv2.split(cv2.cvtColor(im.astype(np.float32), cv2.COLOR_BGR2LAB))
    frio = np.clip((3 - b) / 9, 0, 1) * np.clip((8 - a) / 8, 0, 1); som = np.exp(-((l - 26) / 24) ** 2); pele = np.clip((b - 6) / 12, 0, 1) * np.clip((40 - b) / 12, 0, 1)
    a = a + frio * (2.5 + 7.2 * som + .28 * np.clip(-b, 0, 30)) + pele * 4.5 + np.clip((l - 55) / 25, 0, 1) * np.clip((4 - a) / 8, 0, 1) * 2.2; b = b - frio * (1.5 + 6.6 * som) + pele * 3
    q = 1.2 * (1 - .25 * np.clip((a - 20) / 30, 0, 1)); im = cv2.cvtColor(cv2.merge([l, a * q, b * q]).astype(np.float32), cv2.COLOR_LAB2BGR)
    p = cv2.resize(np.maximum(im - .70, 0), (270, 480), interpolation=cv2.INTER_AREA)
    return im + cv2.resize(cv2.GaussianBlur(p, (0, 0), 7) * .30 + cv2.GaussianBlur(p, (0, 0), 26) * np.float32([.40, .30, .33]), (W, H))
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
def png(n):
    l = cv2.imread(f"{AQ}/assets/{n}", -1).astype(np.float32) / 255; l[..., :3] *= l[..., 3:]; return l
def poe(l, larg, cx, cy):
    """Arquivo da marca centralizado, sem distorcer."""
    e = larg / l.shape[1]; l = cv2.GaussianBlur(l, (0, 0), .42 / e) if e < .8 else l
    return cv2.warpAffine(l, np.float32([[e, 0, cx - larg / 2], [0, e, cy - l.shape[0] * e / 2]]), (W, H), flags=cv2.INTER_LINEAR)
def caixa(al):
    y, x = np.where(al > .5); return x.min(), x.max(), y.min(), y.max()
def marca(f):
    """Assinatura: o triângulo acende como farol, a luz percorre o VA, o símbolo encaixa e o nome sai de trás dele."""
    t = f - 588; im = np.zeros((H, W, 3), np.float32) + np.float32([.063, .039, .043]) * .8; ROXO = np.float32([1., .212, .478])
    sb = png("simbolo-transparente.png"); lg = png("logo-com-nome-fundo-escuro.png"); al = lg[..., 3].max(0) > .5
    vao = next(i for i in range(int(np.argmax(al)) + 60, len(al)) if not al[i:i + 12].any())     # espaço entre símbolo e nome
    sx0, sx1, sy0, sy1 = caixa(lg[:, :vao, 3]); bx0, bx1, by0, by1 = caixa(sb[..., 3])
    G = poe(sb, 4700 + 70 * t / 90, 900 - t * .7, 940)[..., 3]; lz = np.exp(-(((xx + (yy - 900) * .577 - (-500 + t * 34)) / 330) ** 2))   # VA gigante no fundo, só insinuado
    im = im + (G * (.062 + .085 * lz) * sua(t / 14))[..., None] * ROXO
    im = im + np.exp(-(((xx - 540) / 560) ** 2 + ((yy - 860) / 330) ** 2))[..., None] * ROXO * .13 * sua((t - 4) / 24)
    LG = 830; e = LG / lg.shape[1]; k = sua((t - 24) / 16); Lb = (sx1 - sx0) * e                    # posição final do símbolo dentro do logo
    fx, fy = 540 - LG / 2 + (sx0 + sx1) / 2 * e, 830 + ((sy0 + sy1) / 2 - lg.shape[0] / 2) * e
    lb = 540 + (Lb - 540) * k; es = lb / (bx1 - bx0); px, py = 540 + (fx - 540) * k, 850 + (fy - 850) * k
    q = poe(sb, es * sb.shape[1], px - ((bx0 + bx1) / 2 - sb.shape[1] / 2) * es, py - ((by0 + by1) / 2 - sb.shape[0] / 2) * es)
    am = np.clip((q[..., 2] - q[..., 0]) * 3, 0, 1); d = xx + (yy - 850) * .577
    liga = {0: .5, 1: .9, 2: .2, 3: .1, 4: .7}.get(t, 1.); fr = 150 + (t - 5) * 62; rev = np.clip((fr - d) / 130, 0, 1) if t < 24 else 1.
    m = am * liga + (1 - am) * rev; borda = np.exp(-((d - fr + 60) / 70) ** 2) * (t > 5) * q[..., 3] * (1 - am)
    im = im * (1 - (q[..., 3] * m)[..., None]) + q[..., :3] * m[..., None] + (borda * .75)[..., None]
    br = cv2.resize(q[..., :3] * m[..., None] + borda[..., None] * .8, (270, 480), interpolation=cv2.INTER_AREA); fo = 1 + 1.6 * np.exp(-max(0, t - 4) / 7)
    im = im + cv2.resize(cv2.GaussianBlur(br, (0, 0), 9) * .22 * fo + cv2.GaussianBlur(br, (0, 0), 34) * .42 * fo, (W, H)) * (1 - .45 * k)
    if t > 39:                                                # nome do próprio arquivo do logo, revelado da esquerda para a direita
        nm = lg.copy(); nm[:, :vao] = 0; j = sai((t - 40) / 18); x0 = 540 - LG / 2 + vao * e; w = poe(nm, LG, 540 - (1 - j) * 46, 830)
        w = w * np.clip((x0 + (W - x0) * j * 1.15 - xx) / 90, 0, 1)[..., None] * np.clip((xx - x0 + 4) / 8, 0, 1)[..., None]; im = im * (1 - w[..., 3:]) + w[..., :3]
    p, w = palavra("@vitorantonio.edita", 40, "m600", .004); j = sai((t - 44) / 16); im = cola(im, p, 540 - w / 2 - 40, 1010 - 80 + (1 - j) * 16, j * .95, (.961, .961, .941))
    j = sai((t - 50) / 16)
    if j > 0:                                                 # regra da marca: texto branco em caixa roxa
        p, w = palavra("Orçamento na DM", 42, "m800", .002); y = 1118 + (1 - j) * 18; dx, dy = np.abs(xx - 540) - (w / 2 + 46 - 20), np.abs(yy - y) - (48 - 20)
        r = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) - 20; im = im + np.exp(-np.maximum(r, 0) / 46)[..., None] * ROXO * .12 * j; c = (np.clip(.5 - r, 0, 1) * j)[..., None]
        im = im * (1 - c) + ROXO * c; im = cola(im, p, 540 - w / 2 - 40, y + 15 - 82, j, (.961, .961, .941))
    return im
def plano(arg):
    p, so = arg; nome, a, b, c, t0, alt, j0, j1 = p; n = b - a; sf = f"{AQ}/saida/{nome}"
    if so is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-threads", "2", "-crf", "9", "-pix_fmt", "yuv444p", sf + ".mkv"], stdin=subprocess.PIPE)
    rng = np.random.default_rng(a)
    if nome == "homem":
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = 2; R = ort.InferenceSession(RVM, o); r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; ac = np.zeros(2); ant = None
        tc = cabe("CUIDADO", 930); cuid, wc = palavra("CUIDADO", tc); cs, _ = palavra("E tem carro", 66)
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
                    z = cv2.warpAffine(m, np.float32([[1, 0, 585 - wc / 2 - 40 + ac[0]], [0, 1, 655 - 40 - tc + ac[1] + (1 - k) * 30]]), (W, H)) * k
                    k2 = sai((f - 88) / 16); z = np.maximum(z, cv2.warpAffine(cs, np.float32([[1, 0, 585 - wc / 2 - 32 + ac[0]], [0, 1, 486 - 106 + ac[1] + (1 - k2) * 20]]), (W, H)) * k2) * (1 - al)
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
