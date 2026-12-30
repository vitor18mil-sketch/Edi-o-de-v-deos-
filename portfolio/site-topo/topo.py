import cv2,numpy as np,subprocess,sys,os
from multiprocessing import Pool
W,H,F=1080,1920,30;S='../'
# nome, fonte, fps da fonte, quadro na parada, passo por quadro, tempo parado
ST=[('fone','bm/entrega/barulho_vira_musica.mp4',474,1,1.75),('pizza','ft/cl/39065343.mp4',75,2.75,1.15),('pedacos','mo/entrega/sao_so_pedacos.mp4',557,1,1.2),('fita','entrega_som/estetica_real_21s_som_novo.mp4',371,1,1.15),
    ('pedra','pd/entrega/a_pedra_v3.mp4',289,1,.85),('salao','sb/entrega/salao_real_22s.mp4',432,1,1.3),('freio','po/entrega/oficina_animado_17s.mp4',144,1,.95),('mar','q',1620,1,1.5)]
MINI=dict(fone=472,salao=420,freio=144)                  # primeiro quadro limpo da fonte: antes dele, segura
SW=[.40,.38,.36,.34,.33,.32,.98,.46]                       # rolagem depois de cada parada
PASSA=[('q',1758),('bm/entrega/barulho_vira_musica.mp4',330),('q',330),('mo/entrega/sao_so_pedacos.mp4',312),('pr/entrega/pizza_v4_1080.mp4',84),('q',750),('entrega_som/estetica_animado_22s_som_novo.mp4',560),('mo/entrega/sao_so_pedacos.mp4',345),('pd/entrega/a_pedra_v3.mp4',156),('q',2300)]
T0=[];t=0
for s,w in zip(ST,SW):T0.append(t);t+=s[4]+w
TT=t;N=int(round(TT*F))
ID=[0,1,2,3,4,5,6,17];NC=18                                # posicao de cada parada na tira
def pega(src,ini,fim):
    if src=='q':return [cv2.imread(f'{S}show/q/{i:04d}.jpg') for i in range(ini,fim)]
    p=subprocess.run(['ffmpeg','-v','error','-i',S+src,'-vf',f"select='between(n,{ini},{fim-1})',scale={W}:{H}:flags=lanczos:force_original_aspect_ratio=increase,crop={W}:{H}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return list(np.frombuffer(p,np.uint8).reshape(-1,H,W,3))
def flick(u):                                              # dedo: arranca rapido, freia comprido, passa um tiquinho e volta
    u=np.clip(u,0,1);g=u*u*(3-2*u)*.45+u*.55;return 1-(1-g)**3.4*(1+.0*u)+.022*np.sin(np.pi*np.clip((u-.55)/.45,0,1))*np.clip((u-.55)/.45,0,1)**.3
def dispara(u):                                            # acelera, corre e trava
    u=np.clip(u,0,1);a,b=.34,.80;v=1/(a/3+(b-a)+(1-b)/3)
    if u<a:return v*u**3/(3*a*a)
    if u<b:return v*(a/3+u-a)
    w=1-(u-b)/(1-b);return 1-v*(1-b)*w**3/3
def pos(t):
    for k in range(8):
        a=T0[k]+ST[k][4];d=SW[k];n=(ID[k+1] if k<7 else NC)-ID[k]
        if t<a:return float(ID[k])
        if t<a+d:u=(t-a)/d;return ID[k]+n*(dispara(u) if k==6 else flick(u))
    return float(NC)
def ab(t):                                                 # quanto os cartoes estao recuados (0 tela cheia)
    m=0.
    for k in range(-1,8):
        a=(T0[k]+ST[k][4] if k>=0 else T0[7]+ST[7][4]-TT);d=SW[k];x0,x1=a-.10,a+d+.10;f=min(.16 if k!=6 else .24,d*.5)
        if x0<t<x1:
            e=lambda z:(lambda z:z*z*(3-2*z))(np.clip(z,0,1));m=max(m,e((t-x0)/f)*e((x1-t)/(f*.9))*(1. if k!=6 else 1.75))
    return m
yy,xx=np.mgrid[0:H,0:W].astype('f4');GL=np.exp(-(((xx-W/2)/520)**2+((yy-H/2)/900)**2))[...,None]*np.array([255,54,122],'f4')*.30+np.array([16,10,11],'f4')
MASC={}
def masc(r):
    r=int(r)
    if r not in MASC:
        m=np.zeros((H,W),np.uint8);r_=max(r,0)
        if r_:cv2.rectangle(m,(r_,0),(W-r_,H),255,-1);cv2.rectangle(m,(0,r_),(W,H-r_),255,-1);[cv2.circle(m,c,r_,255,-1,cv2.LINE_AA) for c in((r_,r_),(W-r_-1,r_),(r_,H-r_-1),(W-r_-1,H-r_-1))]
        else:m[:]=255
        MASC[r]=m
    return MASC[r]
C={}
def carta(i,t):
    i%=NC
    if i in ID:
        k=ID.index(i);x=(t-T0[k]+TT/2)%TT-TT/2;s=ST[k];q=int(round(x*F*s[3]))+int(14*s[3]);L=C[k];return L[min(max(q,MINI.get(s[0],0)-int(s[2]-14*s[3]),0),len(L)-1)]
    return C['p'][i-7]
def desenha(t,ref):
    p=pos(t);b=ab(t);z=1-.135*b;gap=52*b;pit=H*z+gap;v=(pos(t+1/120)-pos(t-1/120))*60*pit/1000.;ang=np.clip(-v*.020,-.20,.20)*min(b,1);im=(GL*min(b,1)).copy() if b>0 else np.zeros((H,W,3),'f4');ca,sa=np.cos(ang),np.sin(ang);fo=3000.
    for i in range(int(np.floor(p))-2,int(np.ceil(p))+3):
        y0=(i-p)*pit
        if abs(y0)>pit*1.9:continue
        P=[]
        for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):X=sx*W*z/2;Y=y0+sy*H*z/2;Yr=Y*ca;Z=Y*sa;P.append((W/2+X*fo/(fo+Z),H/2+Yr*fo/(fo+Z)))
        if max(q[1] for q in P)<0 or min(q[1] for q in P)>H:continue
        if b==0 and y0==0:return carta(i,ref).astype('f4')
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32(P));c=cv2.warpPerspective(carta(i,ref),M,(W,H),flags=cv2.INTER_LINEAR if N_>3 else cv2.INTER_CUBIC);m=cv2.warpPerspective(masc(64*min(b,1)),M,(W,H),flags=cv2.INTER_LINEAR)[...,None].astype('f4')/255;im=im*(1-m)+c*m
    return im
N_=1
def quadro(n):
    global N_
    t=n/F;pit=H*.85;ds=abs(pos(t+.55/F)-pos(t))*pit;N_=int(np.clip(ds/11,1,44)) if ds>1.5 else 1
    if N_==1:return desenha(t%TT,t).clip(0,255).astype(np.uint8)
    A=0
    for j in range(N_):A=A+(desenha((t+.55/F*(j+.5)/N_)%TT,t)/255)**2.
    A=A/N_;k=ds*.55/.55/N_
    if k>1.5:                                              # preenche o vao entre as amostras: borrao liso, sem listra
        k1=int(k*1.15)|1;A=cv2.blur(A.astype('f4'),(1,max(k1,3)));A=cv2.blur(A,(1,max(k1,3)))
    return (np.sqrt(A)*255).clip(0,255).astype(np.uint8)
def carrega():
    for k,s in enumerate(ST):
        d=s[4]+SW[k]+.1;C[k]=pega(s[1],int(s[2]-14*s[3]),int(s[2]+d*F*s[3])+2)
        if s[3]!=1:C[k]=C[k]
    C['p']=[pega(s,i,i+1)[0] for s,i in PASSA]
def f1(n):cv2.imwrite(f'fr/{n:04d}.png',quadro(n));return n
if __name__=='__main__':
    cv2.setNumThreads(1);os.makedirs('fr',exist_ok=True);carrega();print('T',round(TT,3),N,[(k,len(v)) for k,v in C.items()],[round(x,2) for x in T0],flush=True)
    L=range(N) if len(sys.argv)<2 else [int(x) for x in sys.argv[1:]]
    with Pool(4) as p:
        for _ in p.imap_unordered(f1,L):pass
