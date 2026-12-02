#!/usr/bin/env python3
"""Segunda leva: mais clipes Mixkit (licença livre) somados à biblioteca existente."""
import concurrent.futures as cf
import os
import subprocess
import sys

ROOT, RAW = sys.argv[1], sys.argv[2]
EXTRA = {
    "01_Carros_de_Luxo": ["63", "49", "50", "53", "65", "66", "73", "5017", "44541", "44545"],
    "02_Cidades/Noite_Skyline": ["49878", "42343", "41160"],
    "03_Relogios": ["3672", "3673", "3649"],
    "04_Dinheiro": ["18296", "18302", "18249", "18303"],
    "07_Iates": ["4491", "40077", "40075"],
    "06_Mansoes_e_Piscinas": ["4434", "1264", "4044"],
    "08_Jatos_e_Viagens": ["4204", "2684", "4368", "44370", "101729", "4198"],
    "09_Champanhe_e_Jantar": ["51562", "51631", "51554", "22739", "52415", "41259", "12170", "5133", "43964"],
    "11_Joias_e_Diamantes": ["5220", "51649", "5225", "2865"],
}


def dl(mid):
    out = f"{RAW}/mk{mid}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        return out
    for q in ("1080", "720"):
        subprocess.run(["curl", "-s", "-m", "300", "-o", out, f"https://assets.mixkit.co/videos/{mid}/{mid}-{q}.mp4"])
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            return out
    return None


jobs = [(c, m) for c, ms in EXTRA.items() for m in ms]
with cf.ThreadPoolExecutor(8) as ex:
    paths = list(ex.map(lambda j: dl(j[1]), jobs))

SLUG = {}
for fn in ("mk/free.txt", "mk/free2.txt"):
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)):
        sl = l.strip().split("|")[-1]
        SLUG[sl.rsplit("-", 1)[-1]] = sl
lines = []
for (cat, mid), path in zip(jobs, paths):
    if not path:
        continue
    folder = os.path.join(ROOT, cat, "videos")
    os.makedirs(folder, exist_ok=True)
    base = cat.split("/")[-1].split("_", 1)[-1] if "/" not in cat else cat.split("/")[-1]
    n = len([f for f in os.listdir(folder) if f.endswith(".mp4")]) + 1
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    o = "vertical" if int(wh[1]) > int(wh[0]) else "horizontal"
    dst = os.path.join(folder, f"{base}_{n:02d}_{o}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-t", "20", "-an",
                    "-vf", "scale='if(gt(iw,ih),-2,1080)':'if(gt(iw,ih),1080,-2)':flags=lanczos,fps=30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", dst], check=True)
    lines.append(f"{os.path.relpath(dst, ROOT)}\tMixkit\thttps://mixkit.co/free-stock-video/{SLUG.get(mid, mid)}/")

with open(os.path.join(ROOT, "FONTES_E_LICENCAS.txt"), "a") as f:
    f.write("\n".join(lines) + "\n")
print("ok +", len(lines))
