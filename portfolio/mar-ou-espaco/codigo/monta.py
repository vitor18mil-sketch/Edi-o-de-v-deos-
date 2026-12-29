# letras + marca + som. uso: monta.py saida.mp4 passo crf | monta.py foto out.jpg t...
import numpy as np,cv2,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
SE=lambda s,it=False:ImageFont.truetype(f"../bm/fo/instrument-serif-400-{'italic' if it else 'normal'}.ttf",s)
OURO=np.array([255,190,104.])/255;BR=np.array([245,245,240.])/255
e=lambda a,b,t:(lambda x:1-(1-x)**4)(np.clip((t-a)/(b-a),0,1));ei=lambda a,b,t:(lambda x:x*x*x)(np.clip((t-a)/(b-a),0,1))
# texto, tamanho, y do meio, entra, sai, letras douradas (índices)
B=.625
L=[("Espaço?",218,372,.18,3.5*B+.1,(6,)),("Ou mar?",218,372,8*B,12*B-.15,(6,)),("É o mesmo lugar.",150,1356,31*B,34.4*B,(15,)),("Olha de novo.",186,1345,43*B-.1,47.3*B,(12,))]
def prep(l):
    tx,s,y,a,b,o=l;f=SE(s*2);xs=[f.getlength(tx[:i]) for i in range(len(tx)+1)];x0=W-xs[-1]/2;G=[]
    for i,c in enumerate(tx):
        if c==' ':continue
        w=int(xs[i+1]-xs[i]+s*.5);h=int(s*2.8);im=Image.new('L',(w+w%2,h+h%2),0);ImageDraw.Draw(im).text((s*.2,h/2),c,font=f,fill=255,anchor='lm');G.append((np.asarray(im,'f4')/255,(x0+xs[i]-s*.2)/2,y-h/4,i))
    return G
TX=[(l,prep(l)) for l in L]
def cola(A,g,x,y):       # peça em 2x numa máscara em 1x, com posição fracionada
    M=np.float32([[.5,0,x+(-.25)],[0,.5,y-.25]]);h,w=g.shape
    g=cv2.GaussianBlur(g,(0,0),.55);np.maximum(A,cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_LINEAR),out=A)
sb=Image.open('/home/user/Edi-o-de-v-deos-/identidade/simbolo-transparente.png').convert('RGBA');sb=sb.crop(sb.getbbox());k=66/sb.width;sb=sb.resize((66,int(sb.height*k)),Image.LANCZOS)
pl=Image.new('RGBA',(4*104,4*104),(0,0,0,0));ImageDraw.Draw(pl).rounded_rectangle((0,0,415,415),92,fill=(11,10,16,235));pl=pl.resize((104,104),Image.LANCZOS);pl.alpha_composite(sb,((104-sb.width)//2,(104-sb.height)//2));PX,PY=W-104-64,232
PLq=np.asarray(pl,'f4')/255
hd=Image.new('L',(W*2,120),0);ImageDraw.Draw(hd).text((W,60),'@vitorantonio.edita',font=ImageFont.truetype('../bm/fo/inter-tight-500-normal.ttf',60),fill=255,anchor='mm');HD=np.asarray(hd.resize((W,60),Image.LANCZOS),'f4')/255
def junta(q,t):          # q: BGR uint8
    I=q[...,::-1].astype('f4')/255;lum=cv2.GaussianBlur(I.max(2),(0,0),1.2)
    for l,G in TX:
        tx,s,y,a,b,o=l
        if not(a<t<b+.5):continue
        for col,sel in((BR,[g for g in G if g[3] not in o]),(OURO,[g for g in G if g[3] in o])):
            A=np.zeros((H,W),'f4')
            for g,x,yy,i in sel:
                d=.045*i;al=e(a+d,a+d+.75,t)*(1-ei(b-.45+d*.4,b+d*.4,t));
                if al<=.003:continue
                dy=(1-e(a+d,a+d+.9,t))*46-ei(b-.45+d*.4,b+d*.4,t)*34;C_=np.zeros((H,W),'f4');cola(C_,g*al,x,yy+dy);np.maximum(A,C_,out=A)
            if not A.any():continue
            halo=cv2.GaussianBlur(A,(0,0),26)[...,None]
            tras=np.clip(1-1.15*np.clip(lum-.16,0,1),.16,1) if y<900 else 1.      # a luz dos bichos passa na frente da letra
            I=I*(1-.42*np.clip(halo*1.5,0,1));A=(A*tras)[...,None];I=I*(1-A)+A*col+halo*.05*OURO
    a=PLq[...,3:];z=I[PY:PY+104,PX:PX+104];z[:]=z*(1-a)+PLq[...,:3]*a
    z=I[1452:1512];z[:]=z*(1-.62*HD[...,None])+BR*.62*HD[...,None]
    return np.clip(I*255+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='foto':
        o=[]
        for t in map(float,sys.argv[3:]):
            i=int(round(t*FPS));i-=i%5;f=f'q/{i:04d}.jpg'
            if os.path.exists(f):o.append(junta(cv2.imread(f),i/FPS)[...,::-1])
        cv2.imwrite(sys.argv[2],np.hstack(o))
    else:
        o,ps,crf=sys.argv[1],int(sys.argv[2]),sys.argv[3];fr=range(0,900,ps)
        p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS/ps} -i - -i mus/final.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf {crf} -maxrate 32M -bufsize 48M -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1 -c:a aac -b:a 256k -t 30 -movflags +faststart {o}'.split(),stdin=subprocess.PIPE)
        for i in fr:p.stdin.write(junta(cv2.imread(f'q/{i:04d}.jpg'),i/FPS).tobytes())
        p.stdin.close();p.wait()
