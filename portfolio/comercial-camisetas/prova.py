import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;C=cv2.imread('base.png').astype('f4');A=cv2.imread('alfa.png',0).astype('f4')/255
# borda: cor de dentro, sem o halo claro do fundo antigo
nu=cv2.erode((A>.98).astype('u1'),np.ones((13,13),'u1')).astype('f4');s8=lambda q:cv2.resize(q,None,fx=.25,fy=.25,interpolation=3);b=cv2.GaussianBlur(s8(C*nu[...,None]),(0,0),5)/np.maximum(cv2.GaussianBlur(s8(nu),(0,0),5),1e-3)[...,None];b=cv2.resize(b,C.shape[1::-1]);C=np.where(nu[...,None]>0,C,np.where(A[...,None]>0,b,b))
# tecido: tira o cinza-azulado e traz as dobras que ja estao na imagem um pouco mais para a luz
L=C.mean(2);pano=np.clip((95-L)/30,0,1)[...,None];d=(cv2.GaussianBlur(L*pano[...,0],(0,0),5)/np.maximum(cv2.GaussianBlur(pano[...,0],(0,0),5),.05))
rs=np.random.RandomState(7);tr=rs.normal(0,1,C.shape[:2]).astype('f4');tr=cv2.GaussianBlur(tr,(0,0),sigmaX=1.1,sigmaY=2.2);tr/=tr.std();C=C*(1-pano)+(27+(d-27)*1.35+tr*1.5)[...,None]*np.float32([1.0,.985,1.0])*pano+tr[...,None]*1.2*(1-pano)
def ruido(H,W,s,r):n=r.normal(0,1,(int(H/s)+3,int(W/s)+3)).astype('f4');n=cv2.resize(n,(W,H),interpolation=2);return n/n.std()
def palma(m,x,y,ang,comp,r,lado=1):   # folha de palmeira: talo curvo e foliolos
    P=[];a=ang
    for k in range(60):P.append((x,y,a));x+=np.cos(a)*comp/60;y+=np.sin(a)*comp/60;a+=.009*lado
    for k in range(5,60,3):
        for sg in(-1,1):
            px,py,pa=P[k];l=comp*.34*np.sin(np.pi*(k/60)**.75)+comp*.05;b=pa+sg*(1.05-.55*k/60)+r.uniform(-.06,.06);w=comp*.0135
            t=np.linspace(0,1,9);cx=px+np.cos(b+sg*.0)*l*t;cy=py+np.sin(b)*l*t+l*.10*t**2;n=np.stack([-np.sin(b)*np.ones(9),np.cos(b)*np.ones(9)],1)*(w*np.sin(np.pi*np.clip(t*.92+.06,0,1))**.8)[:,None];q=np.stack([cx,cy],1);cv2.fillPoly(m,[np.int32(np.vstack([q+n,(q-n)[::-1]])*16)],1.,cv2.LINE_AA,4)
    cv2.polylines(m,[np.int32([(p[0],p[1]) for p in P])],False,1.,int(comp*.008)+1,cv2.LINE_AA)
def sol(f=0,sem=3,dx=0,dy=0,z=1.):   # luz de janela com folhas; penumbra maior longe da planta
    r=np.random.RandomState(sem);p=300;S=np.zeros((H+2*p,W+2*p),'f4')
    for x,y,a,c,l in((1330,-60,2.35,1000,-1),(1420,640,2.95,760,-1)):palma(S,p+(x-540)*z+540+dx,p+y*z+dy,a+f,c*z,r,l)
    a=cv2.GaussianBlur(S,(0,0),6*z);b=cv2.GaussianBlur(S,(0,0),15*z);y,x=np.mgrid[0:S.shape[0],0:S.shape[1]].astype('f4');k=np.clip((S.shape[1]-x)/(S.shape[1]*.9),0,1)[...];S=a*(1-k)+b*k;S=S[p:-p,p:-p];y,x=np.mgrid[0:H,0:W].astype('f4')
    u=(x*.80+y*.60)/1000;faixa=lambda c,w,e:1/(1+np.exp(-(w-np.abs(u-c))/e));jan=np.maximum(faixa(.62+dx/2000,.40,.022),faixa(1.36+dx/2000,.24,.030));return np.clip(jan*(1-.80*np.clip(S,0,1)),0,1)
def superficie(r):
    n=ruido(H,W,1.6,r)*.007+ruido(H,W,5,r)*.007+ruido(H,W,22,r)*.006+ruido(H,W,90,r)*.008+ruido(H,W,380,r)*.012
    return np.float32([219,226,239])*(1+n)[...,None]
def cena(esc,cx,cy,g,luz,somb=1.,sem=5):
    r=np.random.RandomState(sem);B=superficie(r);co,se=np.cos(g)*esc,np.sin(g)*esc;ox,oy=C.shape[1]/2,2330;M=np.float32([[co,-se,cx-co*ox+se*oy],[se,co,cy-se*ox-co*oy]])
    q,al=C,A
    if esc<.55:k=.5;q=cv2.resize(C,None,fx=k,fy=k,interpolation=3);al=cv2.resize(A,None,fx=k,fy=k,interpolation=3);M=M@np.float32([[1/k,0,0],[0,1/k,0],[0,0,1]])
    c=cv2.warpAffine(q,M,(W,H),flags=2,borderMode=1);a=cv2.warpAffine(al,M,(W,H),flags=1)
    bl=cv2.GaussianBlur(c,(0,0),1.);c=c+.35*(c-bl)
    D=lambda dx,dy,s:cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),s);k=esc/.28
    O=(1-.42*D(-5*k,7*k,5*k))*(1-.38*D(-15*k,20*k,14*k))*(1-.20*D(-30*k,42*k,34*k))
    F=B*O[...,None]**np.float32([1.10,1.02,.94]);am=np.float32([.745,.755,.785]);di=np.float32([.965,1.02,1.085]);l=luz[...,None];lu=am*(1-l)+di*l
    # preto recebe luz: o sol levanta o tecido e revela as dobras
    lr=np.float32([.86,.83,.82])*(1-l)+np.float32([1.20,1.22,1.26])*l;R=c*lr+l*np.float32([3.5,4.2,5.2])*np.clip((110-c.mean(2,keepdims=True))/60,0,1);claro=np.clip((c.mean(2,keepdims=True)-110)/50,0,1);R=R*(1-claro)+(c*(lu*.5+lu.mean(2,keepdims=True)*.5))*claro
    F=F*lu;F=F*(1-a[...,None])+R*a[...,None];hl=np.maximum(F-250,0);F=F-hl*.8;return F
f=lambda n,t:ImageFont.truetype({'s':'fo/cormorant-garamond-latin-500-normal.ttf','i':'fo/cormorant-garamond-latin-500-italic.ttf','m':'fo/allura-latin-400-normal.ttf','j':'fo/jost-latin-400-normal.ttf'}[n],t)
def esc_(F,itens,somb=.0):
    m=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(m)
    for t,fo,tam,x,y,cor,sp in itens:
        ft=f(fo,tam)
        if sp:
            w=sum(ft.getlength(ch)+sp for ch in t)-sp;xx=x-w/2
            for ch in t:d.text((xx,y),ch,cor,font=ft,anchor='ls');xx+=ft.getlength(ch)+sp
        else:d.text((x,y),t,cor,font=ft,anchor='ms')
    q=np.asarray(m,'f4');a=q[...,3:]/255;return F*(1-a)+q[...,2::-1]*a
MAR=(58,38,30,255);COB=(168,98,62,255);CRE=(255,247,238,255)
if __name__=='__main__':
    # 1 gancho: perto, a luz atravessa a estampa
    a=cena(.86,560,1985,-.10,sol(0,3,-60,60,1.25));y=np.mgrid[0:H,0:W][0].astype('f4');gr=np.clip((860-y)/640,0,1)[...,None]*.0
    a=esc_(a,[('Elegância também veste','s',92,540,400,MAR,0),('camiseta','m',270,540,610,COB,0)])
    b=cena(.285,540,1010,0,sol(0,3,0,0,1.));
    c=cena(.215,540,1060,.0,sol(.03,3,60,-40,1.));c=esc_(c,[('Nova coleção','m',190,540,420,COB,0),('CAMISETAS','s',118,540,560,MAR,16),('preço e tamanhos entram aqui','j',40,540,1475,MAR,0),('NOME DA LOJA','s',64,540,1640-20,MAR,8),('(aqui entra a logo oficial)','j',32,540,1680-6,COB,0)])
    for n,q in(('p1',a),('p2',b),('p3',c)):cv2.imwrite(n+'.png',(q+np.random.RandomState(1).normal(0,1.3,(H,W,1))).clip(0,255).astype('u1'))
    cv2.imwrite('prova.jpg',np.hstack([cv2.resize(cv2.imread(n+'.png'),(720,1280),interpolation=3) for n in('p1','p2','p3')]),[1,93])
