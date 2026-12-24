# 3C comercial narrado do salão (37 s, 120 bpm = 15 quadros por batida). Só filmagem; letras no tempo exato da voz.
import sys,os;AQ=os.path.dirname(os.path.abspath(__file__));os.chdir(AQ+'/../sb');sys.path[:0]=[AQ,'.']
import s3a;from s3a import *;os.chdir(AQ)
from voz_mapa import PAL
N=1110;s3a._bot=functools.lru_cache(1)(lambda:cv2.erode(np.clip(pil(np.zeros((H,W,3),'f4'),'MANDA “LUZ” NA DM',58,1130,np.float32([1,1,1]),'#FFFFFF',99,A=118,px=56)[...,0],0,1),np.ones((3,3))))
C=dict(esp=0,ser=60,fala=105,conv=165,tri=220,mecha=345,prof=420,pente=480,pinc=540,trat=600,espu=630,escova=675,solta=705,duas=750,vira=795,fim=900)
@functools.lru_cache(8)
def ler(d,i):return np.float32(cv2.imread(f'x/{d}/{max(0,i):04d}.jpg'))/255
def limpa(I,x0,y0,x1,y1,k=61,b=25):      # tira a marca clara estampada na capa: abre (erode+dilata) só nessa região escura
    h,w=I.shape[:2];X0,X1,Y0,Y1=int(x0*w),int(x1*w),int(y0*h),int(y1*h);R=I[Y0:Y1,X0:X1];Y=cv2.GaussianBlur(R@L_,(0,0),2);op=cv2.morphologyEx(Y,cv2.MORPH_OPEN,np.ones((k,k)))
    m=cv2.dilate(np.uint8((Y-op)>.045),np.ones((15,15)));f=cv2.GaussianBlur(cv2.morphologyEx(R,cv2.MORPH_OPEN,np.ones((k,k))),(0,0),9);m=cv2.GaussianBlur(np.float32(m),(0,0),5)
    H_,W_=m.shape;q=np.minimum.reduce([np.arange(H_)[:,None]*np.ones((1,W_)),(H_-1-np.arange(H_))[:,None]*np.ones((1,W_)) if y1<1 else np.full((H_,W_),99.),np.arange(W_)[None]*np.ones((H_,1)),(W_-1-np.arange(W_))[None]*np.ones((H_,1))]);m=(m*np.clip(q/b,0,1))[...,None].astype('f4')
    I=I.copy();I[Y0:Y1,X0:X1]=R*(1-m)+f*m;return I
def faixa(I,x,y,w,z,px,py,h=640):        # recorte para um painel da tela tripla
    h0,w0=I.shape[:2];w2=w/z;hh=w*w0*h/W/h0;h2=hh/z;x+=(w-w2)*px;y+=(hh-h2)*py;s=W/(w2*w0);return cv2.warpAffine(I,np.float32([[s,0,-x*w0*s],[0,s,-y*h0*s]]),(W,h),flags=3 if s<1 else 2,borderMode=1)
YP=(0,565,1130,1920)
def painel(n,g):
    h=YP[n+1]-YP[n]
    if n==0:return quente(faixa(ler('hist',8+g),.02,.525,.84,1+.05*g/125,.5,.5,h),1.10)
    if n==1:return quente(faixa(ler('quim',2+g),.02,.17,.84,1+.05*g/125,.55,.5,h),1.08)
    return quente(faixa(ler('quer',45+g),.45,.0,.475,1+.05*g/125,.6,.4,h),1.06)
def base(f):
    k=lambda n:f-C[n]
    if f<60:return quente(jan(limpa(ler('abre',f),.195,.655,.375,.84,101,30),.09,.0,.2966,1+.06*f/60,.55,.5),1.10)
    if f<105:g=k('ser');return quente(jan(limpa(ler('ser',g),.0,.80,1,1),.38,.44,.56,(1+.05*g/45)*soco(g),.5,.4),1.0)
    if f<165:g=k('fala');return quente(jan(ler('fala',g),.04,.06,.92,(1+.05*g/60)*soco(g),.45,.4),1.12)
    if f<220:g=k('conv');return quente(jan(limpa(ler('conv',2+g),.0,.80,1,1),.06,.42,.58,(1+.05*g/55)*soco(g),.5,.4),1.12)
    if f<345:
        g=k('tri');im=quente(jan(limpa(ler('conv',min(124,57+g)),.0,.80,1,1),.06,.42,.58,1.05,.5,.4),1.12)*.35;ent=(220,255,290)
        for n in range(3):
            q=sai_((f-ent[n])/13)
            if q<=0:continue
            P=painel(n,f-ent[n]);h=P.shape[0];v=np.linspace(0,1,h)
            P=P*((1-.60*sm_(v,.40,.95)[:,None]*(1-sm_(np.linspace(0,1,W),.45,.95))[None])[...,None] if n<2 else (1-.66*(sm_(v,.0,.12)*(1-sm_(v,.45,.75)))[:,None]*(1-sm_(np.linspace(0,1,W),.35,.70))[None])[...,None])
            d=int(round(W*(1-q)))*(1 if n%2==0 else -1);y=YP[n]
            if d>=0:im[y:y+h,d:]=P[:,:W-d]
            else:im[y:y+h,:W+d]=P[:,-d:]
            if n:im[y-3:y+3]=im[y-3:y+3]*(1-q)+hx('#F6ECE1')*q
        return im
    if f<420:g=k('mecha');z=1+.05*g/75+.10*sv((f-399)/8);return quente(jan(limpa(ler('exam',g),0,.86,1,1,101,25),.19+.05*g/75,.53,.48,z*soco(g),.6,.35),1.08)
    if f<480:g=k('prof');return quente(jan(ler('prof',g),.0,.04,.94,(1+.05*g/60)*soco(g),.5,.35),1.08)
    if f<540:g=k('pente');return quente(jan(ler('pente',min(59,1+g)),.05,.02,.92,(1+.05*g/60)*soco(g),.5,.45),1.06)
    if f<600:g=k('pinc');return quente(jan(ler('macro',4+g),.27,.0,.2966,(1+.07*g/60)*soco(g),.55,.45),1.14)
    if f<630:g=k('trat');return quente(jan(ler('trat',25+g),.425,.22,.232,(1+.05*g/30)*soco(g),.5,.5),.93)
    if f<675:g=k('espu');return quente(jan(np.float32(1-np.exp(-1.75*ler('agua',2+g)**1.3))*1.0,.0,.0,.98,(1+.05*g/45)*soco(g),.6,.3),.95)
    if f<705:g=k('escova');return quente(jan(ler('escova',45+g),.0,.0,.98,(1+.05*g/30)*soco(g),.5,.3),1.08)
    if f<750:g=k('solta');return quente(jan(limpa(ler('fim',160+g),0,.86,1,1),.03,.24,.76,(1+.05*g/45)*soco(g),.5,.45),1.14)
    if f<795:g=k('duas');return quente(jan(limpa(ler('ri',2+g),.0,.60,1,1),.06,.02,.90,(1+.05*g/45)*soco(g),.45,.4),1.14)
    if f<900:g=k('vira');return quente(jan(limpa(ler('fim',56+g),0,.86,1,1),.03,.26,.74,(1+.07*g/105)*soco(g),.5,.35),1.16)
def L(*ls):     # monta as linhas pelo número da palavra na narração
    return [[(PAL[abs(i)][0],PAL[abs(i)][1]-2,int(o)) for i,o in l] for l in ls]
def rotp(im,n,ws,f,fim,y):
    x=72
    for t,k0,it in ws:
        im=pal(im,t,84,x,y,f-k0,fim-k0,it=it,c='#F0BE82' if it else '#FBF3E8');x+=M.lgp(t,84,it)+22
    return im
TX=[(60,[[(p,k-40,i) for p,k,i in l] for l in L([(0,0),(1,0),(2,0),(3,0)],[(4,0),(5,1)])],57),(105,L([(6,0),(7,0)],[(8,0),(9,1),(10,1)]),102),(220,L([(11,0),(12,0),(13,0)],[(14,0),(15,0),(16,1)]),216),(420,L([(29,0),(30,0),(31,0)],[(32,0),(33,0),(34,1)]),416),
(480,L([(35,0),(36,0)],[(37,1)]),477),(540,L([(38,0),(39,0)],[(40,0),(41,1)]),536),(599,L([(42,1),(43,0)],[(44,0),(45,0),(46,0)]),595),(664,L([(47,1)],[(48,0)]),660),(705,L([(49,0),(50,0),(51,0)],[(52,0),(53,0),(54,0)]),702),(750,L([(55,1)],[(56,0),(57,0)]),746),(795,L([(58,0),(59,0),(60,0)],[(61,0),(62,1)]),791),(PAL[68][1]-3,L([(63,0),(64,0),(65,0)],[(66,0),(67,1)]),PAL[68][1]-6),(900,L([(68,0),(69,1)]),896)]
def legenda(im,f):       # no máximo duas linhas, sempre abaixo do rosto
    im=esc(im,.62,.52,.76)
    for a,ls,fim in TX:
        if f<a:
            s0=112 if len(ls)>1 else 150;w=lambda s_:max(sum(M.lgp(a_,s_,b)+s_*.25 for a_,_,b in l)-s_*.25 for l in ls)
            while w(s0)>833:s0-=2
            return frase(im,ls,f,fim,y=1385-(len(ls)-1)*s0*1.08,s=s0,le_=1.08)
def final(f):
    k=f-900;fundo=np.broadcast_to(hx('#E9D6C6'),(H,W,3))*(1.03-.13*np.clip(((Xg-.5)**2*2+(Yg-.30)**2*1.2),0,1))[...,None];I=brilho(quente(jan(limpa(ler('fim',min(239,100+int(k*.66))),0,.86,1,1),.03,.26,.74,1.07+.05*k/210,.5,.35),1.16),1,k+105)
    q=sai_(k/16);a,o=janela();s=1.56-.56*q;a=cv2.warpAffine(a,np.float32([[s,0,540*(1-s)],[0,s,480*(1-s)]]),(W,H),flags=1,borderMode=1)[...,None] if s>1.001 else a
    e=.64*s;I2=cv2.warpAffine(I,np.float32([[e,0,540-e*540],[0,e,480-e*735+105*sv((k-95)/75)]]),(W,H),flags=3,borderMode=1);im=fundo*(1-a)+I2*a;lo=sv((k-8)/14);im=im*(1-o*lo*.9)+hx('#B9793F')*o*lo*.9
    p=lambda i:PAL[i][1]-900-3;E_='#2A1712';x=W/2;im=seco(im,'STUDIO',40,x+8,862,k-6,E_,0,700,'mon.ttf',16);im=seco(im,'Luz & Fio',160,x,1004,k-8,'#9A5626',1,dur=16)
    im=pil(im,'MANDA “LUZ” NA DM',58,1130,CAF,'#FBF3E8',k-p(74),A=118,px=56);im=seco(im,'e agenda a sua avaliação.',50,x,1272,k-p(78),E_,0,600,'mon.ttf');im=reluz(im,(k-168)/22);return marca_clara(im,k-60)
_b=None
def brilho(im,a,k):      # na palavra "luz" (quadro 795+k) entra luz quente no quadro inteiro: tratamento único, sem máscara no cabelo
    k0=PAL[69][1]-795-6;u=sv((k-k0)/30)*a
    if u<=0:return im
    p=np.exp(-(((xx-1010)/760)**2+((yy-120)/900)**2))[...,None];q=im*(1+u*(1-.75*sm_(cv2.GaussianBlur(im@L_,(0,0),5),.38,.80))[...,None]*(np.float32([.0,.06,.11])+p*np.float32([.08,.22,.34])))+u*p*np.float32([.012,.035,.06]);return np.where(q>.8,.8+.2*np.tanh((q-.8)/.25),q)
def quadro(f):
    if f>=900:im=final(f)
    else:
        im=np.clip(base(f),0,None);im=brilho(im,1,f-795) if f>=795 else im;im=im*(1-.14*np.clip(((Xg-.5)**2*2.0+(Yg-.48)**2*1.4),0,1)[...,None])
        for n,c0 in C.items():
            if 0<c0<=f<c0+6 and n!='tri':im=im*(1+.07*(1-(f-c0)/6)**2)+OUR*.02*(1-(f-c0)/6)**2
        if 220<=f<345:
            w=lambda i,o=0:(PAL[i][0].strip(','),PAL[i][1]-2,o)
            im=rotp(im,0,[w(17),w(18),w(19,1)],f,341,515);im=rotp(im,1,[w(20),w(21),w(22,1)],f,341,1080)
            im=rotp(im,2,[('o que você',PAL[24][1]-2,0)],f,341,1290);im=rotp(im,2,[w(27),('ver',PAL[28][1]-2,1)],f,341,1382)
        else:im=legenda(im,f)
    im=halo(im,.10,.74) if f<900 else im;im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.80)
    return np.uint8(np.clip(grao(im,f,.008),0,1)*255+.5)
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for f in([int(x) for x in sys.argv[2:]] if sys.argv[2]!='p' else range(int(sys.argv[3]),int(sys.argv[4]))):
        if not os.path.exists(f'{o}/{f:04d}.jpg'):cv2.imwrite(f'{o}/{f:04d}.jpg',quadro(f),[1,96])
