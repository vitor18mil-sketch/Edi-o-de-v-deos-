#!/usr/bin/env python3
"""Baixa SOMENTE vídeos verticais (9:16) do Pexels e organiza por tema, em 1080x1920."""
import concurrent.futures as cf
import os
import subprocess
import sys

ROOT, RAW, EXISTING = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(RAW, exist_ok=True)
have = open(EXISTING).read()

CAT = {
    "01_Carros_de_Luxo": [35412849, 5309351, 5309381, 6157913, 30225108, 30678639, 6157907, 3066433, 30604039,
                          13796181, 13796032, 34988033, 9921178, 13779178, 13643106, 8344926, 8045109],
    "02_Cidades": [29471687, 2403340, 30652863, 27635322, 32215140, 29645507, 9847365, 13567267, 30880491,
                   32186273, 35548964, 29586631, 5057522, 30841197, 33120443, 8396982],
    "03_Relogios": [13736229, 4809089, 12221373, 1034069],
    "04_Dinheiro": [3943967, 6693623, 6266251, 6266255, 6700254, 5466774, 3943962, 3944017, 5912049],
    "05_Ouro_e_Joias": [6469640, 5588872, 5815082, 3890374, 4761951, 5556434, 6321881],
    "06_Mansoes_e_Piscinas": [28947949, 4407791, 37446262, 34874523],
    "07_Iates": [7894227, 7884936],
    "08_Jatos_e_Viagens": [35576270, 4522556, 14032374, 32064798, 6291876, 29900534, 4169143],
    "12_Estilo_de_Vida": [6764969, 13801238, 6766764],
}
RES = [("hd", "1080_1920"), ("uhd", "2160_3840"), ("uhd", "1440_2560"), ("hd", "720_1280"),
       ("uhd", "2160_4096"), ("uhd", "2160_3172"), ("sd", "540_960"), ("sd", "360_640")]
FPS = ["30", "25", "24", "60", "50", "48"]


def head(url):
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-I", "-m", "8", "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    return r.stdout == "200"


def get(vid):
    if f"/video/{vid}/" in have:
        return None, "já estava na biblioteca"
    out = f"{RAW}/v{vid}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return out, "ok"
    for p, res in RES:
        for fps in FPS:
            url = f"https://videos.pexels.com/video-files/{vid}/{vid}-{p}_{res}_{fps}fps.mp4"
            if head(url):
                subprocess.run(["curl", "-s", "-m", "300", "-o", out, url])
                return out, "ok"
    return None, "não é vertical ou formato novo"


jobs = [(c, v) for c, vs in CAT.items() for v in vs]
with cf.ThreadPoolExecutor(10) as ex:
    res = list(ex.map(lambda j: get(j[1]), jobs))

lines, stats = [], {}
for (cat, vid), (path, why) in zip(jobs, res):
    stats[why] = stats.get(why, 0) + 1
    if not path:
        continue
    folder = os.path.join(ROOT, cat)
    os.makedirs(folder, exist_ok=True)
    n = len(os.listdir(folder)) + 1
    dst = os.path.join(folder, f"{cat.split('_', 1)[1]}_9x16_{n:02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-t", "20", "-an",
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", dst], check=True)
    lines.append(f"{os.path.relpath(dst, ROOT)}\tPexels\thttps://www.pexels.com/video/{vid}/")

with open(os.path.join(ROOT, "FONTES_E_LICENCAS.txt"), "w") as f:
    f.write("Vídeos verticais 9:16 - todos do Pexels (licença Pexels: uso grátis, inclusive comercial e em redes "
            "sociais, sem crédito obrigatório).\n\nArquivo\tBanco\tLink original\n" + "\n".join(lines) + "\n")
print("baixados:", len(lines), stats)
