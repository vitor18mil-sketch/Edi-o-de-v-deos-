# uso: bash monta.sh nome  -> video com a musica (previa) e versao so com os efeitos (para postar)
set -e; rm -rf fim; mkdir fim; for n in $(seq 0 875); do p=$(printf %04d $n); if [ $n -lt 264 ]; then ln -s ../v/fi/$p.jpg fim/$p.jpg; elif [ $n -ge 777 ]; then ln -s ../v/mq/$p.jpg fim/$p.jpg; else ln -s ../v/q/$p.jpg fim/$p.jpg; fi; done
ffmpeg -v error -y -framerate 30 -i fim/%04d.jpg -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset fast -crf 18 -maxrate 16M -bufsize 24M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv v.mp4
ffmpeg -v error -y -i v.mp4 -i som.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1-com-musica.mp4
ffmpeg -v error -y -i v.mp4 -i som-efeitos.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1-so-efeitos.mp4
ls -la $1*.mp4
