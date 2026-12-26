# Aquario com agua-viva fluorescente. Tudo em codigo, em loop de T segundos.
# cena.py pasta escala amostras quadro_ini quadro_fim passo
import bpy,sys,os,math,numpy as np
from mathutils import Vector
OUT,ESC,AM,A0,A1,PS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),*map(int,sys.argv[4:7])
FPS,T=24,6;NF=FPS*T;TAU=2*np.pi
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection;D=bpy.data;rng=np.random.default_rng(3)
LX,LY,LZ,AG=.46,.70,1.36,1.255      # meio tanque, fundo, altura, nivel da agua
CAMY=-2.45
# ---------- materiais: toda coisa dentro da agua passa pela nevoa azul
def rampa(N,v,L):
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position,e[0].color=L[0][0],(*L[0][1],1);e[1].position,e[1].color=L[-1][0],(*L[-1][1],1)
    for p,c in L[1:-1]:q=e.new(p);q.color=(*c,1)
    r.id_data.links.new(v,r.inputs[0]);return r.outputs[0]
def conta(N,op,a,b=None):
    m=N.new('ShaderNodeMath');m.operation=op
    for i,x in enumerate((a,b)):
        if x is None:continue
        if isinstance(x,(int,float)):m.inputs[i].default_value=x
        else:m.id_data.links.new(x,m.inputs[i])
    return m.outputs[0]
NEV=[(0,(.0035,.010,.042)),(.35,(.004,.028,.085)),(.75,(.008,.085,.17)),(1,(.03,.21,.30))]
def nevoa(N,dens=1.15):
    cd=N.new('ShaderNodeCameraData');z=conta(N,'MAXIMUM',conta(N,'SUBTRACT',cd.outputs['View Z Depth'],-CAMY),0);f=conta(N,'SUBTRACT',1,conta(N,'EXPONENT',conta(N,'MULTIPLY',z,-dens)))
    g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');N.id_data.links.new(g.outputs['Position'],s.inputs[0]);return f,rampa(N,conta(N,'DIVIDE',s.outputs[2],AG),NEV)
def novo(n):m=D.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;N.clear();o=N.new('ShaderNodeOutputMaterial');return m,N,m.node_tree.links,o.inputs[0]
def solido(n,cor=None,rug=.7,emis=0,trans=0,esc=8,var=.25,bump=.3,spec=.3):
    m,N,L,out=novo(n);b=N.new('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=rug;b.inputs['Specular IOR Level'].default_value=spec
    if cor is None:at=N.new('ShaderNodeAttribute');at.attribute_name='cor';c=at.outputs[0]
    else:
        tc=N.new('ShaderNodeTexCoord');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=esc;t.inputs['Detail'].default_value=7;L.new(tc.outputs['Object'],t.inputs[0]);k=np.array(cor);c=rampa(N,t.outputs[0],[(.3,tuple(k*(1-var*2))),(.7,tuple(np.minimum(k*(1+var*2),1)))])
        if bump:bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.01;L.new(t.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    L.new(c,b.inputs['Base Color'])
    if emis:L.new(c,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emis
    sh=b.outputs[0]
    if trans:t2=N.new('ShaderNodeBsdfTranslucent');L.new(c,t2.inputs[0]);mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=trans;L.new(sh,mx.inputs[1]);L.new(t2.outputs[0],mx.inputs[2]);sh=mx.outputs[0]
    f,nc=nevoa(N);e=N.new('ShaderNodeEmission');L.new(nc,e.inputs[0]);mx=N.new('ShaderNodeMixShader');L.new(f,mx.inputs[0]);L.new(sh,mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],out);return m
def luzente(n,forca,opaco=.12,borda=1.6,exp=2.2):
    # corpo de gelatina: transparente no meio, aceso na borda; cor e brilho por vertice
    m,N,L,out=novo(n);at=N.new('ShaderNodeAttribute');at.attribute_name='cor';lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;fr=conta(N,'POWER',lw.outputs['Facing'],exp);f,_=nevoa(N,.8)
    st=conta(N,'MULTIPLY',conta(N,'MULTIPLY',conta(N,'ADD',conta(N,'MULTIPLY',fr,borda),.38),forca),conta(N,'SUBTRACT',1,f));e=N.new('ShaderNodeEmission');L.new(at.outputs[0],e.inputs[0]);L.new(st,e.inputs[1]);t=N.new('ShaderNodeBsdfTransparent');v=conta(N,'SUBTRACT',1,conta(N,'MULTIPLY',conta(N,'ADD',fr,.25),opaco));cc=N.new('ShaderNodeCombineColor');[L.new(v,cc.inputs[i]) for i in range(3)];L.new(cc.outputs[0],t.inputs[0])
    a=N.new('ShaderNodeAddShader');L.new(e.outputs[0],a.inputs[0]);L.new(t.outputs[0],a.inputs[1]);L.new(a.outputs[0],out);return m
def malha(n,V,F,m,cor=None,suave=True):
    V=np.asarray(V,float).reshape(-1,3);me=D.meshes.new(n);F=np.asarray(F,np.int32);k=F.shape[1];me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32));me.update()
    me.polygons.foreach_set('use_smooth',[suave]*len(F));me.materials.append(m)
    if cor is not None:pinta(me,cor)
    o=D.objects.new(n,me);C.objects.link(o);return o
def pinta(me,c):
    if 'cor' not in me.attributes:me.attributes.new('cor','FLOAT_COLOR','POINT')
    a=me.attributes['cor']
    if len(a.data)!=len(c):print('TAM',me.name,len(a.data),len(c),len(me.vertices),flush=True)
    a.data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype(np.float32).ravel())
def move(o,V):
    V=np.asarray(V,np.float32).reshape(-1,3)
    if len(V)!=len(o.data.vertices):raise ValueError((o.name,V.shape,len(o.data.vertices)))
    o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());o.data.update()
def gf(a,b,fecha=False):
    r,c=np.mgrid[0:a-1,0:b if fecha else b-1];d=(c+1)%b;return np.stack([r*b+c,r*b+d,(r+1)*b+d,(r+1)*b+c],-1).reshape(-1,4)
def junta(L):
    V=[];F=[];n=0
    for v,f in L:V.append(v.reshape(-1,3));F.append(f+n);n+=V[-1].shape[0]
    return np.concatenate(V),np.concatenate(F)
def tubo(P,R,l=6):
    # P (...,n,3): tubo fino ao longo de P
    t=np.gradient(P,axis=-2);t/=np.linalg.norm(t,axis=-1,keepdims=True)+1e-9;a=np.cross(t,np.array([.13,1,.05]));a/=np.linalg.norm(a,axis=-1,keepdims=True)+1e-9;b=np.cross(t,a);g=np.arange(l)/l*TAU;return P[...,None,:]+R[...,None,None]*(a[...,None,:]*np.cos(g)[:,None]+b[...,None,:]*np.sin(g)[:,None])
# ---------- agua-viva
class Agua_viva:
    def __init__(s,cen,R,fase,matiz,sem,nt=34,per=2.0,comp=1.0,det=1.0):
        s.c=np.array(cen);s.R=R;s.f=fase;s.per=per;r=np.random.default_rng(sem);s.nu,s.nv=int(64*det),int(192*det);s.nt=nt;s.comp=comp
        s.u=np.linspace(0,1,s.nu)[:,None];s.v=(np.arange(s.nv)/s.nv*TAU)[None];s.inc=np.array([r.uniform(-.12,.12),r.uniform(-.1,.1)])
        A,B,E=[np.array(k) for k in matiz];u,v=s.u,s.v
        can=np.abs(np.cos(v*8))**14*np.clip(u*1.6-.15,0,1);fino=np.abs(np.cos(v*24+.6*np.sin(u*9)))**8*np.clip(u-.45,0,1)*1.1;mar=np.exp(-((u-1)/.055)**2)*1.7;pint=np.clip(np.sin(v*31+u*9)*np.sin(u*47+np.sin(v*5)*2)-.72,0,1)*3*(u<.8)
        base=.16+.30*np.exp(-(u/.35)**2);k=lambda x,c:x[...,None]*c
        uu=np.broadcast_to(u,(s.nu,s.nv));cor=k(np.broadcast_to(base,uu.shape),A*(1-.0))+k(can*.9+fino*.45,B)+k(np.broadcast_to(mar,uu.shape),E)+k(pint*.6,E)
        s.sino=malha('sino',np.zeros((s.nu*s.nv,3)),gf(s.nu,s.nv,True),MG,cor.reshape(-1,3))
        s.gon_t=np.linspace(-2.35,2.35,40);n=4;q=np.tile((B*1.0+E*.12)*1.5,(n*40*8,1));s.gon=malha('gon',np.zeros((n*40*8,3)),np.concatenate([gf(40,8,True)+i*320 for i in range(n)]),MG2,q)
        s.ns=70;s.th=np.sort(r.uniform(0,TAU,nt));s.L=R*r.uniform(2.6,4.8,nt)*comp;s.ph=r.uniform(0,TAU,(nt,3));w=np.linspace(0,1,s.ns);ct=(E*(1-w)[:,None]**.7*1.25+A*(w[:,None]*.5+.10));s.tent=malha('tent',np.zeros((nt*s.ns*5,3)),np.concatenate([gf(s.ns,5,True)+i*s.ns*5 for i in range(nt)]),MT,np.tile(np.repeat(ct,5,0),(nt,1)))
        s.na,s.ma,s.wa=6,220,15;w=np.linspace(0,1,s.ma);x=np.abs(np.linspace(-1,1,s.wa));cb=((B*.85+A*.12)[None,None]*(1-.75*w)[:,None,None]+E*(x**3*(1-w[:,None])**.6)[...,None]*1.0);s.bra=malha('braco',np.zeros((s.na*s.ma*s.wa,3)),np.concatenate([gf(s.ma,s.wa)+i*s.ma*s.wa for i in range(s.na)]),MB,np.tile(cb.reshape(-1,3),(s.na,1)));s.pb=r.uniform(0,TAU,(s.na,3))
        l=D.lights.new('lj','POINT');l.color=tuple(np.clip(A*.6+B*.6,0,1));l.shadow_soft_size=R*.6;s.luz=D.objects.new('lj',l);C.objects.link(s.luz)
        for o in(s.sino,s.gon,s.tent,s.bra):o.visible_shadow=False;o.visible_diffuse=False
    def pulso(s,t):
        # contracao rapida, soltura lenta
        p=((t/s.per+s.f)%1.0);return np.where(p<.30,.5-.5*np.cos(np.pi*p/.30),.5+.5*np.cos(np.pi*(p-.30)/.70))
    def alt(s,t):return s.R*(.34*np.sin(TAU*(t/s.per+s.f)-1.9)+.10*np.sin(TAU*t/T+s.f*9))*.55
    def eixo(s,t):
        t=np.asarray(t,float);return np.stack([s.c[0]+s.R*.34*np.sin(TAU*t/T+s.f*5),s.c[1]+s.R*.2*np.cos(TAU*t/T+s.f*3),s.c[2]+s.alt(t)+.25*s.R*np.sin(TAU*t/T+1+s.f*7)],-1)
    def borda(s,u,v,t):
        q=s.pulso(t-.16*u);a=u*1.80;lob=1+.030*np.cos(v*16)*np.clip(u*4-3,0,1);r=s.R*np.sin(a)**.92*(1-.36*q*u**1.6)*(1+.05*np.sin(v*3+TAU*t/T)*u**2)*lob
        z=s.R*(.80+.20*q)*np.cos(a)*(1+0*u)-s.R*.10*q*u**3+s.R*.02*np.cos(v*16)*np.clip(u*5-4,0,1);return r,z
    def poe(s,t):
        c=s.eixo(t);ix=s.inc[0]+.10*np.sin(TAU*t/T+s.f*4);iy=s.inc[1]
        def gira(P,k=1):return np.stack([P[...,0]+P[...,2]*ix*k,P[...,1]+P[...,2]*iy*k,P[...,2]-P[...,0]*ix*k],-1)
        r,z=s.borda(s.u,s.v,t);P=np.stack([r*np.cos(s.v),r*np.sin(s.v),np.broadcast_to(z,r.shape)],-1);move(s.sino,(gira(P)+c).reshape(-1,3))
        q=float(s.pulso(t-.05));G=[]
        for i in range(4):
            a0=i*TAU/4+.95;x=.150*s.R*np.cos(s.gon_t);y=.185*s.R*np.sin(s.gon_t);ro=s.R*.40*(1-.20*q);px=(ro-x);P=np.stack([px*np.cos(a0)-y*np.sin(a0),px*np.sin(a0)+y*np.cos(a0),s.R*(.74+.18*q)*np.sqrt(np.clip(1-(px**2+y**2)/(s.R*.86*(1-.12*q))**2,0,1))-s.R*.06],-1);G.append(tubo(P,np.full(40,s.R*.022),8))
        move(s.gon,(gira(np.stack(G))+c).reshape(-1,3))
        # tentaculos: cada ponto repete, com atraso, o que a borda fez
        w=np.linspace(0,1,s.ns)[None];at=1.15*w;tt=t-at;rb,zb=s.borda(np.ones((1,1)),s.th[:,None],tt);cx=s.eixo(np.broadcast_to(tt,(s.nt,s.ns)));cx=cx*(1-0)+0;am=s.R*(.02+.30*w**1.2);o=TAU/T
        fx=am*(np.sin(9*w-3*o*t+s.ph[:,:1])*.55+np.sin(4*w-2*o*t+s.ph[:,1:2])*.6);fy=am*(np.sin(8*w-3*o*t+s.ph[:,1:2])*.5+np.sin(5*w-2*o*t+s.ph[:,2:3])*.55);es=1-.38*w**.6
        P=np.stack([rb*np.cos(s.th[:,None])*es+fx,rb*np.sin(s.th[:,None])*es+fy,np.broadcast_to(zb,fx.shape)*(1-w*.5)-s.L[:,None]*w],-1);P[...,0]+=P[...,2]*0;P=gira(P,.55)+cx
        move(s.tent,tubo(P,np.broadcast_to(s.R*(.0070*(1-w)**.8+.0024),(s.nt,s.ns)),5).reshape(-1,3))
        w=np.linspace(0,1,s.ma);X=np.linspace(-1,1,s.wa);B=[]
        for i in range(s.na):
            a=i*TAU/s.na+.3;p=s.pb[i];tt=t-.95*w;cx=s.eixo(tt);am=s.R*(.03+.34*w**1.3);L=s.R*(2.5+.5*np.sin(i*2.3))*s.comp;ro=s.R*(.13+.10*w);cen=np.stack([ro*np.cos(a)+am*np.sin(6*w-2*o*t+p[0]),ro*np.sin(a)+am*.8*np.sin(5*w-2*o*t+p[1]),s.R*.42-L*w],-1)
            la=a+1.4*w*np.sin(p[2])+.5*np.sin(o*t+p[2]);lar=s.R*(.05+.25*np.sin(np.pi*np.clip(w*1.15+.05,0,1))**.8*(1-w)**.35);d1=np.stack([np.cos(la),np.sin(la),0*la],-1);d2=np.stack([-np.sin(la),np.cos(la),0*la],-1)
            sX=np.tanh(X*2.2);ru=(np.sin(w[:,None]*38+sX*1.3-4*o*t+p[0])+.35*np.sin(w[:,None]*61+sX*2-3*o*t+p[1]))*X**2*.36;ru2=np.cos(w[:,None]*27+sX*1.6-3*o*t+p[1])*X**2*.15;B.append(cen[:,None]+cx[:,None]+(X[None,:,None]*(1+ru2[...,None])*d1[:,None]+ru[...,None]*d2[:,None])*lar[:,None,None]+np.array([0,0,1.])*(ru2*lar[:,None]*.5)[...,None])
        move(s.bra,np.stack(B).reshape(-1,3));s.luz.location=tuple(c+np.array([0,-.03,.1*s.R]));s.luz.data.energy=s.R*s.R*(34+22*q)
MG=luzente('gel',.62,.16,1.7,2.0);MG2=luzente('gonada',.26,.3,1.0,1.5);MT=luzente('tent',.42,.2,.4,1.5);MB=luzente('braco',.62,.12,.7,1.3)
CI,VI,RS=(.02,.30,1.0),(.42,.03,1.0),(1.0,.08,.62)
JS=[Agua_viva((-.03,.30,.845),.165,0,(CI,(.62,.03,1.0),(.05,.85,1.0)),1,30),Agua_viva((.27,.56,.40),.066,.37,(VI,RS,(1.0,.45,.75)),2,22,2.0,.75,.6),Agua_viva((-.31,.60,1.03),.052,.71,(CI,(.05,.8,.75),(.3,1,.8)),5,18,1.5,.75,.6)]
# ---------- peixes
def peixe(alt,comp_cauda,fina,cores):
    # x de 0 (focinho) a 1 (fim da cauda); devolve vertices, faces, cor
    s=np.linspace(0,1,30);xb=s*.76;h=alt*(np.sin(np.pi*np.clip(s*.93+.035,0,1)**.72))**.85+.012*(s>.1)+.022*np.clip(s-.6,0,1)*2;w=h*fina*(1-.35*s);g=np.arange(18)/18*TAU
    B=np.stack([np.repeat(xb[:,None],18,1),w[:,None]*np.cos(g)*np.abs(np.cos(g))**.15,h[:,None]*np.sin(g)+(-.012*np.sin(np.pi*s))[:,None]],-1);L=[(B,gf(30,18,True))];nb=30*18
    def nad(fx,m,n):a,b=np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,n),indexing='ij');L.append((np.stack(fx(a,b),-1),gf(m,n)))
    H=lambda x:np.interp(x,xb,h)
    nad(lambda a,b:(.74+.27*comp_cauda*b*(.62+.6*np.abs(2*a-1)**1.3),0*a+.004*np.sin(a*40)*b,(2*a-1)*(.030+.17*comp_cauda*b**.85)),25,9)
    nad(lambda a,b:(.24+.40*a+.10*b,0*a,(H(.24+.40*a)*.93+b*alt*.62*np.sin(np.pi*np.clip(a*.85+.12,0,1))**.6*(1-.35*a))-.012*np.sin(np.pi*a)),22,6)
    nad(lambda a,b:(.44+.22*a+.10*b,0*a,-(H(.44+.22*a)*.93+b*alt*.55*np.sin(np.pi*np.clip(a*.8+.18,0,1))**.6)-.012),14,6)
    for sg in(-1,1):nad(lambda a,b,sg=sg:(.27+.13*b+.02*a,sg*(np.interp(.27,xb,w)*.9+.085*b*(.6+.4*a)),-.02-.05*b*(1.25-1.6*a)),8,6)
    V,F=junta(L);col=cores(V[:,0],V[:,2],np.arange(len(V))>=nb,alt)
    E=[]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1);e=bpy.context.object;ev=np.array([v.co for v in e.data.vertices]);et=[]
    for p in e.data.polygons:
        q=list(p.vertices);et.append(q if len(q)==4 else q+[q[-1]])
    et=np.array(et);D.objects.remove(e);xo=.105;yo=np.interp(xo,xb,w)*.80
    for sg in(-1,1):
        F=np.concatenate([F,et+len(V)]);V=np.concatenate([V,ev*np.array([.021,.010,.021])*(1+alt)+np.array([xo,sg*yo,alt*.16])]);r=np.hypot(ev[:,0],ev[:,2]);col=np.concatenate([col,np.where(r[:,None]<.66,.004,.75)*np.array([[1,.93,.75]])])
    return V,F,col
def c_laranja(x,z,nad,a):
    k=np.clip((z/a+.6)/1.4,0,1)[:,None];c=np.array([1,.34,.03])*(1-k)+np.array([.95,.10,.015])*k
    f=np.exp(-((x-.25-.02*np.cos(z*30))/.030)**2)+np.exp(-((x-.52)/.028)**2);c=c*(1-np.clip(f*1.25,0,1)[:,None])+np.array([.85,.92,1])*np.clip(f*1.25,0,1)[:,None];c[nad]=np.array([1,.42,.05])*(1-.0)+0*c[nad];b=np.clip((x-.93)/.05,0,1)[:,None];return c*(1-b)+np.array([1,.8,.35])*b
def c_neon(x,z,nad,a):
    c=np.stack([.05+.0*x,.08+0*x,.14+0*x],-1);f=np.exp(-((z/a-.28)/.17)**2)*np.clip(1.25-x*1.1,0,1);c+=f[:,None]*np.array([.02,.95,1.0])*1.3;v=np.exp(-((z/a+.22)/.26)**2)*np.clip((x-.32)*6,0,1)*(x<.78);c+=v[:,None]*np.array([1.0,.05,.10]);c[nad]=np.array([.10,.20,.28]);return c
class Cardume:
    def __init__(s,mod,mat,tam,curvas,hz,A):
        s.V,F,cor=mod;s.nv=len(s.V);s.cv=curvas;s.n=sum(c['n'] for c in curvas);s.tam=tam;s.hz=hz;s.A=A;s.r=np.random.default_rng(len(curvas)*7+s.nv);s.j=s.r.random((s.n,3));s.o=malha('peixes',np.zeros((s.n*s.nv,3)),(F[None]+np.arange(s.n)[:,None,None]*s.nv).reshape(-1,4),mat,np.tile(cor,(s.n,1)))
    def cam(s,c,q):
        # circuito fechado em volta da agua-viva
        q=q+c.get('bal',.02)*np.sin(TAU*q*3+c['f'])/3;a=TAU*q*c.get('s',1)+c['f'];return np.stack([c['x']+c['rx']*np.cos(a)+.02*np.sin(3*a+c['f']),c['y']+c['ry']*np.sin(a),c['z']+c['rz']*np.sin(2*a+c['f']*1.7)+.014*np.sin(5*a)],-1)
    def poe(s,t):
        P=[];k=0
        for c in s.cv:
            for i in range(c['n']):
                q=(i+c['m']*t/T)/c['n'];p=s.cam(c,q);d=s.cam(c,q+.004)-s.cam(c,q-.004);d2=s.cam(c,q+.03)-s.cam(c,q+.022);v=np.linalg.norm(d);d/=v;d2/=np.linalg.norm(d2);vir=np.cross(d,d2)[2]
                X=s.V.copy();x=X[:,0];tm=s.tam*c.get('t',1);bal=s.A*(.10+.9*x**1.7);y=X[:,1]+bal*np.sin(TAU*(x*.95-(s.hz+k%3)*t/T+s.j[k%s.n,0]*0+i*.37))-.9*vir*(x-.3)**2*np.sign(x-.3);pe=np.abs(X[:,1])>.0
                f=-d;la=np.cross((0,0,1),f);la/=np.linalg.norm(la);up=np.cross(f,la);P.append(p+tm*((x-.35)[:,None]*f+y[:,None]*la+X[:,2][:,None]*up));k+=1
        move(s.o,np.concatenate(P))
MP=solido('peixe',None,.32,.10,.12,spec=.6);MN=solido('neon',None,.3,.55,spec=.6)
# n peixes por circuito; em T segundos cada um chega ao lugar do m-esimo seguinte: o loop fecha
K1=Cardume(peixe(.170,1,.50,c_laranja),MP,.108,[dict(x=0,y=.33,rx=.335,ry=.22,z=.60,rz=.050,f=.4,n=5,m=2),dict(x=.02,y=.32,rx=.30,ry=.235,z=.375,rz=.05,f=2.6,n=4,m=2,s=-1,t=.9),dict(x=-.02,y=.36,rx=.34,ry=.25,z=1.10,rz=.025,f=4.4,n=3,m=1,t=.72)],13,.10)
K2=Cardume(peixe(.115,.8,.55,c_neon),MN,.052,[dict(x=.0+.02*j,y=.40+.012*j,rx=.36-.012*j,ry=.22-.01*j,z=.50+.030*j+(j%2)*.012,rz=.075,f=3.6+.16*j,n=9,m=3,bal=.10) for j in range(5)],19,.085)
# ---------- cenario
def ruim(P,e,s=0):
    x,y,z=[P[...,i]*e+s*(i+1.7) for i in range(3)];return (np.sin(x*1.1+1.7*np.sin(y*.9))*np.sin(y*1.3+1.3*np.sin(z*1.1))+.5*np.sin(x*2.7+z)*np.sin(z*2.3+y*1.9)+.25*np.sin(x*5.9)*np.sin(y*5.3+z*4.7))
gx,gy=np.meshgrid(np.linspace(-LX,LX,240),np.linspace(.0,LY,170),indexing='ij');alt=.055+.05*(gy/LY)**1.3+.030*np.exp(-((gx+.28)/.16)**2)+.0045*np.sin(gy*95+3*np.sin(gx*9)+2*gx)+.006*ruim(np.stack([gx,gy,0*gx],-1),14);malha('areia',np.stack([gx,gy,alt],-1),gf(240,170),solido('areia',(.27,.25,.25),.95,esc=420,var=.35,bump=.5))
malha('frente',np.stack([np.stack([gx[:,0],gy[:,0],alt[:,0]],-1),np.stack([gx[:,0],gy[:,0],0*gx[:,0]],-1)]),gf(2,240),D.materials['areia'])
chao=lambda x,y:float(.055+.05*(y/LY)**1.3+.030*np.exp(-((x+.28)/.16)**2))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1);b=bpy.context.object;IV=np.array([v.co for v in b.data.vertices]);IF=np.array([p.vertices[:] for p in b.data.polygons]);D.objects.remove(b)
MR=solido('pedra',(.115,.105,.13),.9,esc=26,var=.40,bump=.8)
for i,(x,y,sx,sy,sz) in enumerate(((-.31,.40,.15,.13,.15),(-.17,.50,.12,.11,.085),(-.40,.24,.09,.09,.075),(.30,.46,.13,.13,.095),(.40,.33,.085,.09,.13),(.17,.58,.12,.09,.06),(.07,.22,.045,.04,.026),(-.09,.20,.030,.03,.018))):
    d=1+.17*ruim(IV,1.8,i*3.1)+.07*ruim(IV,5.1,i)+.022*ruim(IV,15,i);malha('pedra',IV*d[:,None]*np.array([sx,sy,sz])+np.array([x,y,chao(x,y)+sz*.45]),IF,MR)
CO=[]
def balanca(t):
    # coral mole: a ponta vai e volta com atraso da base
    for o,V,z,h,f in CO:
        w=np.clip((V[:,2]-z)/h,0,1.3)**1.4;a=TAU*t/T;V=V.copy();V[:,0]+=h*w*(.10*np.sin(2*a-1.3*w+f)+.035*np.sin(5*a+V[:,0]*60+f));V[:,1]+=h*w*.06*np.sin(3*a-1.1*w+f*2);move(o,V)
def coral(x,y,z,h,cor,sem,n=5,nivel=5):
    r=np.random.default_rng(sem);Ls=[];Cs=[]
    def ramo(p,d,l,w,k):
        q=p+d*l;c=(p+q)/2+r.normal(0,.06*l,3);t=np.linspace(0,1,7)[:,None];P=(1-t)**2*p+2*t*(1-t)*c+t*t*q;a=(nivel-k)/nivel;R=np.linspace(w,w*.80,7)
        if k==1:R[-2:]=[w*.85,w*.35]
        Ls.append((tubo(P,R,8),gf(7,8,True)));g=(a+np.linspace(0,1/nivel,7))[:,None];Cs.append(np.repeat(np.array(cor)*(.16+1.1*g**2.4),8,0))
        if k>1:
            for _ in range(2 if r.random()<.72 else 3):e=d+r.normal(0,.52,3)*np.array([1,.7,.45])+np.array([0,0,.22]);ramo(q,e/np.linalg.norm(e),l*r.uniform(.68,.9),w*.76,k-1)
    for i in range(n):e=np.array([r.normal(0,.5),r.normal(0,.35),1]);ramo(np.array([x,y,z]),e/np.linalg.norm(e),h*.27,h*.045,nivel)
    V,F=junta(Ls);CO.append((malha('coral',V,F,MC,np.concatenate(Cs)),V,z,h,sem))
MC=solido('coral',None,.6,.62)
coral(-.33,.36,.215,.17,(1.0,.10,.42),4);coral(.37,.31,.20,.15,(.05,.95,.45),9);coral(-.13,.46,.16,.10,(1.0,.42,.06),12,5,4);coral(.22,.50,.13,.12,(.42,.12,1.0),21,5,5)
class Planta:
    def __init__(s,L,larg,mat,cor):
        s.L=L;s.w=np.linspace(0,1,26);s.larg=larg;n=len(L);s.r=np.random.default_rng(n).random((n,5));c=np.repeat(np.array(cor)*(.35+1.2*s.w[:,None]),3,0);s.o=malha('planta',np.zeros((n*78,3)),np.concatenate([gf(26,3)+i*78 for i in range(n)]),mat,np.tile(c,(n,1)))
    def poe(s,t):
        w=s.w;o=TAU/T;V=[]
        for (x,y,h),q in zip(s.L,s.r):
            a=q[0]*TAU;b=.13*h*w**1.5;px=x+b*(np.sin(2.6*w-o*t*2+x*7+q[1])+.45*np.sin(6*w-3*o*t+q[2]*6))+.10*h*(q[3]-.5)*w**2;py=y+b*.5*np.sin(3*w-2*o*t+q[2]*6);pz=chao(x,y)-.01+h*w*(1-.10*q[4]*w);g=a+1.5*w+.4*np.sin(o*t*2+q[1]*6);la=s.larg*(.65+.5*q[2])*np.sin(np.pi*np.clip(w*.86+.13,0,1))**.6
            e=np.stack([np.cos(g),.6*np.sin(g),0*g],-1)*la[:,None];c=np.stack([px,py,pz],-1);V.append(np.stack([c-e,c+np.array([0,.0025,0]),c+e],1))
        move(s.o,np.concatenate(V))
r=np.random.default_rng(8);L=[(x,y,h) for x,y,h in zip(np.concatenate([r.normal(-.36,.055,20),r.normal(.38,.045,17),r.normal(.05,.13,13)]),np.concatenate([r.uniform(.50,.66,20),r.uniform(.50,.66,17),r.uniform(.60,.67,13)]),np.concatenate([r.uniform(.45,.98,20),r.uniform(.4,.80,17),r.uniform(.22,.42,13)])) if abs(x)<.445]
PL=Planta(L,.0085,solido('folha',None,.5,.05,.45),(.06,.36,.10))
# fundo, superficie, vidro, movel, sala
def painel(n,a,b,m,ex=1):  # caixa
    a,b=np.minimum(a,b),np.maximum(a,b);v=np.array([(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])],float);return malha(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,suave=False)
m,N,Lk,out=novo('fundo');g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');Lk.new(g.outputs['Position'],sp.inputs[0]);e=N.new('ShaderNodeEmission');Lk.new(rampa(N,conta(N,'DIVIDE',sp.outputs[2],AG),NEV),e.inputs[0]);Lk.new(e.outputs[0],out)
malha('fundo',np.array([(-LX,LY,0),(LX,LY,0),(LX,LY,AG+.03),(-LX,LY,AG+.03)],float),[(0,1,2,3)],m)
for sx in(-1,1):malha('lado',np.array([(sx*LX,0,0),(sx*LX,LY,0),(sx*LX,LY,AG+.03),(sx*LX,0,AG+.03)],float),[(0,1,2,3)],solido(f'lado{sx}',(.004,.02,.035),.55,var=0,bump=0,spec=0))
m,N,Lk,out=novo('sup');gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.04;gl.inputs[0].default_value=(.62,.85,.95,1);e=N.new('ShaderNodeEmission');at=N.new('ShaderNodeAttribute');at.attribute_name='cor';Lk.new(at.outputs[0],e.inputs[0]);e.inputs[1].default_value=1;a=N.new('ShaderNodeAddShader');Lk.new(gl.outputs[0],a.inputs[0]);Lk.new(e.outputs[0],a.inputs[1]);Lk.new(a.outputs[0],out)
SX,SY=np.meshgrid(np.linspace(-LX,LX,170),np.linspace(0,LY,130),indexing='ij');SU=malha('sup',np.stack([SX,SY,0*SX+AG],-1),gf(170,130),m,np.zeros((170*130,3)));SU.visible_shadow=False
ONDAS=[(np.array([np.cos(a),np.sin(a)])*k,n,f) for a,k,n,f in((.3,17,4,0),(2.1,23,5,1),(4.0,31,6,2.2),(5.2,42,7,.7),(1.2,58,9,3.1),(3.1,12,3,4))]
def superficie(t):
    h=0;lx=0;ly=0
    for k,n,f in ONDAS:p=k[0]*SX+k[1]*SY-n*TAU*t/T+f;a=.055/np.hypot(*k);h=h+a*np.sin(p);lx=lx+a*k[0]*np.cos(p);ly=ly+a*k[1]*np.cos(p)
    move(SU,np.stack([SX,SY,AG+h],-1));b=np.clip(1-np.hypot(lx-.02,ly+.05)/.085,0,1)**1.6;pinta(SU.data,(b*(.35+.65*np.exp(-((SY-.33)/.2)**2))*.62)[...,None].reshape(-1,1)*np.array([[.55,1.35,1.5]])+np.array([[.010,.07,.10]]));return AG+h[:,0]
m,N,Lk,out=novo('vidro');t_=N.new('ShaderNodeBsdfTransparent');gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.03;fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.33;mx=N.new('ShaderNodeMixShader');Lk.new(fr.outputs[0],mx.inputs[0]);Lk.new(t_.outputs[0],mx.inputs[1]);Lk.new(gl.outputs[0],mx.inputs[2]);Lk.new(mx.outputs[0],out)
fv=malha('vidro',np.array([(-LX,-.001,0),(LX,-.001,0),(LX,-.001,LZ),(-LX,-.001,LZ)],float),[(0,1,2,3)],m);fv.visible_shadow=False
def seco(n,cor,rug,met=0,emis=None,alonga=(1,1,1),esc=5,var=.3):
    m,N,Lk,out=novo(n);b=N.new('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=rug;b.inputs['Metallic'].default_value=met;tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=alonga;Lk.new(tc.outputs['Object'],mp.inputs[0]);tx=N.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=esc;tx.inputs['Detail'].default_value=7;Lk.new(mp.outputs[0],tx.inputs[0]);k=np.array(cor);Lk.new(rampa(N,tx.outputs[0],[(.3,tuple(k*(1-var))),(.7,tuple(k*(1+var)))]),b.inputs['Base Color'])
    if emis:b.inputs['Emission Color'].default_value=(*emis[0],1);b.inputs['Emission Strength'].default_value=emis[1]
    Lk.new(b.outputs[0],out);return m
pr=seco('preto',(.012,.012,.015),.35);md=seco('madeira',(.085,.040,.020),.32,alonga=(.7,8,8),esc=7,var=.55);pa=seco('parede',(.10,.095,.12),.95,esc=3,var=.15)
for sx in(-1,1):painel('quina',(sx*LX,-.006,0),(sx*(LX+.010),.012,LZ),seco('silic',(.02,.05,.06),.15,emis=((.02,.30,.38),.35)))
painel('base',(-LX-.014,-.014,-.022),(LX+.014,LY+.02,.030),pr);painel('aro',(-LX-.014,-.014,LZ-.020),(LX+.014,LY+.02,LZ+.030),pr).visible_shadow=False;painel('labio',(-LX-.014,-.014,AG+.040),(LX+.014,-.004,LZ),pr);painel('lamp',(-LX*.86,.16,LZ-.036),(LX*.86,.50,LZ-.021),seco('calha',(.05,.075,.09),.35,.6)).visible_shadow=False
ml=seco('led',(.8,.9,1),.5,emis=((.50,.88,1.0),7));mf=seco('friso',(.02,.03,.035),.3,.8)
for j,yy_ in enumerate((.20,.265,.33,.395,.46)):
    for i in range(17):painel('ledp',(-.364+i*.0455-.011,yy_-.0085,LZ-.040),(-.364+i*.0455+.011,yy_+.0085,LZ-.036),ml).visible_shadow=False
    painel('friso',(-LX*.86,yy_+.026,LZ-.046),(LX*.86,yy_+.031,LZ-.036),mf).visible_shadow=False
painel('movel',(-2,-.24,-.070),(2,LY+.1,-.022),md);painel('movel2',(-2,-.21,-.9),(2,LY+.1,-.075),md);painel('parede',(-3,LY+.12,-1),(3,LY+.2,3),pa)
# bolhas e particulas
m,N,Lk,out=novo('bolha');lw=N.new('ShaderNodeLayerWeight');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(.45,.9,1,1);Lk.new(conta(N,'ADD',conta(N,'MULTIPLY',conta(N,'POWER',lw.outputs['Facing'],3.0),1.3),.03),e.inputs[1]);t_=N.new('ShaderNodeBsdfTransparent');a=N.new('ShaderNodeAddShader');Lk.new(e.outputs[0],a.inputs[0]);Lk.new(t_.outputs[0],a.inputs[1]);Lk.new(a.outputs[0],out);MBO=m
i0=np.linalg.norm(IV[:,None,:]*0,axis=-1)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);b=bpy.context.object;EV=np.array([v.co for v in b.data.vertices]);EF=np.array([p.vertices[:] for p in b.data.polygons]);D.objects.remove(b)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);b=bpy.context.object;PV=np.array([v.co for v in b.data.vertices]);PF=np.array([p.vertices[:] for p in b.data.polygons]);D.objects.remove(b)
NB=62;rb=np.random.default_rng(5);BB=rb.random((NB,6));BO=malha('bolhas',np.zeros((NB*len(EV),3)),(EF[None]+np.arange(NB)[:,None,None]*len(EV)).reshape(-1,3),MBO);BO.visible_shadow=False
NP_=420;PP=rb.random((NP_,7));mp_,N,Lk,out=novo('po');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(.35,.85,1,1);e.inputs[1].default_value=.55;Lk.new(e.outputs[0],out);PO=malha('po',np.zeros((NP_*len(PV),3)),(PF[None]+np.arange(NP_)[:,None,None]*len(PV)).reshape(-1,3),mp_);PO.visible_shadow=False;PO.visible_diffuse=False
def solta(t):
    q=(BB[:,0]+np.where(BB[:,1]>.75,2,1)*t/T)%1;z=.11+(AG-.115)*q;pl=BB[:,2]>.22;x=np.where(pl,.335,-.20)+(BB[:,3]-.5)*(.02+.05*q)+.010*np.sin(TAU*(q*6+BB[:,4]));y=np.where(pl,.30,.44)+(BB[:,5]-.5)*(.02+.05*q)+.007*np.cos(TAU*(q*5+BB[:,3]));R=(.0026+.0040*BB[:,4]**2)*(.75+.5*q);V=EV[None]*R[:,None,None]*np.stack([1+.12*np.sin(q*70),1+0*q,.88+0*q],-1)[:,None]+np.stack([x,y,z],-1)[:,None];move(BO,V.reshape(-1,3))
    o=TAU*t/T;x=(PP[:,0]*2-1)*LX*.96+.018*np.sin(o+PP[:,3]*TAU);y=.03+PP[:,1]*(LY-.06);z=.12+PP[:,2]*(AG-.16)+.014*np.cos(o+PP[:,4]*TAU)+.006*np.sin(2*o+PP[:,5]*TAU);move(PO,(PV[None]*(.0005+.0011*PP[:,6]**3)[:,None,None]+np.stack([x,y,z],-1)[:,None]).reshape(-1,3))
# ---------- luz: spot de cima com desenho de caustica que anda
l=D.lights.new('topo','SPOT');l.energy=190;l.color=(.42,.88,1);l.spot_size=math.radians(62);l.spot_blend=.5;l.shadow_soft_size=.002;l.use_nodes=True;N=l.node_tree.nodes;Lk=l.node_tree.links;e=N['Emission'];tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');Lk.new(tc.outputs['Normal'],sp.inputs[0]);az=conta(N,'ABSOLUTE',sp.outputs[2]);cx=N.new('ShaderNodeCombineXYZ');Lk.new(conta(N,'DIVIDE',sp.outputs[0],az),cx.inputs[0]);Lk.new(conta(N,'DIVIDE',sp.outputs[1],az),cx.inputs[1]);ZC=conta(N,'ADD',0,0);WC=conta(N,'ADD',0,0);Lk.new(ZC,cx.inputs[2])
ns=N.new('ShaderNodeTexNoise');ns.noise_dimensions='4D';ns.inputs['Scale'].default_value=7;Lk.new(cx.outputs[0],ns.inputs['Vector']);Lk.new(WC,ns.inputs['W']);mxv=N.new('ShaderNodeVectorMath');mxv.operation='MULTIPLY_ADD';mxv.inputs[1].default_value=(.15,.15,0);Lk.new(ns.outputs['Color'],mxv.inputs[0]);Lk.new(cx.outputs[0],mxv.inputs[2]);tot=None
for esc in(15,24):
    vo=N.new('ShaderNodeTexVoronoi');vo.voronoi_dimensions='4D';vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=esc;Lk.new(mxv.outputs[0],vo.inputs['Vector']);Lk.new(WC,vo.inputs['W']);p=conta(N,'EXPONENT',conta(N,'MULTIPLY',vo.outputs['Distance'],-26));tot=p if tot is None else conta(N,'ADD',tot,p)
Lk.new(conta(N,'ADD',conta(N,'MULTIPLY',conta(N,'POWER',tot,1.5),1.75),.24),e.inputs['Strength']);SPZ=[ZC.node,WC.node];o=D.objects.new('topo',l);C.objects.link(o);o.location=(.03,.28,2.15);LC=D.collections.new('so_agua');[LC.objects.link(q) for q in C.objects if q.type=='MESH' and q.name.split('.')[0] not in('movel','movel2','parede','base','labio')];o.light_linking.receiver_collection=LC
def area(p,a,t,e,c):l=D.lights.new('a','AREA');l.size=t;l.energy=e;l.color=c;o=D.objects.new('a',l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False
area((0,-.9,.9),(0,.3,.6),.9,1.6,(.25,.6,1));area((-1.2,-1.0,.9),(0,-.1,-.05),.5,3.5,(1,.50,.22));area((0,.45,1.5),(0,.85,1.75),.8,3.0,(.2,.65,1))
W=D.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.004,.006,.012,1)
cd=D.cameras.new('c');cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.lens=51.5;cam=D.objects.new('c',cd);C.objects.link(cam);S.camera=cam;cd.dof.use_dof=True;cd.dof.aperture_fstop=2.2;cd.dof.focus_distance=-CAMY+.22
S.render.engine='CYCLES';y=S.cycles;y.samples=AM;y.use_adaptive_sampling=True;y.adaptive_threshold=.04;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.max_bounces=3;y.diffuse_bounces=1;y.glossy_bounces=2;y.transmission_bounces=1;y.transparent_max_bounces=28;y.caustics_reflective=y.caustics_refractive=False;y.sample_clamp_indirect=3;y.seed=4
S.render.use_persistent_data=True
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=ESC;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.25;S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='16';os.makedirs(OUT,exist_ok=True)
import time
for f in range(A0,A1,PS):
    a=f'{OUT}/{f:04d}.png'
    if os.path.exists(a):continue
    t0=time.time();t=f/FPS;o=TAU*t/T
    for j in JS:j.poe(t)
    K1.poe(t);K2.poe(t);PL.poe(t);superficie(t);solta(t);balanca(t);SPZ[0].inputs[0].default_value=.075*math.cos(o*2);SPZ[1].inputs[0].default_value=.075*math.sin(o*2)
    cam.location=(.045*math.sin(o),CAMY,.70+.012*math.cos(o));cam.rotation_euler=(Vector((.006*math.sin(o),.25,.655))-cam.location).to_track_quat('-Z','Y').to_euler();t1=time.time()
    from bpy_extras.object_utils import world_to_camera_view as w2c;bpy.context.view_layer.update();open(a[:-4]+'.txt','w').write(' '.join(f'{v:.5f}' for p in ((-LX,0,.05),(LX,0,.05),(LX,0,AG),(-LX,0,AG),(-LX,LY,AG),(LX,LY,AG)) for v in w2c(S,cam,Vector(p))[:2]));S.render.filepath=a[:-4]+'_.png';bpy.ops.render.render(write_still=True);os.replace(a[:-4]+'_.png',a);print('Q',f,round(t1-t0,1),round(time.time()-t1,1),flush=True)
