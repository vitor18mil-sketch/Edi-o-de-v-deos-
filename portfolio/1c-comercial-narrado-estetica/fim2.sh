cd /tmp/claude-0/s/699197924864/scratchpad/pc; P=../pf/v/bin/python
L=$(seq 140 171; seq 245 295; seq 440 499); for i in $L; do rm -f f/$(printf %04d $i).jpg; done
echo $L | tr ' ' '\n' | awk '{print > "z_l" NR%4}'
for j in 0 1 2 3; do $P monta.py f $(cat z_l$j) & done; wait; echo render $(date +%T); bash final_video.sh && echo exportou $(date +%T)
N=entrega/estetica_comercial_narrado_37s
c(){ echo "== $1 $(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets,width,height -of csv=p=0 $1)" $(ffmpeg -hide_banner -nostats -i $1 -vf "scale=270:-2,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-55dB:d=0.4" -af ebur128=peak=true:framelog=quiet,silencedetect=n=-50dB:d=0.15 -f null - 2>&1 | grep -oE "    I: .*|Peak:.*|(black|freeze|silence)_start.*"); }
c $N.mp4 & c ${N}_whatsapp.mp4 & $P voz_ok.py & $P folhas.py & wait
