#!/usr/bin/env python3
"""Motor dos comerciais de portfólio da VA (1080x1920, 30 fps). Cada peça é um arquivo peca.py com os planos, textos, cor e som.
Uso: python3 motor.py ../oficina clipes modelo_rvm.onnx sons [planos a,b] [quadros 10,20] [fechar]"""
import subprocess, sys, os, wave, importlib.util
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; X0 = 84; cv2.setNumThreads(1)
PASTA, CL, RVM, SONS = [os.path.abspath(a) for a in sys.argv[1:5]]; SAI = PASTA + "/saida"
_s = importlib.util.spec_from_file_location("peca", PASTA + "/peca.py"); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
FIM = P.MARCA + 90; PL = P.PLANOS + [dict(nome="marca", a=P.MARCA, b=FIM)]
cl = lambda x: min(1., max(0., x)); sai = lambda t: 1 - (1 - cl(t)) ** 4; sua = lambda t: cl(t) ** 2 * (3 - 2 * cl(t))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); FT = {}
def fonte(w, t): return FT.setdefault((w, t), ImageFont.truetype(f"{AQ}/assets/{w}.ttf", t))
def palavra(s, t, w, esp=0):
    """Máscara do texto e largura. A linha de base fica em (40, 40 + 1,2 t)."""
    f = fonte(w, t); x = 0; pos = []
    for i in range(len(s)): pos.append(x); x += f.getlength(s[i:i + 2]) - f.getlength(s[i + 1:i + 2]) + t * esp
    m = Image.new("L", (int(x) + 80 + t // 3, int(t * 1.7) + 80)); d = ImageDraw.Draw(m)
    for c, p in zip(s, pos): d.text((40 + p, 40 + 1.2 * t), c, font=f, fill=255, anchor="ls")
    return np.asarray(m, np.float32) / 255, x
def poe_txt(m, t, x, y): return cv2.warpAffine(m, np.float32([[1, 0, x - 40], [0, 1, y - 40 - 1.2 * t]]), (W, H), flags=cv2.INTER_LINEAR)
def mistura(im, q, cor): return im * (1 - q[..., None]) + q[..., None] * np.float32(cor[::-1])
def texto(im, f):
    for a, b, t, y, s in P.TEXTOS:
        if not a <= f < b: continue
        x = X0; esp = getattr(P, "ESPACO", 0); ls = fonte(P.FONTE, t).getlength(" ") * .95
        for i, p in enumerate(s.split()):
            m, w = palavra(p, t, P.FONTE, esp); k = sai((f - a - i * P.PASSO) / P.ENTRADA)
            if k > 0:
                r = (1 - k) * 9; im = mistura(im, poe_txt(cv2.GaussianBlur(m, (0, 0), 18), t, x, y + 4) * .55 * k, (.02, .01, .03))
                im = mistura(im, poe_txt(cv2.GaussianBlur(m, (0, 0), r) if r > .4 else m, t, x, y + (1 - k) * 22) * k, P.COR_TEXTO)
            x += w + ls
    if f < P.MARCA:
        m, _ = palavra("Demonstração de técnica", 25, "m600", .02); im = mistura(im, poe_txt(cv2.GaussianBlur(m, (0, 0), 7), 25, X0, 254) * .5, (0, 0, 0)); im = mistura(im, poe_txt(m, 25, X0, 254) * .72, (1, 1, 1))
    return im
def cor(im, g, exp=1.):
    """g: exposicao, gama, contraste, verde (quanto tira), quente, violeta, saturacao, brilho."""
    im = np.clip(im, 0, None) ** g["gama"] * g["exposicao"] * exp; L = im @ np.float32([.114, .587, .299])
    n = np.where(L > .6, .6 + (1 - np.exp(-(L - .6) / .42)) * .40, L); c = g["contraste"]; n = n * (1 - c) + c * n * n * (3 - 2 * n); n = np.maximum(n - .006, 0)
    im = np.clip(im * (n / np.maximum(L, 1e-3))[..., None], 0, 1); l, a, b = cv2.split(cv2.cvtColor(im.astype(np.float32), cv2.COLOR_BGR2LAB))
    som = np.exp(-((l - 24) / 24) ** 2); neutro = np.exp(-(a * a + b * b) / 500); a = np.where(a < 0, a * (1 - g["verde"]), a)
    a = a + neutro * (g["verde"] * 1.5 + g["violeta"] * 7 * som + g["quente"] * .5); b = b + neutro * (g["quente"] * 7 * np.clip(l / 60, .25, 1) - g["violeta"] * 8 * som)
    q = g["saturacao"]; im = cv2.cvtColor(cv2.merge([l, a * q, b * q]).astype(np.float32), cv2.COLOR_LAB2BGR)
    p = cv2.resize(np.maximum(im - .72, 0), (270, 480), interpolation=cv2.INTER_AREA)
    return im + cv2.resize(cv2.GaussianBlur(p, (0, 0), 7) * .30 + cv2.GaussianBlur(p, (0, 0), 26) * .34, (W, H)) * g["brilho"]
VIN = (1 - .30 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .48) ** 2 * 1.2) * 1.5, 0, 1))[..., None]
def tam(c):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f"{CL}/{c}.mp4"], capture_output=True, text=True).stdout.strip().split(","); return int(r[0]), int(r[1])
def le(c, t0, n, w, h):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-ss", str(t0), "-i", f"{CL}/{c}.mp4", "-frames:v", str(n), "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: return
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
def png(n):
    l = cv2.imread(f"{AQ}/assets/{n}", -1).astype(np.float32) / 255; l[..., :3] *= l[..., 3:]; return l
def arq(l, larg, cx, cy):
    e = larg / l.shape[1]; l = cv2.GaussianBlur(l, (0, 0), .42 / e) if e < .8 else l
    return cv2.warpAffine(l, np.float32([[e, 0, cx - larg / 2], [0, e, cy - l.shape[0] * e / 2]]), (W, H), flags=cv2.INTER_LINEAR)
def caixa(al):
    y, x = np.where(al > .5); return x.min(), x.max(), y.min(), y.max()
def marca(t):
    """Assinatura VA, igual em todas as peças: triângulo acende, luz percorre o VA, símbolo encaixa, nome, @ e caixa roxa."""
    im = np.zeros((H, W, 3), np.float32) + np.float32([.063, .039, .043]) * .8; ROXO = np.float32([1., .212, .478]); BR = (.961, .961, .941)
    sb = png("simbolo-transparente.png"); lg = png("logo-com-nome-fundo-escuro.png"); al = lg[..., 3].max(0) > .5
    vao = next(i for i in range(int(np.argmax(al)) + 60, len(al)) if not al[i:i + 12].any())
    sx0, sx1, sy0, sy1 = caixa(lg[:, :vao, 3]); bx0, bx1, by0, by1 = caixa(sb[..., 3])
    G = arq(sb, 4700 + 70 * t / 90, 900 - t * .7, 940)[..., 3]; lz = np.exp(-(((xx + (yy - 900) * .577 - (-500 + t * 34)) / 330) ** 2))
    im = im + (G * (.062 + .085 * lz) * sua(t / 14))[..., None] * ROXO + np.exp(-(((xx - 540) / 560) ** 2 + ((yy - 860) / 330) ** 2))[..., None] * ROXO * .13 * sua((t - 4) / 24)
    LG = 830; e = LG / lg.shape[1]; k = sua((t - 24) / 16); fx, fy = 540 - LG / 2 + (sx0 + sx1) / 2 * e, 830 + ((sy0 + sy1) / 2 - lg.shape[0] / 2) * e
    es = (540 + ((sx1 - sx0) * e - 540) * k) / (bx1 - bx0); px, py = 540 + (fx - 540) * k, 850 + (fy - 850) * k
    q = arq(sb, es * sb.shape[1], px - ((bx0 + bx1) / 2 - sb.shape[1] / 2) * es, py - ((by0 + by1) / 2 - sb.shape[0] / 2) * es)
    am = np.clip((q[..., 2] - q[..., 0]) * 3, 0, 1); d = xx + (yy - 850) * .577; fr = 150 + (t - 5) * 62
    m = am * {0: .5, 1: .9, 2: .2, 3: .1, 4: .7}.get(t, 1.) + (1 - am) * (np.clip((fr - d) / 130, 0, 1) if t < 24 else 1.); bo = np.exp(-((d - fr + 60) / 70) ** 2) * (t > 5) * q[..., 3] * (1 - am)
    im = im * (1 - (q[..., 3] * m)[..., None]) + q[..., :3] * m[..., None] + (bo * .75)[..., None]
    br = cv2.resize(q[..., :3] * m[..., None] + bo[..., None] * .8, (270, 480), interpolation=cv2.INTER_AREA); fo = 1 + 1.6 * np.exp(-max(0, t - 4) / 7)
    im = im + cv2.resize(cv2.GaussianBlur(br, (0, 0), 9) * .22 * fo + cv2.GaussianBlur(br, (0, 0), 34) * .42 * fo, (W, H)) * (1 - .45 * k)
    if t > 39:
        nm = lg.copy(); nm[:, :vao] = 0; j = sai((t - 40) / 18); x0 = 540 - LG / 2 + vao * e; w = arq(nm, LG, 540 - (1 - j) * 46, 830)
        w = w * np.clip((x0 + (W - x0) * j * 1.15 - xx) / 90, 0, 1)[..., None] * np.clip((xx - x0 + 4) / 8, 0, 1)[..., None]; im = im * (1 - w[..., 3:]) + w[..., :3]
    p, w = palavra("@vitorantonio.edita", 40, "m600", .004); j = sai((t - 44) / 16); im = mistura(im, poe_txt(p, 40, 540 - w / 2, 1010 + (1 - j) * 16) * j * .95, BR); j = sai((t - 50) / 16)
    if j > 0:
        p, w = palavra("Orçamento na DM", 42, "m800", .002); y = 1118 + (1 - j) * 18; dx, dy = np.abs(xx - 540) - (w / 2 + 26), np.abs(yy - y) - 28
        r = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) - 20; im = im + np.exp(-np.maximum(r, 0) / 46)[..., None] * ROXO * .12 * j; c = (np.clip(.5 - r, 0, 1) * j)[..., None]
        im = im * (1 - c) + ROXO * c; im = mistura(im, poe_txt(p, 42, 540 - w / 2, y + 15) * j, BR)
    return im
def segue(ant, cz, masc, T):
    """Movimento do fundo (translação, giro e escala) para prender o texto na parede."""
    p = cv2.goodFeaturesToTrack(ant, 300, .01, 9, mask=masc)
    if p is None or len(p) < 12: return T
    q, st, _ = cv2.calcOpticalFlowPyrLK(ant, cz, p, None, winSize=(25, 25), maxLevel=3); st = st.ravel() == 1
    if st.sum() < 12: return T
    M, _ = cv2.estimateAffinePartial2D(p[st], q[st], method=cv2.RANSAC, ransacReprojThreshold=1.2)
    return T if M is None else np.vstack([M, [0, 0, 1]]) @ T
def plano(arg):
    p, so = arg; nome, a, b = p["nome"], p["a"], p["b"]; n = b - a; enc = None; cam = p.get("camada")
    if so is None: enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-threads", "2", "-crf", "9", "-pix_fmt", "yuv444p", f"{SAI}/{nome}.mkv"], stdin=subprocess.PIPE)
    rng = np.random.default_rng(a); fr = None; ult = None
    if nome != "marca":
        w0, h0 = tam(p["c"]); hh = min(h0, 2560 if h0 > w0 else 2160); ww = round(w0 * hh / h0 / 2) * 2; fr = le(p["c"], p["t"], n, ww, hh)
    if cam:
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = 2; R = ort.InferenceSession(RVM, o); r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; T = np.eye(3); ant = masc = None
    for i in range(n):
        f = a + i; faz = so is None or f in so
        if so is not None and f > max(so): break
        if fr:
            q = next(fr, ult); ult = q
            if not faz and not cam: continue
            k = i / max(1, n - 1); x, y, w = (p["j0"][z] + (p["j1"][z] - p["j0"][z]) * k for z in range(3)); w = min(w, 1, hh * 9 / 16 / ww); mx, my = w / 2, w * ww * 16 / 9 / hh / 2     # nunca passa da borda do clipe
            x, y = min(max(x, mx), 1 - mx), min(max(y, my), 1 - my); e = W / (w * ww)
            g = cv2.warpAffine(q, np.float32([[e, 0, 540 - x * ww * e], [0, e, 960 - y * hh * e]]), (W, H), flags=cv2.INTER_AREA if e < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if p.get("espelha"): g = g[:, ::-1].copy()
            if cam:
                s = np.ascontiguousarray(g[..., ::-1]).astype(np.float32).transpose(2, 0, 1)[None] / 255; _, al, *r = R.run(None, dict(src=s, r1i=r[0], r2i=r[1], r3i=r[2], r4i=r[3], downsample_ratio=np.float32([cam.get("escala", .35)]))); al = al[0, 0]
                cz = cv2.resize(cv2.cvtColor(g, cv2.COLOR_BGR2GRAY), (540, 960), interpolation=cv2.INTER_AREA)
                if ant is not None: T = segue(ant, cz, masc, T)
                ant = cz; masc = (cv2.dilate(cv2.resize(al, (540, 960)), np.ones((25, 25))) < .05).astype(np.uint8) * 255; masc[int(960 * cam.get("fundo", .6)):] = 0
                if not faz: continue
            im = g.astype(np.float32) / 255; im = im + (im - cv2.GaussianBlur(im, (0, 0), 1.6)) * .5; im = cor(im, P.COR, p.get("exp", 1.))
            if cam:
                TT = np.diag([2., 2, 1]) @ T @ np.diag([.5, .5, 1]); lum = cv2.GaussianBlur(im, (0, 0), 3).mean(2, keepdims=True)
                for s, ft, t, x, y, ini in cam["linhas"]:
                    k = sai((f - ini) / cam.get("dur", 20))
                    if k <= 0: continue
                    m, _ = palavra(s, t, ft, cam.get("esp", 0)); r_ = max(.6, (1 - k) * 14); m = cv2.GaussianBlur(m, (0, 0), r_)
                    z = cv2.warpAffine(m, (TT @ np.array([[1, 0, x - 40], [0, 1, y - 40 - 1.2 * t], [0, 0, 1.]]))[:2].astype(np.float32), (W, H), flags=cv2.INTER_LINEAR) * k * (1 - al)
                    if cam["modo"] == "tinta": im = im * (1 - z[..., None]) + im * np.float32(cam["cor"][::-1]) * z[..., None]   # tinta na parede: a textura e a sombra continuam
                    else: im = im * (1 - z[..., None] * .97) + np.float32(cam["cor"][::-1]) * (.82 + .32 * np.clip(lum, 0, 1)) * z[..., None] * .97
            im = im * VIN * (1 - P.COR.get("base", .4) * np.clip((yy - 1000) / 500, 0, 1))[..., None]
        else:
            if not faz: continue
            im = marca(i)
        im = texto(im, f); im = im + cv2.resize(rng.normal(0, .015, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] * (1 if fr else .4)
        g = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
        if enc: enc.stdin.write(g.tobytes())
        else: cv2.imwrite(f"{SAI}/t_{f:03d}.png", g)
    if enc: enc.stdin.close(); enc.wait()
    return nome
# ---------- som ----------
SR = 48000
def alta(a, c):
    F = np.fft.rfft(a, axis=0); w = np.fft.rfftfreq(len(a), 1 / SR); return np.fft.irfft(F * (1 / (1 + (c / np.maximum(w, 1)) ** 4))[:, None], len(a), axis=0).astype(np.float32)
class Som:
    def __init__(s): s.mus = np.zeros((FIM * SR // 30, 2), np.float32); s.fx = s.mus.copy(); s.q = np.arange(len(s.mus)) / SR * 30
    def le(s, n, ini=0, dur=None):
        a = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini)] + (["-t", str(dur)] if dur else []) + ["-i", f"{SONS}/{n}.mp3", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(a, np.float32).reshape(-1, 2).copy(); return a / (np.abs(a).max() + 1e-9)
    def poe(s, n, f, v, ini=0, dur=None, ent=.004, fim=.1, pico=False, pan=0, corte=None, mus=False):
        a = s.le(n, ini, dur)
        if corte: a = alta(a, corte); a /= np.abs(a).max() + 1e-9
        k = max(1, int(ent * SR)); a[:k] *= np.linspace(0, 1, k)[:, None]; k = min(len(a), int(fim * SR)); a[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
        i = int(f / 30 * SR) - (int(np.abs(a).max(1).argmax()) if pico else 0)
        if i < 0: a = a[-i:]; i = 0
        b = s.mus if mus else s.fx; a = a[:len(b) - i]; b[i:i + len(a)] += a * v * [1 - max(pan, 0), 1 + min(pan, 0)]
    def vol(s, *pts): s.mus *= np.interp(s.q, [p[0] for p in pts], [p[1] for p in pts])[:, None]
    def assinatura(s, m, boom=.5):
        s.poe("luz", m, .45, ini=.06); s.poe("boom", m, boom, dur=2.4, fim=1.6); s.poe("w10", m + 12, .22, pico=True); s.poe("mov", m + 41, .22, pico=True); s.poe("gotas", m + 18, .10, ini=.8, dur=1.7, fim=.5)
    def grava(s, arq, mus=.62, harm=.3, fx=1.75):
        m = np.tanh(s.mus * mus + (alta(np.tanh(s.mus * 3), 170) * harm if harm else 0) + s.fx * .55 + alta(s.fx, 220) * fx); m[-SR // 3:] *= np.linspace(1, 0, SR // 3)[:, None]
        w = wave.open(arq, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32000).astype("<i2").tobytes())
def fechar():
    s = Som(); P.som(s); s.grava(SAI + "/som.wav", *getattr(P, "MIX", ())); open(SAI + "/l.txt", "w").writelines(f"file '{p['nome']}.mkv'\n" for p in PL)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", SAI + "/l.txt", "-i", SAI + "/som.wav", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-af", "loudnorm=I=-14:TP=-3:LRA=11,aresample=48000", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-maxrate", "24M", "-bufsize", "40M", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", str(FIM / 30), f"{SAI}/{P.NOME}.mp4"], check=True)
if __name__ == "__main__":
    ar = sys.argv[5:]; so = [int(v) for v in ar[ar.index("quadros") + 1].split(",")] if "quadros" in ar else None; ns = ar[ar.index("planos") + 1].split(",") if "planos" in ar else None
    assert all(x["b"] == y["a"] for x, y in zip(PL, PL[1:])), "planos com buraco"
    if ar != ["fechar"]:
        ps = sorted([p for p in PL if (any(p["a"] <= f < p["b"] for f in so) if so else not ns or p["nome"] in ns)], key=lambda p: -(p["b"] - p["a"]) - (100 if p.get("camada") else 0))
        with Pool(4) as po:
            for r in po.imap_unordered(plano, [(p, [f for f in so if p["a"] <= f < p["b"]] if so else None) for p in ps], 1): print(r, end=" ", flush=True)
    if "fechar" in ar: fechar()
