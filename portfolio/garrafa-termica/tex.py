# linhas de calor gravadas (isotermas) em volta da garrafa + nome + mapa de gelo. u=volta, v=altura (0..HT)
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=6144,4096;HT=2.30;R=.42;C=2*np.pi*R
rg=np.random.RandomState(11)
def ruido(fs,s=0,exp=1.6):   # periodico na volta
    r=np.random.RandomState(s);w,h=W//4,H//4;f=np.fft.fft2(r.normal(0,1,(h*2,w)));fy=np.fft.fftfreq(h*2)[:,None]*h/HT;fx=np.fft.fftfreq(w)[None]*w/C;k=np.hypot(fx,fy);n=np.real(np.fft.ifft2(f/(1+(k/fs)**2)**exp))[:h];n=(n-n.mean())/n.std();return cv2.resize(n.astype('f4'),(W,H),interpolation=2)
y,x=np.mgrid[:H,:W].astype('f4');X=(x/W-.5)*C;Z=(1-y/H)*HT   # X=0 na frente
D=np.hypot(X*1.05,(Z-1.02)*.82)
p1=np.hypot((X+.10)*1.15,(Z-1.24)*1.0);p2=np.hypot((X-.13)*1.0,(Z-.86)*1.15);k_=.16;f=-k_*np.log(np.exp(-p1/k_)+np.exp(-(p2+.05)/k_))*10.5+ruido(1.0,3,2.4)*.62+ruido(3.2,5,1.8)*.10
gy,gx=np.gradient(f);g=np.hypot(gx/(C/W),gy/(HT/H));d=np.abs(f-np.round(f))/np.maximum(g,1.2)   # distancia real a linha
idx=np.round(f);e=.0052+.0030*((idx%3)==0);lin=np.clip((e-d)/.0011+.5,0,1)
n_,lb,st,_c=cv2.connectedComponentsWithStats((lin>.05).astype('u1'),connectivity=8)
for q in range(1,n_):
    if st[q,2]<330 and st[q,3]<330:lin[lb==q]=0          # tira pontinho solto
zona=np.clip((Z-.50)/.10,0,1)*np.clip((1.76-Z)/.14,0,1);lin*=(zona>.02);forca=np.clip(1.25-D*.62,.16,1)*zona**.7
# nome
im=Image.new('L',(W,H),0);dr=ImageDraw.Draw(im);ft=ImageFont.truetype('/tmp/claude-0/s/699197924864/scratchpad/bm/fo/inter-tight-500-normal.ttf',int(.112*H/HT/.72));t='VULKO';esp=.060*W/C;ws=[dr.textlength(c,font=ft) for c in t];x0=W/2-(sum(ws)+esp*7)/2
for c,w in zip(t,ws):dr.text((x0,(1-.33/HT)*H),c,font=ft,fill=255,anchor='lm');x0+=w+esp
nome=np.asarray(im,'f4')/255
E_=np.maximum(lin*forca,nome*.55);cv2.imwrite('emi.png',(np.clip(E_,0,1)*65535).astype('u2'));cv2.imwrite('sulco.png',((1-np.maximum(lin,nome))*65535).astype('u2'))
# distancia ao calor (linhas fortes e nome) para o degelo
fon=((lin*(forca>.2)+nome)>.5).astype('u1');dq=cv2.distanceTransform(cv2.resize(1-fon,(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.DIST_L2,5)*2*(C/W);np.save('quente.npy',cv2.resize(dq,(1536,1024)).astype('f4'))
cv2.imwrite('v.jpg',cv2.resize(E_*255,(1536,1024)))
