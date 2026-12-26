# o video inteiro num plano so: a agua sobe pelo quarto, os peixes saem, ela vem ate a lente. Roda depois do travessia.py
P_=lambda T,V:Pch(T,np.array(V,float))
AS=1.70;_N=P_([0,7.0,7.5,8.1,8.7,9.3,9.9,10.5,11.2,15],[-.95,-.95,-.80,-.42,.12,.76,1.32,1.62,1.70,1.70]);nivel=lambda t:float(_N(t));cheio=lambda t:float(sm((t-8.2)/1.7))
CAMT=[0,1.8,4.1,5.7,7.4,9.3,10.7,12.6];CL=P_(CAMT,[(-.30,-.97,.80),(-.35,-1.10,.80),(-1.02,-3.05,.70),(-1.16,-1.78,.84),(-1.40,-2.10,.90),(-.62,-3.55,.50),(.08,-4.12,.27),(.16,-4.22,.24)]);CA=P_(CAMT,[(-.03,.20,.76),(-.03,.20,.75),(.10,-.05,.42),(-.03,-.17,.72),(-.02,-.52,.77),(.02,-.60,.42),(.06,.30,.42),(.07,.30,.46)]);CF=P_(CAMT,[40,40,36,39,39,33,30,30])
# ---------- nevoa nos moveis
for m in list(D.materials):
    b=m.name.split('.')[0]
    if b in('gel','gonada','tent','braco','areia','pedra','peixe','neon','coral','folha','sup','bolha','po','vidro','fundo','pele','gota') or not m.use_nodes or m.name.startswith(('Dots','lado')):continue
    N,L=m.node_tree.nodes,m.node_tree.links;o=next((n for n in N if n.type=='OUTPUT_MATERIAL'),None)
    if not o or not o.inputs[0].links:continue
    sh=o.inputs[0].links[0].from_socket;f,nc=nevoa(N,1.,0.);e=N.new('ShaderNodeEmission');L.new(nc,e.inputs[0]);mx=N.new('ShaderNodeMixShader');L.new(f,mx.inputs[0]);L.new(sh,mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
# laterais e fundo do tanque ficam transparentes quando o quarto enche
SOME=[]
for m in D.materials:
    if m.name.startswith('lado') or m.name=='fundo':
        N,L=m.node_tree.nodes,m.node_tree.links;o=next(n for n in N if n.type=='OUTPUT_MATERIAL');sh=o.inputs[0].links[0].from_socket;t_=N.new('ShaderNodeBsdfTransparent');t_.inputs[0].default_value=(1,1,1,1) if m.name=='fundo' else (.55,.78,.88,1);mx=N.new('ShaderNodeMixShader');L.new(sh,mx.inputs[1]);L.new(t_.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);mx.inputs[0].default_value=0;SOME.append(mx.inputs[0])
emi=lambda n:[next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED').inputs['Emission Strength'] for m in D.materials if m.name.startswith(n)]
E_LED,E_SIL=emi('led'),emi('silic');IOR=[k for k in D.materials['pele'].node_tree.nodes if k.type=='BSDF_REFRACTION'][0].inputs['IOR']
# ---------- superficie da agua no quarto
m,N,Lk,out=novo('supQ');ge=N.new('ShaderNodeNewGeometry');at=N.new('ShaderNodeAttribute');at.attribute_name='cor'
gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.04;RUG=gl.inputs['Roughness'];gl.inputs[0].default_value=(.62,.85,.95,1);e=N.new('ShaderNodeEmission');Lk.new(at.outputs[0],e.inputs[0]);a=N.new('ShaderNodeAddShader');Lk.new(gl.outputs[0],a.inputs[0]);Lk.new(e.outputs[0],a.inputs[1])      # vista de baixo
g2=N.new('ShaderNodeBsdfGlossy');g2.inputs['Roughness'].default_value=.03;t2=N.new('ShaderNodeBsdfTransparent');t2.inputs[0].default_value=(.60,.86,.95,1);fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.33;mt=N.new('ShaderNodeMixShader');Lk.new(fr.outputs[0],mt.inputs[0]);Lk.new(t2.outputs[0],mt.inputs[1]);Lk.new(g2.outputs[0],mt.inputs[2]);e2=N.new('ShaderNodeEmission');Lk.new(at.outputs[0],e2.inputs[0]);e2.inputs[1].default_value=.35;a2=N.new('ShaderNodeAddShader');Lk.new(mt.outputs[0],a2.inputs[0]);Lk.new(e2.outputs[0],a2.inputs[1])   # vista de cima
mb_=N.new('ShaderNodeMixShader');Lk.new(ge.outputs['Backfacing'],mb_.inputs[0]);Lk.new(a2.outputs[0],mb_.inputs[1]);Lk.new(a.outputs[0],mb_.inputs[2]);fu=N.new('ShaderNodeAttribute');fu.attribute_name='furo';tr=N.new('ShaderNodeBsdfTransparent');mf_=N.new('ShaderNodeMixShader');Lk.new(conta(N,'LESS_THAN',fu.outputs['Fac'],0),mf_.inputs[0]);Lk.new(mb_.outputs[0],mf_.inputs[1]);Lk.new(tr.outputs[0],mf_.inputs[2]);Lk.new(mf_.outputs[0],out)
gx3,gy3=np.meshgrid(np.linspace(-XW,XW,420),np.linspace(-5.2,YW,560),indexing='ij');FQ=gf(420,560);SQ=malha('supQ',np.stack([gx3,gy3,0*gx3],-1),FQ,m,np.zeros((420*560,3)));SQ.visible_shadow=False;SQ.data.attributes.new('furo','FLOAT','POINT')
if SQ.data.polygons[0].normal.z<0:SQ.data.flip_normals()
ODQ=ONDAS+[(np.array([6.,3.]),2,1.),(np.array([-4.,7.]),2,2.)];TANQ=(np.abs(gx3)<LX+.008)&(gy3>-.008)&(gy3<LY+.01)
def supQ(t):
    L=nivel(t);SQ.hide_render=L<-.86;su=float(sm((t-7)/.8))*(1-.62*float(sm((t-9.2)/1.8)));hh=lx=ly=0           # sobe agitada e acalma
    for j,(k,n,f) in enumerate(ODQ):k=k*.42;p=k[0]*gx3+k[1]*gy3+f-n*TAU*t/T*.8;a=.10/np.hypot(*k)*.42*(1+1.6*su);hh=hh+a*np.sin(p);lx=lx+a*k[0]*np.cos(p);ly=ly+a*k[1]*np.cos(p)
    r0=np.hypot(gx3,gy3+.25);hh=hh+.050*su*np.exp(-r0/.9)*np.cos(r0*9-t*9)*(t<11)
    b=np.clip(1-np.hypot(lx-.01,ly+.03)/(.075*(1+su)),0,1)**1.5*(.25+.75*np.exp(-((gy3+.6)/1.3)**2));c=(b[...,None]*np.array([.22,.80,1.05])*.26+np.array([.003,.026,.055]))*(.25+.75*cheio(t)+1.5*float(sm((t-7.0)/.5))*(1-cheio(t)));move(SQ,np.stack([gx3,gy3,L+hh],-1))
    if not GUARDA:pinta(SQ.data,c.reshape(-1,3));SQ.data.attributes['furo'].data.foreach_set('value',np.where(TANQ&(L<LZ),-1.,1.).astype(np.float32).ravel())
# ---------- peixes que saem atras dela e tomam o quarto
class Fuga:
    # cada peixe sai do aquario pela boca, cresce e entra no seu circuito; a direcao vem do proprio caminho
    def __init__(s,mod,mat,hz,A,t0,t1,tam0,ts):s.V,F,cor=mod;s.nv=len(s.V);s.ts=ts;s.hz,s.A,s.t0a=hz,A,tam0;s.n=len(ts);r=np.random.default_rng(s.n);s.ini=np.sort(r.uniform(t0,t1,s.n));s.r=r.uniform(-1,1,(s.n,3));s.o=malha('peixes',np.zeros((s.n*s.nv,3)),(F[None]+np.arange(s.n)[:,None,None]*s.nv).reshape(-1,4),mat,np.tile(cor,(s.n,1)))
    def onde(s,i,t):
        c=s.ts[i];a=c['s']*TAU*t/c['per']+c['f'];al=np.array([c['x']+c['rx']*math.cos(a),c['y']+c['ry']*math.sin(a),c['z']+c['rz']*math.sin(2*a+c['f']*1.7)]);q=(t-s.ini[i])/1.7;w=float(sm(q))
        de=np.array([CX0+.06*s.r[i,0],.42-1.15*max(q,0)*1.35,CZ0-.05+.07*s.r[i,1]]);return de*(1-w)+al*w
    def poe(s,t):
        P=[]
        for i in range(s.n):
            c=s.ts[i];q=(t-s.ini[i])/1.7
            if q<=0:P.append(np.zeros((s.nv,3))+np.array([0,.6,-3]));continue
            p=s.onde(i,t);d=s.onde(i,t+.03)-s.onde(i,t-.03);d2=s.onde(i,t+.33)-s.onde(i,t+.27);vel=np.linalg.norm(d)/.06;d/=np.linalg.norm(d)+1e-9;d2/=np.linalg.norm(d2)+1e-9;d[2]*=.6;d/=np.linalg.norm(d);vir=float(np.clip(np.cross(d,d2)[2],-.6,.6));tm=(s.t0a+(c['tam']-s.t0a)*float(sm(q*1.1)))*float(sm(q/.10));X=s.V;x=X[:,0]
            y=X[:,1]+s.A*(1+.5*min(vel,1))*(.10+.9*x**1.7)*np.sin(TAU*(x*.95-s.hz*t/T+i*.37))-.8*vir*(x-.3)**2*np.sign(x-.3);f=-d;la=np.cross((0,0,1),f);la/=np.linalg.norm(la);up=np.cross(f,la);P.append(p+tm*((x-.35)[:,None]*f+y[:,None]*la+X[:,2][:,None]*up))
        move(s.o,np.concatenate(P))
rq=np.random.default_rng(21);u_=rq.uniform
K3=Fuga(peixe(.170,1,.50,c_laranja),MP,15,.11,8.95,9.85,.108,[dict(x=.05,y=-1.55,rx=u_(.72,1.02),ry=u_(.7,1.0),z=[.02,.32,.98,.14,1.02,.62,.22,1.10,.45,.80][i],rz=.10,f=.75+i*TAU/10+u_(-.2,.2),per=u_(11,15),s=(1,-1)[i%3==1],tam=u_(.15,.215)) for i in range(10)])
K4=Fuga(peixe(.115,.8,.55,c_neon),MN,21,.085,9.0,10.1,.052,[dict(x=.10+.03*(i%5),y=-1.0,rx=1.05-.04*(i%5),ry=.85-.03*(i%5),z=.44+.065*(i%5)+u_(-.03,.03),rz=.18,f=3.0+(i//5)*.24+.09*(i%5)+u_(-.05,.05),per=12.5,s=1,tam=.105) for i in range(40)])
# ---------- livros que boiam, planta que balanca, bolhas e poeira
def EUL(a,b,c):return Matrix.Rotation(a,4,'X')@Matrix.Rotation(b,4,'Y')@Matrix.Rotation(c,4,'Z')
BOIA=[(livro(k,Matrix(),(1,1,1)),Vector(p0),EUL(*r0).to_quaternion(),Vector(p1),EUL(*r1).to_quaternion(),h,f) for k,p0,r0,p1,r1,h,f in((3,(.74,-1.30,Z0+.045),(math.pi/2,0,.5),(.70,-1.20,.66),(.9,.5,.4),7.5,.3),(7,(.98,.42,PRA[0]+.03),(math.pi/2,0,1.0),(.62,-.42,1.20),(-.5,.9,1.2),9.2,1.7),(5,(-.80,-1.30,Z0+.045),(math.pi/2,0,-.4),(-.90,-1.35,-.05),(1.2,-.4,.3),7.6,3.1))]
FOL=[(o,o.matrix_world.copy()) for o in pl if o.type=='MESH' and ('leaves' in o.name or 'stem' in o.name)]
def soltos(t):
    for o,p0,r0,p1,r1,h,f in BOIA:w=float(sm((t-h)/2.6));o.matrix_world=Matrix.Translation(p0.lerp(p1,w)+Vector((.03*math.sin(1.1*t+f),.02*math.cos(.9*t+f),.035*math.sin(1.4*t+f)))*w)@(r0.slerp(r1,w).to_matrix().to_4x4())@EUL(.10*w*math.sin(1.2*t+f),.08*w*math.sin(.9*t+f*2),0)
    w=float(sm((t-7.8)/1.5));sx=w*(.10*math.sin(1.9*t)+.05*math.sin(3.3*t+1));C0=Matrix.Translation((-1.2,.28,Z0+.25));SHE=Matrix(((1,0,sx,0),(0,1,.5*sx,0),(0,0,1,0),(0,0,0,1)))
    for o,M in FOL:o.matrix_world=C0@SHE@C0.inverted()@M
rb_=np.random.default_rng(9);NBQ=190;Bq=rb_.random((NBQ,6));BQ=malha('bolhas',np.zeros((NBQ*len(EV),3)),(EF[None]+np.arange(NBQ)[:,None,None]*len(EV)).reshape(-1,3),MBO);BQ.visible_shadow=False;NPQ=900;Pq=rb_.random((NPQ,6));K4.o.visible_shadow=False;PQ=malha('po',np.zeros((NPQ*len(PV),3)),(PF[None]+np.arange(NPQ)[:,None,None]*len(PV)).reshape(-1,3),mp_);PQ.visible_shadow=PQ.visible_diffuse=False
def bolhasQ(t):
    L=nivel(t);q=(Bq[:,0]+t*(.10+.10*Bq[:,1]))%1;k=np.arange(NBQ)%4;cx=np.array([-.95,.62,1.0,.05])[k];cy=np.array([-.6,-1.3,.1,-.35])[k];z=Z0+q*(AS-Z0-.04);ab=np.clip((L-.03-z)/.06,0,1)*float(sm((t-7.6)/.8))*np.where(Bq[:,5]<1-.45*cheio(t),1,0);r=(.004+.012*Bq[:,2]**2.5)*(.7+.5*q)*ab;x=cx+(Bq[:,3]-.5)*(.20+.30*q)+.014*np.sin(TAU*(q*7+Bq[:,4]));y=cy+(Bq[:,4]-.5)*(.20+.30*q)+.010*np.cos(TAU*(q*6+Bq[:,3]));move(BQ,EV[None]*r[:,None,None]*np.array([1,1,.88])+np.stack([x,y,z],-1)[:,None])
    x=-1.7+3.4*Pq[:,0]+.03*np.sin(.8*t+Pq[:,3]*TAU);y=-3.5+4.1*Pq[:,1];z=Z0+(AS-Z0)*Pq[:,2]+.025*np.cos(.7*t+Pq[:,4]*TAU);ab=np.clip((L-.02-z)/.05,0,1);move(PQ,PV[None]*((.0009+.0022*Pq[:,5]**3)*ab)[:,None,None]+np.stack([x,y,z],-1)[:,None])
# ---------- luz: a do quarto seco sai, a da agua entra
SECA=[(o.data,o.data.energy) for o in D.objects if o.type=='LIGHT' and o.data.type=='AREA' and not o.visible_glossy and o.data.energy>4.9]
MOL=[]
def arQ(p,a,ta,en,c):ar(p,a,ta,en,c);MOL.append((C.objects[-1].data,en))
arQ((0,-4.6,1.0),(0,0,.2),1.6,60,(.35,.62,1));arQ((-.6,-1.6,1.2),(1.4,.6,-.1),1.0,34,(.55,.75,1));arQ((0,-1.0,1.55),(0,-1,-1),2.2,22,(.12,.55,.85))
# quando a camera recua, o quarto precisa aparecer no celular
CLARO=[]
for p,a,ta,en,c in(((-.2,-2.2,1.75),(-.1,-1.3,-1),1.5,40,(.30,.52,1)),((0,-1.0,.15),(0,.2,-.6),.8,9,(.16,.62,1)),((1.5,-2.8,.8),(.9,.3,-.2),1.1,16,(1,.55,.32))):ar(p,a,ta,en,c);CLARO.append((C.objects[-1].data,en))
l2=D.lights['topo'].copy();l2.name='topoQ';l2.spot_size=math.radians(105);l2.spot_blend=.6;l2.shadow_soft_size=.004;o=D.objects.new('topoQ',l2);C.objects.link(o);o.location=(-.1,-1.3,4.3)
for n in l2.node_tree.nodes:
    if n.type=='TEX_VORONOI':n.inputs['Scale'].default_value*=.62
vz=[n for n in l2.node_tree.nodes if n.type=='MATH' and n.operation=='ADD' and not n.inputs[0].links and not n.inputs[1].links];print('caustica Q',len(vz),flush=True)
# a agua que enche o quarto: uma lamina lisa que escorre pela borda de baixo do furo, afina e ondula ate o nivel
FA0,FA1,FDT=TR+.22,9.35,.012
def cortina(t,bola):pass
# lamina de agua: folha fechada que nasce na borda de baixo do furo, afina ao cair e termina na superficie
NU_,NV_=56,170;LEN=malha('lencol',np.zeros((NV_*NU_*2,3)),gf(NV_,NU_*2,True),mg);LEN.visible_shadow=False;LG.objects.link(LEN)
ul=np.linspace(-1,1,NU_);UL_=np.concatenate([ul,ul[::-1]])[None];LADO=np.concatenate([-np.ones(NU_),np.ones(NU_)])[None];TBT=np.arange(FA0-.2,FA1+.4,.01);RCT=np.array([max(boca(x)[1],.05) for x in TBT])
def lencol(t):
    ld=t-FA0;LEN.hide_render=bool(ld<.03 or t>FA1+.2)
    if ld<.03:move(LEN,np.zeros((NV_*NU_*2,3))+[0,.9,-3]);return
    u=UL_;ld=ld*(1-.16*(.5+.5*np.sin(6.5*u+1))-.10*(.5+.5*np.sin(15*u+2.2)));H_=np.maximum(CZ0-.10-(NIVEL-.015),.01);su=np.sqrt(H_/.475);A_=np.minimum(ld,su);chega=np.clip((ld-su)/.12,0,1)
    v=np.linspace(0,1,NV_)[:,None];ag=v*A_;tb=t-ag;rc=np.interp(tb,TBT,RCT);q=sm((tb-FA0)/.30)*.0+1.;q=q*(1-.80*sm((tb-8.55)/.7))
    es=1-.50*sm(ag/1.15);bo=1+(.09*np.sin(9*tb+1)+.06*np.sin(21*tb+u*2))*np.clip(ag*2.5,0,1);w=(rc*.70+.010)*es*bo*(.35+.65*q);x=u*w
    lip=np.sqrt(np.clip(rc**2-(u*rc*.70)**2,0,None));z=CZ0-rc*.97+(rc-lip)*np.exp(-ag/.16)*.97-.03*ag-.475*ag*ag
    # veios que descem com a agua: dependem da hora em que ela saiu, nao do lugar
    ve=.50*np.sin(u*8+2.2*np.sin(3.1*tb))+.34*np.sin(u*17-4.1*tb+1.3)+.26*np.sin(u*5+13*tb)+.16*np.sin(u*27+7*tb)
    am=np.clip(ag/.30,0,1);th=(.0042+.0024*ve*am+.0060*np.abs(u)**7)*q*np.sqrt(np.clip(1-u**12,0,1))*(1-.25*sm(ag/1.2));th=np.maximum(th,.0006)*(1-(1-sm(chega))*sm((v-.86)/.14)*.96)
    y=-.010-.34*ag-.014*(1-u*u)*np.exp(-ag/.3)+am*(.016*np.sin(u*3.2+6*tb)+.007*np.sin(u*9-9*tb))
    move(LEN,np.stack([CX0+x+.010*am*np.sin(5*tb),y+LADO*th,z],-1))
J0.luz.visible_glossy=False;BRI=[(l.data,l.data.energy) for l in D.objects if l.type=='LIGHT' and l.data.type=='AREA' and l.visible_glossy]      # sem mancha branca no espelho da agua
_tudo=tudo
def tudo(t):
    global NIVEL
    NIVEL=max(nivel(t),-.9);_tudo(t);supQ(t);K3.poe(t);K4.poe(t);bolhasQ(t);lencol(t)
EXTRA=''
def extra():return EXTRA
def quadro(t):
    global GUARDA,EXTRA
    GUARDA=True;POS.clear();tudo(t+.01);GUARDA=False;tudo(t);agua(t);soltos(t);L,F=nivel(t),cheio(t)
    fora=L>AG+.01;PV_.hide_render=fora;SU.hide_render=fora;IOR.default_value=1.035-.030*F
    for s_ in SOME:s_.default_value=F
    for k in E_LED:k.default_value=7+(.9-7)*F
    for k in E_SIL:k.default_value=.35+2.25*F
    for d_,e_ in SECA:d_.energy=e_*(1-.90*F)
    for d_,e_ in MOL:d_.energy=e_*F
    for d_,e_ in CLARO:d_.energy=e_*float(sm((t-1.6)/2))*(1-F)
    for d_,e_ in BRI:d_.energy=e_*(1-float(sm((t-7.0)/.6)))
    l2.energy=1500*max(F,.55*float(sm((t-7.1)/1.1)));RUG.default_value=.04+.30*float(sm((t-8.6)/.2))*(1-float(sm((t-9.3)/.7)))
    J=np.array(mapa(np.array([[0,0,.03]]))[0]);J0.luz.location=J;J0.luz.data.energy*=kf(t,[(5.75,1.5),(6.7,34),(8.0,52),(9.9,13),(12.3,16)])
    o=TAU*t/T
    for z_,w_ in(SPZ,vz[:2]):z_.inputs[0].default_value=.075*math.cos(o*2);w_.inputs[0].default_value=.075*math.sin(o*2)
    cam.location=CL(t);al=Vector(CA(t));cam.rotation_euler=(al-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=float(CF(t));cd.dof.focus_distance=max((Vector(J)-cam.location).length,.55);cd.dof.aperture_fstop=2.8
    VAL['nivel'].default_value=L;VAL['camz'].default_value=cam.location.z;VAL['cheio'].default_value=F;VAL['dt'].default_value=1-.80*F;S.view_settings.exposure=.35-.10*F
    bpy.context.view_layer.update();w2=[v for p in((-XW-3,-1,Z0),(XW+3,-1,Z0),(XW+3,-1,1.6),(-XW-3,-1,1.6),(-XW,YW,1.62),(XW,YW,1.62)) for v in w2c(S,cam,Vector(p))[:2]] if F>0 else [0.]*12;EXTRA=' '+' '.join(f'{v:.5f}' for v in w2)+f' {F:.4f}'

# quando a lente afunda, 9 quadros saem tambem sem a superficie na frente: o cruza.py faz a linha d'agua subir pela tela
TCR=next(k for k in range(170,260) if nivel(k/24)>float(CL(k/24)[2]));print('lente afunda no quadro',TCR,flush=True)
def par(f,a):
    if TCR<=f<TCR+9:SQ.visible_camera=False;bpy.context.view_layer.update();S.render.filepath=a+'_.png';bpy.ops.render.render(write_still=True);os.makedirs(os.path.dirname(a)+'/seco',exist_ok=True);os.replace(a+'_.png',f'{os.path.dirname(a)}/seco/{f:04d}.png');SQ.visible_camera=True;import shutil;shutil.copy(a+'.txt',f'{os.path.dirname(a)}/seco/{f:04d}.txt')
