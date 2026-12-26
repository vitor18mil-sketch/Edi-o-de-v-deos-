# O quarto que enche.  quarto.py N saida escala amostras  (N=1 e 3: quadro parado)
# quarto.py 2 PASTA escala amostras ini fim passo  (travessia animada, 24 fps)    (usa ../teste-aquario/cena.py; moveis CC0 em $PH)
import sys,os,math
AQ=os.path.dirname(os.path.abspath(__file__));Q,OUTF,ESC_,AM_=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);PH=os.environ['PH']
# N=4: o video inteiro (quarto.py 4 PASTA escala amostras ini fim passo): monta como a travessia e deixa o filme.py mandar no tempo
FILME=Q==4
if FILME:Q=2
AT=4.2 if FILME else 0.
src=open(AQ+'/../teste-aquario/cena.py').read();src=src[:src.index("S.render.engine='CYCLES'")];i=src.index("painel('movel',");j=src.index("# bolhas e particulas");src=src[:i]+src[j:]
CAMP={1:((.34,-3.95,.50),(.13,.2,.36),35),2:((-1.34,-1.72,.86),(-.03,-.20,.70),39),3:((.16,-4.15,.22),(.08,.3,.36),30)}[Q]
# distancia da camera ate a agua: no quarto cheio a nevoa comeca na lente
fy={1:-3.95,2:-1.15,3:0}[Q];src=src.replace("CAMY=-2.45","CAMY=%f"%fy)
if Q==3:src=src.replace("def nevoa(N,dens=1.15)","def nevoa(N,dens=.15)").replace("f,_=nevoa(N,.8)","f,_=nevoa(N,.10)").replace("rampa(N,conta(N,'DIVIDE',s.outputs[2],AG),NEV)","rampa(N,conta(N,'DIVIDE',conta(N,'ADD',s.outputs[2],.85),2.8),NEV)")
if FILME:
    i=src.index('def nevoa(N');j=src.index('def novo(n)');src=src[:i]+open(AQ+'/nevoa.py').read()+src[j:]
elif Q<3:src=src.replace("z=conta(N,'MAXIMUM',conta(N,'SUBTRACT',cd.outputs['View Z Depth'],-CAMY),0)","ge=N.new('ShaderNodeNewGeometry');sa,sb=N.new('ShaderNodeSeparateXYZ'),N.new('ShaderNodeSeparateXYZ');N.id_data.links.new(ge.outputs['Position'],sa.inputs[0]);N.id_data.links.new(ge.outputs['Incoming'],sb.inputs[0]);z=conta(N,'DIVIDE',conta(N,'MAXIMUM',sa.outputs[1],0),conta(N,'MAXIMUM',conta(N,'ABSOLUTE',sb.outputs[1]),.25))").replace('dens=1.15','dens=1.0')
QUAD=list(map(int,sys.argv[5:8])) if Q==2 else None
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
nv=traz('book_encyclopedia_set_01',(0,0,0));bpy.context.view_layer.update();LIV=[]
for o in sorted([o for o in nv if o.type=='MESH'],key=lambda o:o.name):
    P=np.array([o.matrix_world@v.co for v in o.data.vertices]);a,b=P.min(0),P.max(0);me=o.data.copy();me.vertices.foreach_set('co',(P-[(a[0]+b[0])/2,(a[1]+b[1])/2,a[2]]).astype(np.float32).ravel());me.update();LIV.append((me,b-a));m=me.materials[0]
N,L=m.node_tree.nodes,m.node_tree.links;bs=next(n for n in N if n.type=='BSDF_PRINCIPLED');c=bs.inputs['Base Color'].links[0].from_socket;hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.12;hs.inputs['Value'].default_value=3.0;L.new(c,hs.inputs['Color']);oi=N.new('ShaderNodeObjectInfo');mv=N.new('ShaderNodeVectorMath');mv.operation='MULTIPLY';L.new(hs.outputs[0],mv.inputs[0]);L.new(oi.outputs['Color'],mv.inputs[1]);L.new(mv.outputs[0],bs.inputs['Base Color'])
for o in nv:D.objects.remove(o)
CAPA=[(.42,.05,.06),(.05,.12,.30),(.05,.22,.15),(.55,.46,.33),(.10,.10,.13),(.04,.26,.30),(.36,.14,.05),(.24,.08,.22),(.62,.58,.50),(.13,.17,.24)]
def livro(k,M,e):
    o=D.objects.new('livro',LIV[k][0]);C.objects.link(o);o.matrix_world=M@Matrix.Diagonal((*e,1));o.color=(*CAPA[rb2.integers(len(CAPA))],1);return o
for i,z in enumerate(PRA):
    if i==0:traz('potted_plant_04',(SHX-.30,SHY-.05,z),30,1.2);traz('standing_picture_frame_01',(SHX+.2,SHY-.08,z),-80,1.0);continue
    vao=PRA[i-1]-z-.045;x=SHX-.50+rb2.uniform(0,.05);fim=SHX+.50;enf=[SHX-.02,SHX+.24,SHX-.26,SHX+.10,SHX+.30,SHX-.12][i-1]
    while x<fim:
        if enf is not None and x>enf:
            g=x+.02
            if i%2:traz('potted_plant_04',(g+.075,SHY-.05,z),80*i,min(.95,vao/.27));x=g+.17
            else:
                zz=z
                for _ in range(3):
                    k=rb2.integers(12);d=LIV[k][1];e=rb2.uniform(.78,.95);livro(k,Matrix.Translation((g+.10,SHY-.05,zz+d[0]*e/2))@Matrix.Rotation(math.radians(rb2.uniform(-7,7)),4,'Z')@Matrix.Rotation(math.radians(90),4,'Y')@Matrix.Translation((0,0,-d[2]*e/2)),(e,e,e));zz+=d[0]*e
                x=g+.24
            enf=None;continue
        k=rb2.integers(12);d=LIV[k][1];e=min(rb2.uniform(.68,1.0),vao/d[2]);l=rb2.uniform(.7,1.35);w=d[0]*l
        if x+w>fim:break
        livro(k,Matrix.Translation((x+w/2,SHY-.04+rb2.uniform(-.018,.012),z)),(l,e,e));x+=w+.0012
        if rb2.random()<.10:
            k=rb2.integers(12);d=LIV[k][1];e=min(.8,vao/d[2]*.9);livro(k,Matrix.Translation((x+d[0]/2+.004,SHY-.04,z))@Matrix.Rotation(math.radians(13),4,'Y')@Matrix.Translation((d[0]/2,0,0)),(1,e,e));x+=d[0]+.055
if Q!=2 or FILME:traz('modern_arm_chair_01',(1.16,-.62,Z0),-38,1.0)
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
    D.objects['teto'].visible_shadow=False
    if Q==1:ar((-.2,-2.2,1.75),(-.1,-1.3,-1),1.5,34,(.30,.52,1));ar((0,-1.0,.15),(0,.2,-.6),.8,7,(.16,.62,1))
    ar((0,-.05,.62),(0,-3,-.3),.85,{1:70,2:15}[Q],(.16,.62,1));ar((-1.23,YW+.7,1.7),(-.2,-1.5,-.8),.7,60,(.42,.60,1));ar((0,.35,1.45),(0,.6,3),.5,.5,(.25,.7,1));ar((-1.5,-2.6,1.6),(1.2,.5,-.1),1.2,{1:30,2:22}[Q],(.45,.52,1));ar((1.7,-2.2,.9),(-.9,.4,-.3),1.0,{1:16,2:10}[Q],(1,.52,.30))
def leva(j,para,rot=None,esc=1,t=0):
    # tira a agua-viva do lugar: gira e aumenta em volta do proprio centro
    c=Vector(j.eixo(t));M=Matrix.Translation(para)@(rot or Matrix())@Matrix.Scale(esc,4)@Matrix.Translation(-c)
    for o in(j.sino,j.gon,j.tent,j.bra):o.matrix_world=M
    j.luz.location=Vector(para);j.luz.data.energy*=esc*esc
t={1:.35,2:.60,3:.30}[Q]
for j in JS:j.poe(t)
K1.poe(t);K2.poe(t);PL.poe(t);superficie(t);solta(t);balanca(t)
if Q==1:JS[0].luz.data.energy*=2.0
if Q==2:exec(compile(open(AQ+'/travessia.py').read(),'travessia','exec'))
if FILME:exec(compile(open(AQ+'/filme.py').read(),'filme','exec'))
if Q==3:
    some('friso','lamp','vidro','fundo','frente','po','sup','bolhas','topo')
    # agua ate perto do teto, com a pele vista de baixo
    AS=1.70;gx3,gy3=np.meshgrid(np.linspace(-XW,XW,420),np.linspace(-5,YW,560),indexing='ij');hh=lx=ly=0
    for k,n,f in ONDAS+[(np.array([6.,3.]),2,1.),(np.array([-4.,7.]),2,2.)]:
        k=k*.42;p=k[0]*gx3+k[1]*gy3+f+n*.7;a=.10/np.hypot(*k)*.42;hh=hh+a*np.sin(p);lx=lx+a*k[0]*np.cos(p);ly=ly+a*k[1]*np.cos(p)
    b=np.clip(1-np.hypot(lx-.01,ly+.03)/.075,0,1)**1.5*(.25+.75*np.exp(-((gy3+.6)/1.3)**2));SU=malha('sup',np.stack([gx3,gy3,AS+hh],-1),gf(420,560),D.materials['sup'],(b[...,None]*np.array([.22,.80,1.05])*.26+np.array([.003,.026,.055])).reshape(-1,3));SU.visible_shadow=False
    for m in D.materials:
        if m.name.startswith('silic'):next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=2.6
        if m.name.startswith('led'):next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=.9
        if m.name.startswith('lado'):m.node_tree.nodes.clear();N=m.node_tree.nodes;oo=N.new('ShaderNodeOutputMaterial');tt=N.new('ShaderNodeBsdfTransparent');tt.inputs[0].default_value=(.55,.78,.88,1);m.node_tree.links.new(tt.outputs[0],oo.inputs[0])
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
    for p,r_,k in(((.66,-1.15,.62),E_(.9,.5,.4),3),((.52,-.45,1.22),E_(-.5,.9,1.2),7),((-.92,-1.35,-.12),E_(1.2,-.4,.3),5)):livro(k,Matrix.Translation(p)@r_,(1,1,1))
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
def grava(f):
    bpy.context.view_layer.update();open(f+'.txt','w').write(' '.join(f'{v:.5f}' for p in pts for v in w2c(S,cam,Vector(p))[:2])+(extra() if FILME else ''));S.render.filepath=f+'_.png';bpy.ops.render.render(write_still=True);os.replace(f+'_.png',f+'.png')
if Q!=2:grava(OUTF)
else:
    import time
    S.render.use_motion_blur=True;S.render.motion_blur_shutter=.5;S.render.motion_blur_position='CENTER';y.transmission_bounces=6;os.makedirs(OUTF,exist_ok=True)
    for f in range(*QUAD):
        a=f'{OUTF}/{f:04d}'
        if os.path.exists(a+'.png'):continue
        t0=time.time();quadro(f/24);t1=time.time();grava(a);(par(f,a) if FILME else 0);print('Q',f,round(t1-t0,1),round(time.time()-t1,1),flush=True)
print('PRONTO',Q)
