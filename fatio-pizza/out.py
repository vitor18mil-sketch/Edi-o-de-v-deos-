import sys,subprocess,os
from film import *
k,n=int(sys.argv[1]),8;SUB=16;N=int(DUR*FPS);a,b=N*k//n,N*(k+1)//n;os.makedirs(B+'seg',exist_ok=True)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-qp','0','-preset','ultrafast','-pix_fmt','yuv444p',B+f'seg/{k}.mkv'],stdin=subprocess.PIPE)
for i in range(a,b):p.stdin.write(render(i/FPS,SUB).tobytes());print(i,flush=True)
p.stdin.close();sys.exit(p.wait())
