import sys;A2=sys.argv;sys.argv=['x','x','0'];from monta import *;import monta;sys.argv=A2
from mapa2 import *
for n in('volante','volta','roda','parte','atras','painel','oficina','oficina2'):MM[n]=json.load(open(f'ex/{n}/m.json'))
LEG=[];i=0
for li,de,y,s in BL:
    n=sum(li);w=PAL[i:i+n];i+=n;L=[];j=0
    for q in li:L.append([(w[j+a][0].upper(),w[j+a][1],(j+a) in de) for a in range(q)]);j+=q
    LEG.append([L,w[0][1],w[-1][2],y,s])
for a,b in zip(LEG,LEG[1:]):a.append(min(a[2]+16,b[1]-3))
LEG[-1].append(FIM)
for l in LEG:                                                       # bloco não passa do corte da cena
    for c in(76,153,196,233,272,306,467,510,578,646,697,748):
        if l[1]+6<c<l[5] or (l[2]-4<=c<l[5]):l[5]=min(l[5],c)
def legenda(im,f):
    for L,a,b,y,s,e in LEG:
        if not s or f<a-3 or f>=e:continue
        o=cl((f-e+4)/4) if e<b+15.5 or 1 else 0;esp=s*.20;es=[min(1.,(936 if y<800 else 850)/(sum(lg(t,s) for t,_,_ in l)+esp*(len(l)-1))) for l in L]
        im=escurece(im,y+(len(L)-1)*s*.5-s*.35,s*1.0+len(L)*s*.62,.55*cl((f-a+3)/6)*(1-o))
        for j,l in enumerate(L):
            z=int(s*es[j]);X=76;Y=y+j*s*.98
            for t,f0,d in l:
                k=f-f0+3;w=lg(t,z)
                if k>0:im=poe(im,sombra_t(t,z),mat(X,Y+5,.5,0,120,z*ASC+60),.85*cl(k/5)*(1-o));im=linha(im,t,z,X,Y,k,None if o==0 else k-1-3*o,LA if d else BR,dur=7)
                X+=w+esp*es[j]
    return im
def luzletra(im,l,y,s,k,x=76):
    """letreiro aceso: pisca duas vezes e firma"""
    if k<=0:return im
    a=[.0,.9,.15,.1,1.,.5,1.][k] if k<7 else 1.;o=np.zeros((H,W,3),'f4');z=im
    for j,(t,c) in enumerate(l):
        q=min(s,cabe(t,930));z=poe(z,sombra_t(t,q),mat(x,y+j*s*.95+4,.5,0,120,q*ASC+60),.8);z=poe(z,tx(t,q,c),mat(x,y+j*s*.95,.5,0,60,q*ASC),.25+.75*a);o=poe(o,tx(t,q,c),mat(x,y+j*s*.95,.5,0,60,q*ASC))
    b=cv2.resize(o,(W//4,H//4),interpolation=3);b=cv2.resize(G(b,7)*.35+G(b,30)*.65,(W,H));return z+b*a*.8
def corte(im,k,f=.12):return soco(im,k,f,7)
def quadro2(f):
    av=AV
    if f<76:
        k=f;im=grade(filme('volante',k,.95,1.02+.10*k/76,.6,.3),1.55,.9,1.12);im=luz(im,-.2+k/76*1.5,.35,.25);im=corte(im,k,.16)
    elif f<153:
        k=f-76;im=grade(filme('parte',k,.6,1.+.10*k/77,.45,.42),1.5,.9,1.12);tr=2.5*cl(k/8);im=cv2.warpAffine(im,np.float32([[1.014,0,-7.5+tr*np.sin(k*3.7)],[0,1.014,-13+tr*np.sin(k*2.9)]]),(W,H),borderMode=2);im=corte(im,k);im=onda(im,min(k+1,60) if k<62 else k+2,420,150)
    elif f<196:k=f-153;im=grade(filme('atras',k,1.,1.02+.10*k/43,.5,.3),1.45,.75,1.12);im=corte(im,k,.16)
    elif f<233:k=f-196;im=grade(filme('painel',k,1.,1.+.12*k/37,.4,.6),1.15,1.,1.05)*.72;im=corte(im,k,.16)
    elif f<272:k=f-233;im=grade(filme('roda',k,1.,1.18-.10*k/39,.5,.45),1.25,.7,1.12)*.85;im=corte(im,k,.16)
    elif f<306:
        k=f-272;im=grade(filme('oficina',k,1.,1.16-.12*sai(k/34),.6,.35),1.6,.95,1.12);im=im+max(0,1-k/6)**2*.7*np.float32([1,.93,.85]);im=escurece(im,1160,320,.6);im=luzletra(im,[('OFICINA',BR),('PONTO CERTO',LA)],1170,200,k-3);im=simbolo(im,118,880,46,k-1,hx(LA),BRANCO);im=corte(im,k,.2)
    elif f<467:
        k=f-306;p=f'ex/fone2/{k:04d}.jpg'
        while not os.path.exists(p):k-=1;p=f'ex/fone2/{k:04d}.jpg'
        im=lin(p);im=grade(im,1.02,.95,1.05);im=corte(im,f-306,.12)
    elif f<510:
        k=f-467;j=int(k>21);u=k-22*j
        im=grade(foto('30470930',1090,0,1200,u,22,1.,1.12,(.35,.62,.4,.12),(1.5,-.8)),.98,.9,1.1) if j==0 else grade(foto('6870299',1290,0,2160,u,22,1.14,1.,(.35,.33,.35,.10),(-1.2,.8),(60,0)),1.12,.92,1.12)
        im=luz(im,-.2+u/22*1.6,.5,.15);im=corte(im,u,.16)
    elif f<578:
        k=f-510;a=tres('p3',k*40/68);im=poeirinha(grade(fundo_of(k,60,30,.8)*(1-a[...,3:])+a[...,:3],1.15,.95,1.1),f);im=luz(im,-.3+k/68*1.7,.6,.15);im=corte(im,k);av=AV3
    elif f<646:k=f-578;im=grade(filme('volta',k,.6,1.+.08*k/68,.4,.4),1.12,1.,1.1);im=corte(im,k)
    elif f<697:k=f-646;im=grade(filme('mec',k,1.,1.02+.08*k/51,.5,.35,t0=14),1.4,.85,1.12);im=corte(im,k)
    elif f<748:
        k=f-697;im=grade(foto('34277926',960,0,1200,k,51,1.,1.16,(.42,.45,.33,.12),(-1.,.8)),.95,.8,1.12);im=luz(im,-.2+k/51*1.5,.5,.16);im=im*(1-.62*sm(Yg,.36,.6)[...,None]);im=luzletra(im,[('OFICINA',BR),('PONTO CERTO',LA)],1170,200,k-5);im=simbolo(im,118,880,46,k-3,hx(LA),BRANCO);im=corte(im,k,.2)
    else:
        k=f-748;im=grade(filme('oficina2',k,.98,1.+.10*k/152,.6,.3),1.6,.95,1.1);im=corte(im,k,.16);im=escurece(im,300,120,.4);im=escurece(im,1090,330,.6)
        im=simbolo(im,108,316,33,k-2,hx(LA),BRANCO);im=linha(im,'OFICINA PONTO CERTO',52,158,334,k-3,None,BR,wd=100)
        w={p[0].upper():p[1]-748 for p in PAL[-7:]};im=tit(im,[('CHAMA NO',BR)],k-w['CHAMA']+3,None,y=950,s=185);im=tit(im,[('WHATSAPP',LA)],k-w['WHATSAPP']+3,None,y=1125,s=185)
        im=pilula(im,'AGENDA SUA REVISÃO',62,76,1264,k-w['AGENDA']+3,hx('#FF4A1C'),BR,'e',px=36,py=24,w=900,wd=88);im=marca(im,k-86)
    im=legenda(im,f);return np.uint8(np.clip(avisa(grao(vinheta(halo(im)),f),av),0,1)*255+.5)
if __name__=='__main__':
    d=sys.argv[1];a=sys.argv[2:];os.makedirs(d,exist_ok=True)
    for f in(range(int(a[1]),FIM,int(a[2])) if a[0]=='p' else [int(x) for x in a]):
        o=f'{d}/{f:04d}.jpg'
        if a[0]=='p' and os.path.exists(o):continue
        cv2.imwrite(o,quadro2(f),[1,96])
