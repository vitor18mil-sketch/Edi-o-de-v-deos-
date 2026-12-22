mkdir -p seg; printf '%s\n' 0-1 1-2 2-3 3-4 4-5 5-6 6-7 7-8 8-9 9-9.5 9.5-10 10-11 11-12 12-13 13-14 14-15.5 15.5-17 17-18.5 18.5-20 20-21 21-22 22-23 23-23.7 23.7-24 24-24.5 24.5-25.5 25.5-27 | xargs -P 4 -I{} bash -c 'IFS=- read a b <<< {}; node render.js video $a $b 60 seg/$a.mp4 || echo FALHA $a'
echo FIM
