#!/usr/bin/env python3
"""Baixa e organiza a biblioteca de luxo (Pexels + Mixkit, licenças livres)."""
import concurrent.futures as cf
import os
import shutil
import subprocess
import sys

ROOT = sys.argv[1]          # pasta de saída (biblioteca final)
RAW = sys.argv[2]           # pasta de downloads brutos
CLIPS = sys.argv[3]         # clipes já baixados (Mixkit/Pexels) nas edições anteriores
os.makedirs(RAW, exist_ok=True)

CAT = {
    "01_Carros_de_Luxo": {
        "pv": [17051328, 14052063, 7727416, 7727415, 5309434, 8747374, 10809162],
        "mk": ["52427", "74", "75", "69"],
        "pf": [13980813, 17377400],
    },
    "02_Cidades/Dubai": {"pv": [31412282, 26493151, 18647269, 29464628, 31207314, 30905167, 20242130],
                         "pf": [13736456, 15693277]},
    "02_Cidades/Toquio": {"pv": [18830029, 31310968, 31044319, 32092684, 29834228, 31177623, 4512173],
                          "pf": [30099320, 15641539, 29531041, 37303271, 1169935, 35549136, 4344748, 4456063]},
    "02_Cidades/Las_Vegas": {"pv": [3994847, 5396971, 32457237, 31660600, 18897215, 16925897, 26892134, 31946407],
                             "pf": [12260050, 29121434, 17202257, 31325120, 18003829, 1094720, 14213316]},
    "02_Cidades/Miami": {"pv": [31004828, 9431491, 19109600, 19109604],
                         "pf": [29495141, 18638883, 8574669, 4366062, 11094897]},
    "02_Cidades/Monaco": {"pv": [12890562, 20411783], "mk": ["4301"], "pf": [30673484, 11892305]},
    "02_Cidades/Noite_Skyline": {"mk": ["42342"], "pf": [1467300, 7662957, 5087047]},
    "03_Relogios": {"pv": [6230465, 17197593], "mk": ["44070", "28888", "3653"],
                    "pf": [3809175, 10414755, 4276458]},
    "04_Dinheiro": {"pv": [6700253, 6700011, 7735814, 7710775, 4275306, 7710774, 6700265, 6266425, 10400754],
                    "mk": ["18304"],
                    "pf": [14655998, 5912587, 164652, 259027, 3483098, 18921474, 17893113, 6694577, 10400713,
                           5909816, 928184, 13112011]},
    "05_Ouro": {"mk": ["2862", "2861"], "pf": [16055836, 8442328, 8442352, 8442330, 8442322]},
    "06_Mansoes_e_Piscinas": {"pv": [10614138, 17224715, 28962904, 10975123, 16580831, 12109183, 6242779,
                                     16106215, 36371110, 2253719],
                              "mk": ["4045", "4641"],
                              "pf": [31817156, 31817157, 19065333, 20200273, 28681439, 34378030]},
    "07_Iates": {"pv": [6346159, 7586817, 35372206, 30089284, 7333913, 32269674], "mk": ["4446", "4280"],
                 "pf": [9408818, 39137856, 6752179, 29237512, 10514509, 19213653]},
    "08_Jatos_e_Viagens": {"pv": [14109774, 5778858, 5778857, 5778859, 28586465, 30058553], "mk": ["40101", "4196"],
                           "pf": [20562278]},
    "09_Champanhe_e_Jantar": {"mk": ["51549", "41241"]},
    "10_Praias_Paradisiacas": {"mk": ["2889", "2883", "44500"]},
}

RES = ["1080_1920", "2160_3840", "1440_2560", "720_1280", "1920_1080", "3840_2160", "2560_1440", "1280_720",
       "4096_2160", "2160_4096", "2732_1440", "1366_720", "960_540", "540_960", "640_360", "360_640"]
FPS = ["30", "25", "24", "60", "50", "48", "23"]
PREF = {"1080_1920": "hd", "720_1280": "hd", "1920_1080": "hd", "1280_720": "hd", "1366_720": "hd",
        "960_540": "sd", "540_960": "sd", "640_360": "sd", "360_640": "sd"}


def head(url):
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-I", "-m", "8", "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    return r.stdout == "200"


def pexels_video(vid):
    out = f"{RAW}/pv{vid}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return out
    for res in RES:
        for fps in FPS:
            url = f"https://videos.pexels.com/video-files/{vid}/{vid}-{PREF.get(res, 'uhd')}_{res}_{fps}fps.mp4"
            if head(url):
                subprocess.run(["curl", "-s", "-m", "300", "-o", out, url])
                return out
    return None


def pexels_photo(pid):
    out = f"{RAW}/pf{pid}.jpg"
    if not (os.path.exists(out) and os.path.getsize(out) > 1000):
        subprocess.run(["curl", "-s", "-m", "60", "-o", out,
                        f"https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=2400"])
    ok = subprocess.run(["file", "-b", out], capture_output=True, text=True).stdout.startswith("JPEG")
    return out if ok else None


def mixkit(mid):
    src = f"{CLIPS}/{mid}.mp4"
    if os.path.exists(src):
        return src
    out = f"{RAW}/mk{mid}.mp4"
    for q in ("1080", "720"):
        subprocess.run(["curl", "-s", "-m", "300", "-o", out, f"https://assets.mixkit.co/videos/{mid}/{mid}-{q}.mp4"])
        if os.path.getsize(out) > 10000:
            return out
    return None


def encode_video(src, dst):
    # máx. 20s, lado menor 1080, sem áudio, H.264 compatível com qualquer editor
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", "20", "-an",
                    "-vf", "scale='if(gt(iw,ih),-2,1080)':'if(gt(iw,ih),1080,-2)':flags=lanczos,fps=30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", dst], check=True)


def orient(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(r[0]), int(r[1])
    return "vertical" if h > w else "horizontal"


jobs = []
for cat, d in CAT.items():
    for v in d.get("pv", []):
        jobs.append((cat, "pv", v))
    for m in d.get("mk", []):
        jobs.append((cat, "mk", m))
    for p in d.get("pf", []):
        jobs.append((cat, "pf", p))


def fetch(job):
    cat, kind, x = job
    try:
        if kind == "pv":
            return job, pexels_video(x)
        if kind == "mk":
            return job, mixkit(x)
        return job, pexels_photo(x)
    except Exception as e:  # noqa
        return job, None


with cf.ThreadPoolExecutor(8) as ex:
    results = list(ex.map(fetch, jobs))

SLUG = {}
for fn in ("mk/free.txt", "mk/free2.txt"):
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)):
        sl = l.strip().split("|")[-1]
        SLUG[sl.rsplit("-", 1)[-1]] = sl
credits = []
missing = []
counter = {}
for (cat, kind, x), path in results:
    if not path:
        missing.append(f"{cat} {kind}{x}")
        continue
    sub = "videos" if kind in ("pv", "mk") else "fotos"
    folder = os.path.join(ROOT, cat, sub)
    os.makedirs(folder, exist_ok=True)
    counter[(cat, sub)] = counter.get((cat, sub), 0) + 1
    n = counter[(cat, sub)]
    base = cat.split("/")[-1].split("_", 1)[-1] if "/" not in cat else cat.split("/")[-1]
    if sub == "videos":
        dst = os.path.join(folder, f"{base}_{n:02d}_{orient(path)}.mp4")
        encode_video(path, dst)
        src_url = (f"https://www.pexels.com/video/{x}/" if kind == "pv" else f"https://mixkit.co/free-stock-video/{SLUG.get(x, x)}/")
    else:
        dst = os.path.join(folder, f"{base}_{n:02d}.jpg")
        shutil.copy(path, dst)
        src_url = f"https://www.pexels.com/photo/{x}/"
    credits.append(f"{os.path.relpath(dst, ROOT)}\t{'Pexels' if kind != 'mk' else 'Mixkit'}\t{src_url}")

with open(os.path.join(ROOT, "FONTES_E_LICENCAS.txt"), "w") as f:
    f.write("Biblioteca de luxo - mpx.club\n\n"
            "Todos os arquivos vêm de bancos gratuitos:\n"
            "- Pexels (licença Pexels): uso grátis, inclusive comercial e em redes sociais, sem crédito obrigatório.\n"
            "  Não é permitido revender o arquivo sem alteração nem sugerir que a pessoa/marca da imagem apoia você.\n"
            "- Mixkit (Mixkit Stock Video Free License): uso grátis em projetos, inclusive comerciais.\n\n"
            "Arquivo\tBanco\tLink original\n")
    f.write("\n".join(sorted(credits)) + "\n")
print("ok", len(credits), "arquivos;", "faltando:", len(missing))
print("\n".join(missing))
