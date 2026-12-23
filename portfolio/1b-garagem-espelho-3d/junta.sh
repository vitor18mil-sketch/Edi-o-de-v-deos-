# uso: junta.sh pasta passo saida largura
P=$1;K=$2;O=$3;L=$4;F=$((30/K)); [ -d txt_f$K ] || (cd txt && node grava.js ../txt_f$K $K)
rm -rf lk; mkdir lk; i=0; for q in $(seq 0 $K 659); do n=$(printf %04d $q); ln -s $PWD/$P/$n.png lk/v$(printf %04d $i).png; ln -s $PWD/txt_f$K/$n.png lk/t$(printf %04d $i).png; i=$((i+1)); done
ffmpeg -v error -y -framerate $F -i lk/v%04d.png -framerate $F -i lk/t%04d.png -i som/final.wav -filter_complex "[0]scale=1080:1920:flags=lanczos${NIT},format=rgb24[a];[a][1]overlay=format=auto,scale=$L:-2,format=yuv420p" -c:v libx264 -preset medium -crf ${CRF:-20} -c:a aac -b:a 256k -shortest -movflags +faststart $O
