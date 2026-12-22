mkdir -p seg; rm -f seg/*; printf '%s\n' 0-1 1-2 2-3 3-3.6 3.6-4.2 4.2-5 5-6 6-7 7-8 8-8.4 8.4-9 9-10 10-11 11-12.5 12.5-14 14-15.5 15.5-17 17-18 18-19 19-20 20-20.8 20.8-21.4 21.4-22.5 22.5-24 | xargs -P 4 -I{} bash -c 'IFS=- read a b <<< {}; node render.js video $a $b 30 seg/$a.mp4 || echo FALHA $a'
echo FIM
