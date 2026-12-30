# brilho da brasa + letra + aviso. Quatro quadros em tamanho cheio e uma folha
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
F='/tmp/claude-0/s/699197924864/scratchpad/bm/fo/inter-tight-%s-normal.ttf';OS=(242,233,220);BR=(255,140,70)
def ft(p,t):return ImageFont.truetype(F%p,t)
def brilho(a):
    a=a.astype('f4')/255;b,g,r=a[...,0],a[...,1],a[...,2];m=np.clip((r-b-.22)*2.2,0,1)[...,None];l=(a**2.2)*m;h=0
    for s,k in((5,.50),(16,.22),(60,.12)):h=h+cv2.GaussianBlur(l,(0,0),s)*k
    h*=np.array([.35,.75,1.15],'f4');o=(a**2.2+h);return (np.clip(o,0,1)**(1/2.2)*255+.5).astype('u1')
def esp(d,xy,t,f,c,e,an='l'):
    w=sum(d.textlength(q,font=f)+e for q in t)-e;x=xy[0]-(w/2 if an=='m' else w if an=='r' else 0)
    for q in t:d.text((x,xy[1]),q,font=f,fill=c,anchor='ls');x+=d.textlength(q,font=f)+e
def termo(d,x,y,rot,v,c,an='l'):
    esp(d,(x,y),rot,ft(500,25),(*OS,205),2.5,an);d.text((x,y+70),v,font=ft(300,74),fill=c,anchor=an+'s')
for m in 'BDCA':
    im=Image.fromarray(brilho(cv2.imread(f'f_{m}.png'))[...,::-1]).convert('RGBA');d_=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(d_)
    if m=='B':d.text((540,265),'Ainda tá quente?',font=ft(300,96),fill=OS,anchor='ms');termo(d,72,1010,'LÁ FORA','−38°',OS);termo(d,1008,1010,'AQUI DENTRO','?',(*BR,255),'r')
    if m=='D':
        for y,t1,t2,px in((800,'Parede dupla','de aço',549),(1130,'Vazio no meio:','o calor não sai',530)):
            d.line([(px,y-14),(700,y-14)],fill=(*OS,235),width=2);b=Image.new('L',(128,128),0);ImageDraw.Draw(b).ellipse([8,8,119,119],fill=255);b=b.resize((16,16),Image.LANCZOS);d_.paste(Image.new('RGBA',(16,16),(*OS,255)),(px-8,y-22),b);d.text((716,y),t1,font=ft(500,42),fill=OS,anchor='ls');d.text((716,y+50),t2,font=ft(300,42),fill=OS,anchor='ls')
    if m=='A':d.text((540,215),'Ainda.',font=ft(300,120),fill=OS,anchor='ms')
    esp(d,(540,1838),'projeto demonstrativo • marca fictícia',ft(500,25),(*OS,215),1.,'m')
    Image.alpha_composite(im,d_).convert('RGB').save(f'p_{m}.png')
im=[cv2.resize(cv2.imread(f'p_{m}.png'),(810,1440),interpolation=cv2.INTER_AREA) for m in 'BCDA'];g=np.full((1440,14,3),12,'u1');l=[]
for q in im:l+=[q,g]
cv2.imwrite('folha.jpg',np.hstack(l[:-1]),[1,93])
