# 3C v2: 1 s do resultado na abertura, cartão final de 3,5 s com tudo junto, cabelo do resultado com um pouco mais de contraste e brilho
# quadro novo n: 0-29 resultado | 30-929 = quadro n-30 da v1 | 930-989 "Studio Luz & Fio" sobre o cabelo | 990-1094 cartão final
from s3c import *
import s3c as S
N2=1095
def fio(im):          # contraste local e brilho num tratamento único; a pele clara quase não recebe
    Y=im@L_;vz=cv2.GaussianBlur(Y,(0,0),14);esc_=1-sm_(vz,.30,.58);det=np.clip(Y-cv2.GaussianBlur(Y,(0,0),7),-.10,.16)
    g=1+esc_*(1.35*det/np.maximum(Y,.12)*.55+.10*sm_(Y,.10,.34));return im*np.clip(g,.80,1.40)[...,None]*(1+esc_[...,None]*sm_(Y,.10,.40)[...,None]*np.float32([-.01,.015,.05]))
def pele(im):         # segura só as altas luzes da pele, mantendo a textura e devolvendo um pouco de cor
    Y=im@L_;B=cv2.GaussianBlur(Y,(0,0),5);w=sm_(B,.62,.86)*sm_(im[...,2]-im[...,0],.01,.06)
    a=.65;N=np.where(B>a,a+.25*np.tanh((B-a)/.34),B);g=1-w*(1-N/np.maximum(B,1e-3));o=im*g[...,None];y=(o@L_)[...,None];return y+(o-y)*(1+.18*w[...,None])
def vin(im):return im*(1-.14*np.clip(((Xg-.5)**2*2.0+(Yg-.48)**2*1.4),0,1)[...,None])
def selo(im):return pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.80)
_b0=S.base
def base2(f):
    im=_b0(f);return pele(fio(np.clip(im,0,None))) if f>=705 else im
S.base=base2
def abre(n):          # sorriso e cabelo pronto, com a mesma luz quente do fim
    im=quente(jan(limpa(ler('fim',128+n),0,.86,1,1),.0,.17,.86,1.02+.05*n/30,.5,.35),1.13);im=brilho(fio(np.clip(im,0,None)),.75,105);im=vin(im)
    return selo(halo(esc(im,.45,.60,.80),.10,.74))
def marca_(n):        # "Studio Luz e Fio" dito sobre o cabelo
    k=n-930;im=quente(jan(limpa(ler('fim',1+k),0,.84,1,1),.03+.03*k/60,.19,.86,(1+.04*k/60)*soco(k),.55,.3),.96);im=brilho(fio(np.clip(im,0,None)),.8,105);im=vin(im)
    im=im*(1+.07*(1-k/6)**2)+OUR*.02*(1-k/6)**2 if k<6 else im;im=esc(im,.62,.52,.76)
    f0=PAL[70][1]+30-930-3;im=pal(im,'Studio',84,72,1274,k-f0,99,it=0,c='#FBF3E8');im=pal(im,'Luz & Fio',142,72,1392,k-(PAL[71][1]+30-930-3),99,it=1,c='#F0BE82');return selo(halo(im,.10,.74))
def cartao(n):        # marca, chamada e assinatura entram juntas
    k=n-990;fundo=np.broadcast_to(hx('#E9D6C6'),(H,W,3))*(1.03-.13*np.clip(((Xg-.5)**2*2+(Yg-.30)**2*1.2),0,1))[...,None]
    I=brilho(fio(np.clip(quente(jan(limpa(ler('fim',84+k),0,.86,1,1),.03,.26,.74,1.07+.05*k/105,.5,.35),1.16),0,None)),1,105)
    q=sai_(k/11);a,o=janela();s=1.30-.30*q;a=cv2.warpAffine(a,np.float32([[s,0,540*(1-s)],[0,s,480*(1-s)]]),(W,H),flags=1,borderMode=1)[...,None] if s>1.001 else a
    e=.64*s;I2=cv2.warpAffine(I,np.float32([[e,0,540-e*540],[0,e,480-e*735+80*sv((k-72)/45)]]),(W,H),flags=3,borderMode=1);im=fundo*(1-a)+I2*a;im=im*(1-o*q*.9)+hx('#B9793F')*o*q*.9
    E_='#2A1712';x=W/2;j=k-1;im=seco(im,'STUDIO',40,x+8,862,j,E_,0,700,'mon.ttf',16);im=seco(im,'Luz & Fio',160,x,1004,j,'#9A5626',1,dur=12)
    im=pil(im,'MANDA “LUZ” NA DM',58,1130,CAF,'#FBF3E8',j,A=118,px=56);im=seco(im,'e agenda a sua avaliação.',50,x,1272,j,E_,0,600,'mon.ttf');im=reluz(im,(k-52)/22);return selo(marca_clara(im,j))
def quadro2(n):
    if 30<=n<930:return quadro(n-30)
    im=abre(n) if n<30 else marca_(n) if n<990 else cartao(n);return np.uint8(np.clip(grao(im,n,.008),0,1)*255+.5)
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for n in([int(x) for x in sys.argv[2:]] if sys.argv[2]!='p' else range(int(sys.argv[3]),int(sys.argv[4]))):
        if not os.path.exists(f'{o}/{n:04d}.jpg'):cv2.imwrite(f'{o}/{n:04d}.jpg',quadro2(n),[1,96])
