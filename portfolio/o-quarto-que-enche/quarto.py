# O quarto que enche: 3 quadros parados.  quarto.py N saida escala amostras    (usa ../teste-aquario/cena.py; moveis CC0 em $PH)
import sys,os,math
AQ=os.path.dirname(os.path.abspath(__file__));Q,OUTF,ESC_,AM_=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);PH=os.environ['PH']
src=open(AQ+'/../teste-aquario/cena.py').read();src=src[:src.index("S.render.engine='CYCLES'")];i=src.index("painel('movel',");j=src.index("# bolhas e particulas");src=src[:i]+src[j:]
CAMP={1:((.34,-3.95,.50),(.13,.2,.36),35),2:((-1.34,-1.72,.86),(-.03,-.20,.70),39),3:((.16,-4.15,.22),(.08,.3,.36),30)}[Q]
# distancia da camera ate a agua: no quarto cheio a nevoa comeca na lente
fy={1:-3.95,2:-1.15,3:0}[Q];src=src.replace("CAMY=-2.45","CAMY=%f"%fy)
if Q==3:src=src.replace("def nevoa(N,dens=1.15)","def nevoa(N,dens=.15)").replace("f,_=nevoa(N,.8)","f,_=nevoa(N,.10)").replace("rampa(N,conta(N,'DIVIDE',s.outputs[2],AG),NEV)","rampa(N,conta(N,'DIVIDE',conta(N,'ADD',s.outputs[2],.85),2.8),NEV)")
sys.argv=['x','/tmp','50','8','0','0','1'];exec(compile(src,'cena','exec'))
from mathutils import Matrix
Z0,ZT,XW,YW=-.85,1.95,1.95,LY+.12
def some(*n):
    for o in list(D.objects):
        if o.name.split('.')[0] in n:D.objects.remove(o)
# ---------- quarto
wal=seco('papel',(.055,.075,.115),.92,esc=2.2,var=.12);pis=seco('piso',(.075,.036,.019),.34,alonga=(7,.6,7),esc=5,var=.55);mov=seco('movel',(.060,.030,.017),.38,alonga=(.7,8,8),esc=6,var=.5);bra=seco('rodape',(.10,.11,.13),.5,esc=2,var=.05)
def par(n,a,b,m):o=painel(n,a,b,m);bv=o.modifiers.new('b','BEVEL');bv.width=.006;bv.segments=2;return o
WX0,WX1,WZ0,WZ1=-1.66,-.80,.12,1.46      # janela
for a,b in(((-XW,ZT),(WX0,Z0)),((WX1,ZT),(XW,Z0)),((WX0,ZT),(WX1,WZ1)),((WX0,WZ0),(WX1,Z0))):painel('parede',(a[0],YW,b[1]),(b[0],YW+.14,a[1]),wal)
for s in(-1,1):painel('lateral',(s*XW,-6,Z0),(s*(XW+.1),YW+.1,ZT),wal)
painel('teto',(-XW,-6,ZT),(XW,YW+.1,ZT+.1),wal);x=-XW;k=0
while x<XW:
    y=-6-rng.random()
    while y<YW:l=1.1+rng.random();par('tabua',(x,y,Z0-.03),(x+.137,min(y+l,YW)-.004,Z0+rng.uniform(-.0015,.0015)),pis);y+=l
    x+=.141
painel('rodape',(-XW,YW-.018,Z0),(XW,YW,Z0+.13),bra);painel('sanca',(-XW,YW-.03,ZT-.06),(XW,YW,ZT),bra)
for a,b in(((WX0-.06,WZ0-.06),(WX0,WZ1+.06)),((WX1,WZ0-.06),(WX1+.06,WZ1+.06)),((WX0,WZ1),(WX1,WZ1+.06)),((WX0-.09,WZ0-.09),(WX1+.09,WZ0)),(((WX0+WX1)/2-.018,WZ0),((WX0+WX1)/2+.018,WZ1)),((WX0,.80),(WX1,.83))):par('caixilho',(a[0],YW-.035,a[1]),(b[0],YW+.05,b[1]),bra)
m,N,Lk,out=novo('noite');g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');Lk.new(g.outputs['Position'],sp.inputs[0]);e=N.new('ShaderNodeEmission');Lk.new(rampa(N,conta(N,'DIVIDE',sp.outputs[2],1.6),[(0,(.012,.030,.075)),(.5,(.006,.016,.055)),(1,(.002,.007,.032))]),e.inputs[0]);e.inputs[1].default_value=1.6;Lk.new(e.outputs[0],out);painel('ceu',(-3,YW+1.2,-.5),(1,YW+1.25,2.4),m)
me=seco('estrela',(1,1,1),.5,emis=((.75,.88,1),3.5));re_=np.random.default_rng(6)
for _ in range(60):painel('estrela',*(lambda x,z,r:((x-r,YW+1.17,z-r),(x+r,YW+1.18,z+r)))(re_.uniform(-2.3,-.6),re_.uniform(0,1.8),re_.uniform(.001,.0032)),me)
CX=.60
par('gab',(-CX,-.085,Z0+.07),(CX,YW-.02,-.022),mov);par('tampo',(-CX-.02,-.105,-.055),(CX+.02,YW-.01,-.0225),mov);par('pe',(-CX+.03,-.05,Z0),(CX-.03,YW-.06,Z0+.07),pr)
for i in range(3):
    a=-CX+.018+i*(2*CX-.03)/3;par('porta',(a,-.097,Z0+.095),(a+(2*CX-.03)/3-.014,-.084,-.075),mov);par('puxador',(a+.13,-.116,-.150),(a+.25,-.104,-.140),seco('latao',(.42,.27,.10),.3,1))
def traz(n,p,rz=0,e=1,so=None,rot=None):
    a=set(D.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}/{n}/{n}.gltf');nv=[o for o in D.objects if o not in a];r=[o for o in nv if o.parent is None];M=Matrix.Translation(p)@(rot or Matrix.Rotation(math.radians(rz),4,'Z'))@Matrix.Scale(e,4)
    for o in r:o.matrix_world=M@o.matrix_world
    if so is not None:
        for k,o in enumerate(sorted([o for o in nv if o.type=='MESH'],key=lambda o:o.name)):
            if k not in so:D.objects.remove(o)
    return nv
SHX,SHY,SE=1.30,.555,.86;traz('wooden_bookshelf_worn',(SHX,SHY,Z0),0,SE)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sh=[o for o in D.objects if o.type=='MESH' and 'bookshelf' in o.name][0]
def prateleiras(x,y):
    z=ZT-.1;L=[]
    while z>Z0+.05:
        ok,loc,no,_,ob,_2=S.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)))
        if not ok:break
        if no.z>.8 and 'bookshelf' in ob.name:L.append(loc.z)
        z=loc.z-.03
    return L
PRA=prateleiras(SHX+.12,SHY-.05);print('prateleiras',[round(v,2) for v in PRA],flush=True);rb2=np.random.default_rng(12)
for i,z in enumerate(PRA):
    if i==0:traz('potted_plant_04',(SHX-.30,SHY-.05,z),30,1.2);traz('standing_picture_frame_01',(SHX+.2,SHY-.08,z),-80,1.0)
    else:
        traz('book_encyclopedia_set_01',(SHX-.50+.05*(i%2),SHY-.04,z),0,.92,so=set(range(12))-({3,4} if i==2 else set()))
        if i%2:traz('potted_plant_04',(SHX+.28,SHY-.05,z),80*i,.95)
        else:traz('book_encyclopedia_set_01',(SHX+.0,SHY-.04,z),0,.88,so=range(0,9))
if Q!=2:traz('modern_arm_chair_01',(1.16,-.62,Z0),-38,1.0)
pl=traz('potted_plant_01',(-1.20,.28,Z0),20,1.12)
tA=seco('tapA',(.095,.036,.034),.98,esc=60,var=.4);tB=seco('tapB',(.20,.15,.095),.98,esc=60,var=.35);tC=seco('tapC',(.035,.040,.065),.98,esc=60,var=.4);tx,ty=-.02,-1.42
for i,(a,b,mm) in enumerate(((1.02,.86,tB),(.985,.825,tC),(.88,.72,tB),(.865,.705,tA))):par('tapete',(tx-a,ty-b,Z0),(tx+a,ty+b,Z0+.010+.0012*i),mm)
Lz=[];Fz=[]
for a,b in((.60,.50),(.40,.33),(.20,.165)):
    k=len(Lz);Lz+=[(tx+a*c+e_*c*.03,ty+b*s_+e_*s_*.03,Z0+.0155) for e_ in(0,1) for c,s_ in((1,0),(0,1),(-1,0),(0,-1))];Fz+=[(k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i) for i in range(4)]
malha('tapete',np.array(Lz),Fz,tB,suave=False)
for o in D.objects:
    if o.type=='LIGHT' and o.location.z>1.45 and o.data.type=='AREA' and o.location.y>.3:o.data.energy=.7
# ---------- luz da sala
def ar(p,a,t,e,c):area(p,a,t,e,c);C.objects[-1].visible_transmission=False
for o in D.objects:
    if o.type=='LIGHT':o.visible_transmission=False
if Q<3:
    ar((0,-.05,.62),(0,-3,-.3),.85,{1:44,2:15}[Q],(.16,.62,1));ar((-1.23,YW+.7,1.7),(-.2,-1.5,-.8),.7,60,(.42,.60,1));ar((0,.35,1.45),(0,.6,3),.5,.5,(.25,.7,1));ar((-1.5,-2.6,1.6),(1.2,.5,-.1),1.2,{1:30,2:22}[Q],(.45,.52,1));ar((1.7,-2.2,.9),(-.9,.4,-.3),1.0,{1:16,2:10}[Q],(1,.52,.30))
def leva(j,para,rot=None,esc=1,t=0):
    # tira a agua-viva do lugar: gira e aumenta em volta do proprio centro
    c=Vector(j.eixo(t));M=Matrix.Translation(para)@(rot or Matrix())@Matrix.Scale(esc,4)@Matrix.Translation(-c)
    for o in(j.sino,j.gon,j.tent,j.bra):o.matrix_world=M
    j.luz.location=Vector(para);j.luz.data.energy*=esc*esc
t={1:.35,2:.60,3:.30}[Q]
for j in JS:j.poe(t)
K1.poe(t);K2.poe(t);PL.poe(t);superficie(t);solta(t)
if Q==1:JS[0].luz.data.energy*=2.0
if Q==2:
    # ---------- o vidro vira pele de agua: sobe em volta do sino, com aneis
    R=JS[0].R;PC=(.0,-.27,.80);leva(JS[0],PC,Matrix.Rotation(math.radians(62),4,'X')@Matrix.Rotation(math.radians(4),4,'Y'),1.12,t);JS[0].luz.data.energy*=3
    some('vidro');n1,n2=330,460;gx2,gz2=np.meshgrid(np.linspace(-LX,LX,n1),np.linspace(.03,AG,n2),indexing='ij');cx0,cz0=-.02,.735;an=np.arctan2(gz2-cz0,gx2-cx0);ro=np.hypot(gx2-cx0,(gz2-cz0)*.97);Rb=R*(.70+.035*np.sin(3*an+1)+.02*np.sin(7*an));d=ro-Rb
    h=.17*(1+.24*np.sin(5*an+.6)+.16*np.sin(11*an+2)+.10*np.sin(17*an))*np.exp(-np.clip(d,0,1)/.036)+.0095*np.exp(-np.clip(d,0,1)/.17)*np.cos(d*62-.9)*np.clip(d/.05,0,1)+.0022*np.sin(gx2*23+gz2*17)+.0012*np.sin(gz2*41-gx2*13);bd=np.clip((LX-np.abs(gx2))/.05,0,1)*np.clip((AG-gz2)/.05,0,1)*np.clip((gz2-.03)/.05,0,1);h*=bd;V=np.stack([gx2,-.002-h,gz2],-1);F=gf(n1,n2);dq=d.reshape(-1)[F].min(1);F=F[dq>-.004]
    m,N,Lk,out=novo('pele');rf=N.new('ShaderNodeBsdfRefraction');rf.inputs['Roughness'].default_value=0;rf.inputs['IOR'].default_value=1.035;rf.inputs[0].default_value=(.86,.97,1,1);gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.05;fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.33;mx=N.new('ShaderNodeMixShader');Lk.new(conta(N,'MINIMUM',conta(N,'MULTIPLY',fr.outputs[0],.22),.10),mx.inputs[0]);Lk.new(rf.outputs[0],mx.inputs[1]);Lk.new(gl.outputs[0],mx.inputs[2]);lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;at=N.new('ShaderNodeAttribute');at.attribute_name='cor';e=N.new('ShaderNodeEmission');Lk.new(at.outputs[0],e.inputs[0]);Lk.new(conta(N,'ADD',conta(N,'MULTIPLY',conta(N,'POWER',lw.outputs['Facing'],2.5),1.0),.10),e.inputs[1]);a=N.new('ShaderNodeAddShader');Lk.new(mx.outputs[0],a.inputs[0]);Lk.new(e.outputs[0],a.inputs[1]);Lk.new(a.outputs[0],out)
    br=np.exp(-np.clip(d,0,1)/.05)[...,None]*np.array([.03,.50,.85])*.62+np.exp(-np.clip(d,0,1)/.22)[...,None]*np.array([.02,.13,.26])+(np.clip(np.cos(d*62-.9),0,1)**5*np.exp(-np.clip(d,0,1)/.16)*np.clip(d/.05,0,1)*bd)[...,None]*np.array([.10,.62,.85])*1.5;pv=malha('pele',V,F,m,br.reshape(-1,3));pv.visible_shadow=False
    # gotas
    rg=np.random.default_rng(3);G=[]
    for _ in range(170):
        a=rg.uniform(0,TAU);r_=R*rg.uniform(.75,1.75);p=np.array([cx0+r_*np.cos(a),-.10-rg.exponential(.11),cz0+r_*np.sin(a)*1.0-.03]);r1=.0016+.0062*rg.random()**3;G.append(EV*r1*np.array([1,1.25,1])+p)
    mg=D.materials.new('gota');mg.use_nodes=True;N=mg.node_tree.nodes;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(.75,.95,1,1);b.inputs['Roughness'].default_value=.02;b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.33;b.inputs['Emission Color'].default_value=(.05,.45,.8,1);b.inputs['Emission Strength'].default_value=.05
    malha('gotas',np.concatenate(G),np.concatenate([EF+k*len(EV) for k in range(len(G))]),mg)
if Q==3:
    some('ledp','friso','lamp','calha','vidro','fundo','lado','frente','po','sup','bolhas','topo')
    # agua ate perto do teto, com a pele vista de baixo
    AS=1.70;gx3,gy3=np.meshgrid(np.linspace(-XW,XW,420),np.linspace(-5,YW,560),indexing='ij');hh=lx=ly=0
    for k,n,f in ONDAS+[(np.array([6.,3.]),2,1.),(np.array([-4.,7.]),2,2.)]:
        k=k*.42;p=k[0]*gx3+k[1]*gy3+f+n*.7;a=.10/np.hypot(*k)*.42;hh=hh+a*np.sin(p);lx=lx+a*k[0]*np.cos(p);ly=ly+a*k[1]*np.cos(p)
    b=np.clip(1-np.hypot(lx-.01,ly+.03)/.075,0,1)**1.5*(.25+.75*np.exp(-((gy3+.6)/1.3)**2));SU=malha('sup',np.stack([gx3,gy3,AS+hh],-1),gf(420,560),D.materials['sup'],(b[...,None]*np.array([.30,.95,1.15])*.42+np.array([.004,.040,.075])).reshape(-1,3));SU.visible_shadow=False
    # nevoa azul tambem nos moveis
    for m in D.materials:
        if m.name.split('.')[0] in('gel','gonada','tent','braco','areia','pedra','peixe','neon','coral','folha','sup','bolha','po','vidro','fundo') or not m.use_nodes or m.name.startswith(('Dots','lado')):continue
        N,L=m.node_tree.nodes,m.node_tree.links;o=next((n for n in N if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links:continue
        sh=o.inputs[0].links[0].from_socket;f,nc=nevoa(N);e=N.new('ShaderNodeEmission');L.new(nc,e.inputs[0]);mx=N.new('ShaderNodeMixShader');L.new(f,mx.inputs[0]);L.new(sh,mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
    # caustica do quarto inteiro
    l=D.lights['topo'];l.energy=1500;l.spot_size=math.radians(105);l.spot_blend=.6;l.shadow_soft_size=.004;o=D.objects.new('topoQ',l);C.objects.link(o);o.location=(-.1,-1.3,4.3);[setattr(D.objects[n],'visible_shadow',False) for n in('teto',)]
    for n in l.node_tree.nodes:
        if n.type=='TEX_VORONOI':n.inputs['Scale'].default_value*=.62
    leva(JS[0],(-.20,-1.75,.60),Matrix.Rotation(math.radians(-13),4,'Y')@Matrix.Rotation(math.radians(8),4,'X'),2.25,t);leva(JS[1],(.98,-.55,1.12),Matrix.Rotation(math.radians(14),4,'Y'),2.6,t);leva(JS[2],(-1.30,-.35,1.02),Matrix.Rotation(math.radians(-10),4,'Y'),2.4,t);JS[0].luz.data.energy*=2.2
    # peixes grandes soltos pelo quarto: em volta dela, diante dos livros, sobre a poltrona
    for o in(K1.o,K2.o):o.hide_render=True
    K1.tam=.21;K1.cv=[dict(x=0,y=-1.5,rx=.98,ry=1.0,z=.10,rz=.17,f=.75,n=7,m=2),dict(x=.15,y=-.9,rx=1.25,ry=.8,z=.98,rz=.14,f=2.75,n=5,m=2,s=-1)];K1.o.hide_render=False;K2.tam=.105;K2.cv=[dict(x=.05+.05*j,y=-1.0+.05*j,rx=1.15-.05*j,ry=.95-.04*j,z=.40+.075*j+(j%2)*.03,rz=.20,f=3.3+.12*j,n=9,m=3,bal=.10) for j in range(5)];K2.o.hide_render=False;K1.poe(t);K2.poe(t)
    # livros soltos na agua
    E_=lambda a,b,c:Matrix.Rotation(a,4,'X')@Matrix.Rotation(b,4,'Y')@Matrix.Rotation(c,4,'Z')
    for p,r_,k in(((.66,-1.15,.62),E_(.9,.5,.4),3),((.52,-.45,1.22),E_(-.5,.9,1.2),7),((-.92,-1.35,-.12),E_(1.2,-.4,.3),5)):traz('book_encyclopedia_set_01',p,0,1.0,so=[k],rot=r_)
    # bolhas e particulas do quarto
    rg=np.random.default_rng(9);G=[]
    for k in range(150):
        q=rg.random();c=((-.95,-.6),(.62,-1.3),(1.0,.1))[k%3];z=Z0+q*(AS-Z0-.05);r1=(.004+.013*rg.random()**2.5)*(.7+.5*q);G.append(EV*r1*np.array([1,1,.88])+np.array([c[0]+rg.normal(0,.05+.07*q),c[1]+rg.normal(0,.05+.07*q),z]))
    malha('bolhas',np.concatenate(G),np.concatenate([EF+k*len(EV) for k in range(len(G))]),MBO).visible_shadow=False
    G=[PV*(.0009+.0022*rg.random()**3)+np.array([rg.uniform(-1.7,1.7),rg.uniform(-3.3,.6),rg.uniform(Z0,AS)]) for _ in range(900)];o=malha('po',np.concatenate(G),np.concatenate([PF+k*len(PV) for k in range(len(G))]),mp_);o.visible_shadow=o.visible_diffuse=False
    ar((0,-4.6,1.0),(0,0,.2),1.6,60,(.35,.62,1));ar((-.6,-1.6,1.2),(1.4,.6,-.1),1.0,34,(.55,.75,1));ar((0,-1.0,1.55),(0,-1,-1),2.2,22,(.12,.55,.85))
cam.location=CAMP[0];cam.rotation_euler=(Vector(CAMP[1])-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=CAMP[2];foco={1:(0,0,.6),2:(-.02,-.30,.80),3:(-.20,-1.8,.6)}[Q];cd.dof.focus_distance=(Vector(foco)-cam.location).length;cd.dof.aperture_fstop={1:2.0,2:2.8,3:2.8}[Q]
bpy.context.view_layer.update()
S.render.engine='CYCLES';y=S.cycles;y.samples=AM_;y.use_adaptive_sampling=True;y.adaptive_threshold=.03;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.max_bounces=5;y.diffuse_bounces=2;y.glossy_bounces=3;y.transmission_bounces=4;y.transparent_max_bounces=28;y.caustics_reflective=y.caustics_refractive=False;y.sample_clamp_indirect=3
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=ESC_;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure={1:.55,2:.35,3:.25}[Q];S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='16'
from bpy_extras.object_utils import world_to_camera_view as w2c
os.makedirs(os.path.dirname(OUTF) or '.',exist_ok=True)
pts={3:((-XW-3,-1,Z0),(XW+3,-1,Z0),(XW+3,-1,1.6),(-XW-3,-1,1.6),(-XW,YW,1.62),(XW,YW,1.62))}.get(Q,((-LX,0,.05),(LX,0,.05),(LX,0,AG),(-LX,0,AG),(-LX,LY,AG),(LX,LY,AG)))
open(OUTF+'.txt','w').write(' '.join(f'{v:.5f}' for p in pts for v in w2c(S,cam,Vector(p))[:2]));S.render.filepath=OUTF+'.png';bpy.ops.render.render(write_still=True);print('PRONTO',Q)
