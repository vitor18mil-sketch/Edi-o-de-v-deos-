#!/bin/bash
# Baixa os dois trechos de banco de vídeo e extrai os quadros usados na montagem (r3/pull_*.jpg e r3/mid_*.jpg)
set -e; cd "$(dirname "$0")"; mkdir -p src
curl -fL -A Mozilla/5.0 -o src/queijo.mp4 https://videos.pexels.com/video-files/16423978/16423978-uhd_2160_3840_25fps.mp4 &
curl -fL -A Mozilla/5.0 -o src/pepperoni.mp4 https://assets.mixkit.co/videos/44001/44001-720.mp4; wait
ffmpeg -v error -y -ss 0.2 -t 7 -i src/queijo.mp4 -vf "setpts=PTS/3.6,fps=30,scale=1080:1920:flags=lanczos,eq=saturation=1.22:contrast=1.06:brightness=0.03" -q:v 2 -start_number 0 r3/pull_%03d.jpg
ffmpeg -v error -y -ss 1 -t 5 -i src/pepperoni.mp4 -vf "setpts=PTS/1.6,fps=30,eq=gamma=1.35:saturation=1.45:contrast=1.12,colorbalance=rs=.05:gs=.0:bs=-.08:rm=.08:bm=-.06" -q:v 2 -start_number 0 r3/mid_%03d.jpg
ls r3/pull_*.jpg | wc -l; ls r3/mid_*.jpg | wc -l
