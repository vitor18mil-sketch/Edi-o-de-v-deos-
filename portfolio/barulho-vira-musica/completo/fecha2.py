# fecha2.py pasta saida [passo] : junta faixas + aviso + som
import sys,subprocess,os,cv2,numpy as np
from junta import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
d,o=sys.argv[1:3];st=int(sys.argv[3]) if len(sys.argv)>3 else 1
W,H=1080,1920;ATE=int(sys.argv[4]) if len(sys.argv)>4 else FIM+48   # 4o argumento: para antes (rascunho)
def aviso(w,h):
    k=w/1080;fo=ImageFont.truetype('fo/inter-tight-500-normal.ttf',int(26*k));tx='projeto demonstrativo  •  produto fictício';A=Image.new('L',(w,h),0);g=ImageDraw.Draw(A);x=g.textlength(tx,font=fo);g.text(((w-x)/2,222*k-8*k),tx,font=fo,fill=255);S=np.asarray(A.filter(ImageFilter.GaussianBlur(7*k)),'f4')/255;return np.asarray(A,'f4')/255,np.clip(S*1.3,0,.6)
p=None;rg=np.random.default_rng(3)
AB=48                                            # quadros da abertura (fim/A/N)
def le(g_):
    f=g_-AB
    if f<0:i=cv2.imread(f'{d}/A/N/{g_:04d}.png',-1)[...,:3];return i.astype('f4')/(65535. if i.dtype==np.uint16 else 255.)
    return quadro(d,f)
from concurrent.futures import ThreadPoolExecutor
def fila(q):                                      # le 3 quadros a frente, em ordem
    with ThreadPoolExecutor(3) as X:
        P=[]
        for g_ in q:
            P.append((g_,X.submit(le,g_)))
            if len(P)>3:x=P.pop(0);yield x[0],x[1].result()
        for x in P:yield x[0],x[1].result()
for g_,i in fila(range(0,min(ATE,FIM+AB),st)):
    f=g_-AB
    h,w=i.shape[:2]
    if p is None:
        A,S=aviso(w,h);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr48le','-s',f'{w}x{h}','-r',str(24/st),'-i','-','-i','final.wav','-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14' if st==1 else '20','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
    cl=np.zeros(w,'f4')                              # aviso escuro sobre a areia, claro no resto
    for a,b,e in (faixas(f) if f>=0 else []):
        if e=='S':x=np.arange(w);cl=np.maximum(cl,np.clip(x+1-a*w,0,1)*np.clip(b*w-x,0,1))
    cor=np.float32([.93,.96,.97])[None,None]*(1-cl)[None,:,None]+np.float32([.04,.07,.12])[None,None]*cl[None,:,None]
    i=i*(1-(S*(1-cl))[...,None]);m=(A*.85)[...,None];i=i*(1-m)+cor*m
    if st==1:i+=rg.normal(0,.0032,i.shape[:2]+(1,)).astype('f4')
    p.stdin.write((np.clip(i,0,1)*65535).astype('<u2').tobytes())
p.stdin.close();p.wait()
