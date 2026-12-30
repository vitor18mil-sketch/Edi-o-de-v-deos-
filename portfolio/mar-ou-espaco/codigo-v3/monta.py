# marca + musica. uso: monta.py saida.mp4 passo crf t0 t1 | monta.py foto saida.jpg t...
import numpy as np,cv2,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,TT=1080,1920,30,82.6;BR=np.array([245,245,240.],'f4')/255;SRC=os.environ.get('Q','q')
sb=Image.open('/home/user/Edi-o-de-v-deos-/identidade/simbolo-transparente.png').convert('RGBA');sb=sb.crop(sb.getbbox());k=66/sb.width;sb=sb.resize((66,int(sb.height*k)),Image.LANCZOS)
pl=Image.new('RGBA',(416,416),(0,0,0,0));ImageDraw.Draw(pl).rounded_rectangle((0,0,415,415),92,fill=(11,10,16,235));pl=pl.resize((104,104),Image.LANCZOS);pl.alpha_composite(sb,((104-sb.width)//2,(104-sb.height)//2));PX,PY=W-168,232;PLq=np.asarray(pl,'f4')/255
hd=Image.new('L',(W*2,120),0);ImageDraw.Draw(hd).text((W,60),'@vitorantonio.edita',font=ImageFont.truetype('../bm/fo/inter-tight-500-normal.ttf',60),fill=255,anchor='mm');HD=np.asarray(hd.resize((W,60),Image.LANCZOS),'f4')/255
SO=cv2.GaussianBlur(np.pad(HD,((40,40),(0,0))),(0,0),9);SO=np.clip(SO*1.5,0,1)[...,None]*.42
def junta(q):
    I=q[...,::-1].astype('f4')/255;a=PLq[...,3:];z=I[PY:PY+104,PX:PX+104];z[:]=z*(1-a)+PLq[...,:3]*a
    z=I[1412:1552];z*=1-SO;z=I[1452:1512];z[:]=z*(1-.74*HD[...,None])+BR*.74*HD[...,None];return np.clip(I*255+.5,0,255).astype(np.uint8)
def pega(i):
    while i>=0:
        q=cv2.imread(f'{SRC}/{i:04d}.jpg')
        if q is not None:return q
        i-=1
if __name__=='__main__':
    if sys.argv[1]=='foto':cv2.imwrite(sys.argv[2],np.hstack([junta(pega(int(round(float(t)*FPS))))[...,::-1] for t in sys.argv[3:]]))
    else:
        o,ps,crf=sys.argv[1],int(sys.argv[2]),sys.argv[3];t0,t1=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (0,TT);fr=range(int(round(t0*FPS)),int(round(t1*FPS)),ps);esc=os.environ.get('ESC','scale=out_color_matrix=bt709:out_range=tv')
        p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS/ps} -i - -ss {t0} -i final.wav -map 0:v -map 1:a -c:v libx264 -preset {os.environ.get("PR","slow")} -crf {crf} -maxrate {os.environ.get("MX","34M")} -bufsize 60M -pix_fmt yuv420p -vf {esc} -colorspace bt709 -color_primaries bt709 -color_trc bt709 -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1 -c:a aac -b:a 256k -t {t1-t0} -movflags +faststart {o}'.split(),stdin=subprocess.PIPE)
        for i in fr:p.stdin.write(junta(pega(i)).tobytes())
        p.stdin.close();p.wait()
