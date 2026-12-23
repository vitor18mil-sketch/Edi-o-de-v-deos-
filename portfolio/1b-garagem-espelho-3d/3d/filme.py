import sys,os,time,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dentro as D;from dentro import *;import anim as A
from mathutils import Euler
def arc(x):return sqrt(max(0,3.85**2-x*x))
def ylA(x,z):
    r=np.maximum(3.85,np.hypot(x,z));y=-1.02-.24*np.exp(-((r-3.9)/1.55)**2);y=y+.055*np.maximum(0,z-1.5)**1.75
    return y-.075*np.exp(-((z-3.15-.035*x)/.45)**2)*smoothA((r-3.9)/2.6)
def ybA(x,z):
    c=math.cos(radians(14));X=np.clip(np.abs(x/2.3),0,1);Y=np.clip((z-3.2)/c/3.1,-1,1);b=np.clip(1-X**6-np.abs(Y)**(6*3.1/2.3),0,1)**.45
    d=.42*b+.46*np.exp(-((X-.80)/.15)**2)*(1-.35*np.clip(Y,0,1)**3)*b+.085*(X<.6);return .75+(z-3.2)*math.tan(radians(14))-d/c
_B={}
_R={}
def risco(X,H):# riscos finos deixados pela luva (-1..1)
    if 'r' not in _R:
        from scipy.ndimage import gaussian_filter
        q=np.random.default_rng(11).random(X.shape);a=gaussian_filter(q,(3,46));a=(a-a.mean())/a.std();c=gaussian_filter(q[::-1],(22,34));c=(c-c.mean())/c.std();_R['r']=np.clip(.32*a+.30*c,-1,1)
    return _R['r']
def molda(P,x,z,ry,rz,esc,sup,folga=.07):# pano acompanha a superfície
    R=np.array(Euler((0,ry,rz)).to_matrix());P.location=P.rotation_euler=(0,0,0);P.scale=(1,1,1)
    for o in P.children:
        a=o.data.position_data if o.type=='CURVES' else o.data.vertices;c='vector' if o.type=='CURVES' else 'co';ch=(o.type,o.name,len(a))
        if ch not in _B:q=np.empty(len(a)*3,np.float32);a.foreach_get(c,q);_B[ch]=q.reshape(-1,3)
        l=_B[ch]*esc;q=l@R.T;X,Z=q[:,0]+x,q[:,2]+z
        y=np.min([sup(X+i,Z+j) for i in(-.1,0,.1) for j in(-.1,0,.1)],0)-folga+.35*l[:,1]
        a.foreach_set(c,np.stack([X,y,Z],-1).astype(np.float32).ravel());o.data.update_tag()
        if o.type=='MESH':o.data.update()
FPS=30
# cena: (inicio, fim)
CENAS=dict(A=(0,2.0),B=(2.0,3.5),C=(3.5,4.5),D=(4.5,6.0),E=(6.0,7.5),F=(7.5,9.0),G=(9.0,10.5),H=(10.5,12.0),I=(12.0,13.25),J=(13.25,14.5),K=(14.5,15.5),L=(15.5,16.5),L2=(16.5,17.25),M=(17.25,19.0),N=(19.0,22.0))
VELHO=dict(A=(0,2.0),C=(2.0,3.2),D=(3.2,4.98),L=(5.0,6.58),L2=(6.6,7.75),M=(8.0,9.97),N=(10.0,13.0))
def acha(t):return next(k for k,(a,b) in CENAS.items() if a<=t<b)
def fora_():
    MASC.update(x0=-7.,x1=7.,z0=-3.6,z1=6.4);D._Z=None;Q.IM.clear();M=A.montar();P,M['dob']=pincel(1.0);M['pin']=P;M['luva']=luva();M['toa']=toalha();q=bpy.data.materials['toalha_f'].node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.60,.40,.82,1);return M
def some(P,s):
    for o in [P]+list(P.children_recursive):o.hide_render=s
def chega(p,al,h,rx,rz=0):# apoia peça felpuda na lataria (face -y local para fora)
    p.location=V(al);p.rotation_euler=(rx,0,rz)
def fora(M,k,t,cam):
    a,b=CENAS[k];u=(t-a)/(b-a)
    for n in('pin','luva','toa'):some(M[n],True)
    if k in VELHO:
        va,vb=VELHO[k];o=va+(vb-va)*u;grava();A.estado(M,o,cam)
        if k=='C':X,H,Z=grade();caminhoB=[cB(i/60) for i in range(61)];grava(R=traco(caminhoB,.42),G=.9*traco(caminhoB,.46))
        return A.camera(o)
    A.estado(M,1.99 if k=='B' else 4.99,cam)
    for o in M['agua']:
        me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    M['agua']=[]
    if k=='B':# pincel gira em volta do aro
        n=int(u*70);pt=[cB(i/70) for i in range(n+1)];grava(R=traco(pt,.40),G=.95*traco(pt[max(0,0):],.47,.2,.5));x,z=cB(u);x2,z2=cB(u+.01);dx,dz=x2-x,z2-z;q=max(1e-6,sqrt(dx*dx+dz*dz));P=M['pin'];some(P,False);P.location=(x,-1.16+.04*sin(u*90),z);P.rotation_euler=(radians(52),radians(14*sin(u*46)),radians(lerp(-34,28,smooth((x+1.0)/2.4))));M['dob'](-.30*dx/q,.0,.16)
        return mix((-3.6,-10.2,2.2),(-2.8,-9.5,1.8),u),(.15,-1,.35),58,1.5,(x,-1.1,z)
    for m in bpy.data.materials:
        if m.use_nodes and 'MOLH' in m.node_tree.nodes:m.node_tree.nodes['MOLH'].outputs[0].default_value=1.
    if k=='E':
        n=int(u*70);pt=[cE(i/70) for i in range(n+1)];X,H,_=grade();grava(G=(.88+.34*risco(X,H))*traco(pt,.95,.35,.8)*(np.hypot(X,H)>3.86));x,z=cE(u);x2,_=cE(u+.01);s=math.tanh((x2-x)/.10);P=M['luva'];some(P,False);P.location=(x,yl(x,z)-.42,z);P.rotation_euler=(radians(-4)-.05*max(0,z-2.5),0,.16*s+.05*sin(u*40));P.scale=(1,.8+.05*sin(u*31),1)
        return mix((-7.6,-8.6,3.0),(-6.6,-8.2,2.8),u),(-2.6,-1.2,3.0),46,1.5,(x,-1.6,z)
    n=int(u*70);pt=[cF(i/70) for i in range(n+1)];pt=[(x,z+d) for x,z in pt for d in(-.5,0,.5)];grava(B=traco(pt,.62,.15,.2));x,z=cF(u);x2,_=cF(u+.01);s=math.tanh((x2-x)/.10);P=M['toa'];some(P,False);molda(P,x,z,radians(8),.12*s,1.,ylA,.10)
    return mix((-6.2,-9.4,2.6),(-6.9,-8.9,2.9),u),(-2.3,-1.2,3.1),46,1.5,(x,-1.5,z)
def cB(u):a=radians(205)-u*2*pi*1.02;r=2.36+.16*sin(u*2*pi*7);return r*cos(a),r*sin(a)
def cE(u):q=u*3.05;f=q%1;s=io(f);x=lerp(-5.0,-.2,s if int(q)%2==0 else 1-s);return x,max(4.95-.62*q*1.02+.16*sin(u*30),arc(x)+.9)
def cF(u):q=u*2.05;f=q%1;s=io(f);x=lerp(-5.4,1.2,s if int(q)%2==0 else 1-s);return x,max(4.55-1.05*(int(q)+io((f-.8)/.2)),arc(x)+.85)
_h={}
def yl(x,z):
    r=max(3.85,sqrt(x*x+z*z));y=-1.02-.24*math.exp(-((r-3.9)/1.55)**2);y+=.055*max(0,z-1.5)**1.75;y-=.075*math.exp(-((z-3.15-.035*x)/.45)**2)*smooth((r-3.9)/2.6);return y
# ---------- interior
def dentro_(k):
    limpa();D._Z=None;L={}
    if k=='G':
        M=dict(C=carpete(),asp=aspirador());L['t']=painel('t',(-1,8,7),(0,1,0),(13,3),(1,.97,.93),30);L['k']=painel('k',(-8,-3,5),(0,1,0),(3,7),(1,.96,.92),26);luz('r',(7,3,2.2),(0,1,0),(1,6),(.55,.2,1),900);luz('b',(-6,6,3),(0,1,0),(1,5),(.6,.35,1),500);rd=random.Random(4);M['mig']=[(rd.uniform(-.02,1.03),rd.uniform(-2.6,5.5),rd.uniform(.012,.020)+.030*rd.random()**4,rd.random()) for _ in range(420)]+[(rd.uniform(1.05,4),rd.uniform(-2.6,5.5),rd.uniform(.012,.020)+.030*rd.random()**4,rd.random()) for _ in range(800)];return M
    if k=='H':
        MASC.update(x0=-5.,x1=5.,z0=-3.,z1=5.);M=saidas();M['P'],M['dob']=pincel(.80);painel('t',(-2,-5,8),(0,0,0),(12,2.4),(1,.97,.93),26);painel('k',(-9,-6,1.5),(0,0,0),(2.4,6),(1,.96,.92),20);luz('r',(6,-4,2),(0,0,0),(1.2,6),(.55,.2,1),520);return M
    MASC.update(x0=-3.2,x1=3.2,z0=-.6,z1=8.4);M=banco();fundo_dark();M['t']=painel('t',(-2,-6,12),(0,0,3),(9,3),(1,.97,.93),26);M['k']=painel('k',(-9,-7,5),(0,0,3),(2.2,10),(1,.96,.92),24);luz('r',(7,1,6),(0,0,3),(1.2,8),(.55,.2,1),1100);luz('c',(-6,5,7),(0,0,4),(1,6),(.6,.3,1),900);M['v']=painel('v',(-9,-6,6),(0,0,3),(1.2,9),(1,.98,1),34);M['v'].hide_render=True
    M['P'],M['dob']=pincel(.60);M['toa']=toalha();M['toa'].scale=(.62,.62,.62);return M
def yb(z):return .75-.0+(z-3.2)*math.tan(radians(14))-.47   # superfície do encosto
def creme(M,G,R=0):# espuma com volume por cima do couro (cobre também as costuras)
    from scipy.ndimage import gaussian_filter,zoom
    o=M.pop('creme',None)
    if o:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    if G is None:return
    X,H,_=grade();p=max(1,int(.022/(X[0,1]-X[0,0])));X,H,g=X[::p,::p],H[::p,::p],G[::p,::p].astype(float)
    if 'lump' not in M:
        r=np.random.default_rng(8);n=X.shape
        def q(k):a=zoom(r.random((k*3//2,k)),(n[0]/(k*3//2)+.01,n[1]/k+.01),order=3)[:n[0],:n[1]];return (a-a.min())/(a.max()-a.min())
        M['lump']=.55*q(26)+.45*q(60);M['mc']=A.mat_espuma(2.1);M['mc'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.02
    cr=np.sqrt(np.clip((g-.12)/.8,0,1));sulco=np.asarray(R)[::p,::p] if np.ndim(R) else 0;y=ybA(X,H)+.03-cr*(.085+.13*M['lump'])*(1-.42*sulco);v=np.stack([X,y,H],-1).reshape(-1,3);nz,nx=X.shape;ii=np.arange(nx*nz).reshape(nz,nx);f=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4);f=f[(g.reshape(-1)[f]>.01).any(1)]
    if not len(f):return
    o=mesh('creme',v.tolist(),f.tolist(),M['mc']);at=o.data.attributes.new('cobre','FLOAT','POINT');at.data.foreach_set('value',g.astype(np.float32).ravel());M['creme']=o
def cI(u):return -.95+1.75*u+.36*cos(u*2*pi*4.2),4.30-.35*u+.34*sin(u*2*pi*4.2)
def cJ(u):q=u*2.02;f=q%1;s=io(f);return lerp(-1.1,1.1,s if int(q)%2==0 else 1-s),4.55-.95*(int(q)+io((f-.8)/.2))
def dentro(M,k,t):
    a,b=CENAS[k];u=(t-a)/(b-a)
    if k=='G':
        A_=M['C']['A'];x0=.52;y0=lerp(-1.3,3.7,io(u*.96)*.75+.25*u);ap=.55;f=np.where(A_[:,0]<-.02,1.,0.);na=(A_[:,0]<1.05)&(A_[:,0]>=-.02);f=np.where(na,smoothA((y0-A_[:,1])/.12+.5),f);refaz(M['C']['o'],M['C']['pos'](f));P=M['asp'];P.location=(x0+.012*sin(t*50),y0,.09+.006*sin(t*63));P.scale=(ap,)*3;P.rotation_euler=(radians(6),0,radians(2*sin(t*7)));ps=[]
        for x,y,e,h in M['mig']:
            d=y-y0;z=.13+.05*h
            if x<1.05:
                if d<.10:continue
                if d<.75:q=(1-(d-.1)/.65)**2;x+=(x0-x)*q*.55;y-=(d-.1)*q*.7;z+=.10*sin(q*pi)*h
            ps.append(((x,y,z),e))
        motas(ps,0,0,0,(.42,.27,.14));return mix((-1.5,y0*.7-3.5,3.3),(-1.1,y0*.7-3.0,3.0),u),(.42,y0*.85+.25,.2),44,1.6,(.45,y0-.1,.15)
    if k=='H':
        c=lambda v:(-2.35+1.45*sin(v*2*pi*1.6-1.2),.78*cos(v*2*pi*.8+.2)+.05*sin(v*50));n=int(u*80);pt=[c(i/80) for i in range(n+1)];grava(R=traco(pt,.50,.25,.3));x,z=c(u);x2,z2=c(u+.01);P=M['P'];P.location=(x,-.10,z);s=math.tanh((x2-x)/.05);P.rotation_euler=(radians(64),radians(-14*s),radians(-18));M['dob'](-.32*s,0,.12);ps=[]
        for i in range(900):
            r=random.Random(i);t0=r.random();q=(u-t0)*(b-a)
            if q<0 or q>.9:continue
            px,pz=c(t0);ps.append(((px+r.gauss(0,.25)+r.gauss(.0,.7)*q,-.2-abs(r.gauss(0,1.1))*q,pz+r.gauss(0,.2)+(r.gauss(.45,.5))*q),(.004+.010*r.random()**3)*(1-q/.9)))
        motas(ps,0,0,0);return mix((-3.9,-6.4,1.7),(-3.4,-6.0,1.4),u),(-2.30,0,.50),52,1.5,(x,-.1,z)
    for n in('P','toa'):some(M[n],True)
    M['v'].hide_render=True
    if k=='I':
        n=int(u*90);pt=[cI(i/90) for i in range(n+1)];G_=.95*traco(pt,.34,.2,.35);grava(R=.8*traco(pt,.24),G=G_);creme(M,G_,traco(pt,.13,.12,.1));x,z=cI(u);x2,z2=cI(u+.008);dx,dz=x2-x,z2-z;q=max(1e-6,sqrt(dx*dx+dz*dz));P=M['P'];some(P,False);P.location=(x,yb(z)-.02,z);P.rotation_euler=(radians(58),radians(14),radians(-20));M['dob'](-.3*dx/q,0,.15);return mix((-2.6,-5.0,4.7),(-2.2,-4.6,4.5),u),(-.1,.2,3.95),50,1.6,(x,yb(z),z)
    if k=='J':
        n=int(u*80);pt=[cJ(i/80) for i in range(n+1)];pt=[(x,z+d) for x,z in pt for d in(-.33,0,.33)];R=traco(pt,.60,.12,.12);an=[cI(i/90) for i in range(91)];G_=.95*traco(an,.34,.2,.35)*(1-R);grava(R=np.maximum(R,.8*traco(an,.24)),G=G_);creme(M,G_,traco(an,.13,.12,.1));x,z=cJ(u);x2,_=cJ(u+.01);s=math.tanh((x2-x)/.10);P=M['toa'];some(P,False);molda(P,x,z,radians(6),.10*s,.62,ybA);return mix((-1.9,-5.4,4.4),(-2.6,-5.2,4.6),u),(-.05,.2,3.9),50,1.6,(x,yb(z),z)
    creme(M,None);grava(R=1);v=M['v'];v.hide_render=False;v.location=(lerp(-11,9,io(u)),-7,5.5);v.rotation_euler=(V((0,0,3.2))-v.location).to_track_quat('-Z','Y').to_euler();return mix((-3.2,-8.6,5.4),(-2.4,-9.4,5.1),io(u)*.5+u*.5),(0,.2,3.85),52,2.2,(0,0,3.6)
if __name__=='__main__':
    pasta,w,h,am=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);qs=[]
    for a in sys.argv[5:]:
        if '-' in a:i,j=a.split('-');qs+=range(int(i),int(j))
        else:qs.append(int(a))
    os.makedirs(pasta,exist_ok=True);atual=None;M=cam=None
    for q in qs:
        arq='%s/%04d.png'%(pasta,q);trava=arq[:-3]+'fazendo'
        if os.path.exists(arq):continue
        try:os.close(os.open(trava,os.O_CREAT|os.O_EXCL))
        except FileExistsError:continue
        t=q/FPS+1e-6;k=acha(t);g='IJK' if k in'IJK' else k if k in'GH' else 'FORA'
        if g!=atual:
            M=fora_() if g=='FORA' else dentro_(k);cam=pronto(w,h,am,.10 if g=='FORA' else .16);atual=g
        if g=='FORA':
            p,al,le,f,fo=A.camera(1.9);cam.location=p;c=None
            if k in VELHO:va,vb=VELHO[k];a,b=CENAS[k];p,al,le,f,fo=A.camera(va+(vb-va)*(t-a)/(b-a))
            cam.location=p;cam.rotation_euler=(V(al)-V(p)).to_track_quat('-Z','Y').to_euler();c=fora(M,k,t,cam)
        else:c=dentro(M,k,t)
        bpy.context.scene.cycles.seed=q;t1=time.time();tmp=pasta+'/_tmp%d.png'%os.getpid();filma(cam,*c,tmp);os.replace(tmp,arq);os.remove(trava);print('Q %d %s %.1f'%(q,k,time.time()-t1),flush=True)
