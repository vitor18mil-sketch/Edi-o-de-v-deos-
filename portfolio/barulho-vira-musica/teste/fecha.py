# junta quadros + aviso + som; confere o arquivo final
import cv2,numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
N=144;fo=ImageFont.truetype(sys.argv[1],25);tx='projeto demonstrativo  •  produto fictício'
A=Image.new('L',(1080,1920),0);d=ImageDraw.Draw(A);w=d.textlength(tx,font=fo);d.text(((1080-w)/2,206),tx,font=fo,fill=255)
S=np.asarray(A.filter(ImageFilter.GaussianBlur(9)),'f4')[...,None]/255*1.5;S=np.clip(S,0,.8);A=np.asarray(A,'f4')[...,None]/255*.92
os.makedirs('entrega',exist_ok=True);o='entrega/barulho_teste.mp4'
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr48le','-s','1080x1920','-r','24','-i','-','-i','mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','13','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',o],stdin=subprocess.PIPE)
rg=np.random.default_rng(3)
for f in range(N):
    i=cv2.imread(f'f0/{f:04d}.png',-1)[...,:3].astype('f4')/65535;
    if f<84:                                       # tira o vazamento da cor no centro da parede antes da hora
        r=i[900:1090,440:640];yy,xx=np.mgrid[900:1090,440:640];m=np.clip((70-np.hypot(xx-538,yy-995))/30,0,1)
        e=r[...,2]-r[...,1];q=(e>-.0112)&(e<.06)&(r[...,1]<.66);r[...,2]-=np.where(q,e+.0112,0)*m
    i=i*(1-S);i=i*(1-A)+A*np.float32([.93,.96,.97]);i+=rg.normal(0,.0035,i.shape[:2]+(1,)).astype('f4')
    p.stdin.write((np.clip(i,0,1)*65535).astype('<u2').tobytes())
p.stdin.close();p.wait()
subprocess.run(['ffmpeg','-y','-v','error','-i',o,'-c:v','libx264','-preset','slow','-crf','20','-c:a','copy','-movflags','+faststart','entrega/barulho_teste_leve.mp4'])
