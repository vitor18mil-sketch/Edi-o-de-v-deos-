import cv2,numpy as np,subprocess
S='/tmp/claude-0/s/699197924864/scratchpad/'
N,X=192,48
L=lambda k:cv2.resize(cv2.imread(S+f'galw/f/{k:04d}.png'),(1280,720),interpolation=cv2.INTER_AREA).astype('f4')
def q(i):
    a=L(i)
    if i<X:
        w=i/X;w=w*w*(3-2*w);b=L(i+N);a=np.sqrt(a*a*w+b*b*(1-w))
    return a.clip(0,255).astype(np.uint8)
F=[q(i) for i in range(N)]
P=[subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an',*o],stdin=subprocess.PIPE) for o in(
 ['-c:v','libx264','-preset','slow','-crf','27','-maxrate','2400k','-bufsize','4000k','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',S+'sitenovo/site/midia/galaxia.mp4'],
 ['-c:v','libvpx','-b:v','5M','-deadline','realtime','-cpu-used','6',S+'gal/galaxia.webm'])]
for f in F:
    for p in P:p.stdin.write(f.tobytes())
for p in P:p.stdin.close();p.wait()
cv2.imwrite(S+'gal/g0.png',F[60])
d=lambda a,b:round(float(np.abs(a.astype(int)-b).mean()),2)
print('emenda',d(F[-1],F[0]),'normal',d(F[100],F[101]),'mistura',d(F[20],F[21]))
cv2.imwrite(S+'gal/g.jpg',np.vstack([np.hstack([cv2.resize(F[k],(480,270)) for k in r]) for r in((0,12,24,36),(48,96,144,191))]))
