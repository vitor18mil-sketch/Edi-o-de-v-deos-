mkdir -p x/$1; [ $5 = native ] && V= || V=,scale=$5:-2:flags=lanczos
ffmpeg -v error -y -threads 2 -ss $(python3 -c "print(max(0,$3/25-.01))") -i b/$2.mp4 -vf "setpts=PTS-STARTPTS$V" -frames:v $4 -q:v 2 -start_number 0 x/$1/%04d.jpg; echo $1 $(ls x/$1 | wc -l)
