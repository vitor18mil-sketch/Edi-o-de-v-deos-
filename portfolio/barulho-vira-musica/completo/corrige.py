# corrige.py (gerado de filme.py): so uma faixa horizontal do quadro. MODO=fundo (remix sem letra), final (sem logo, @ mais cedo) ou letras (so as letras do Remix, fundo transparente). filme.py pasta escala amostras ambiente(H|R|S|E|N) quadros...   -> pasta/<amb>/<quadro>.png (so a faixa visivel)
import bpy,math,sys,os,random,time,mathutils as M
A_='/tmp/claude-0/s/699197924864/scratchpad/bm/';sys.path.insert(0,A_);from fone2 import *;from roteiro import *
out,esc,am,ENV=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];FR=[int(x) for x in sys.argv[5:]];MODO=os.environ['MODO'];Y0,Y1=[float(x) for x in os.environ['BANDA'].split(',')]
if MODO=='letras':janela=lambda f,e:(0,1)
s=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
RX=lambda g:M.Matrix.Rotation(math.radians(g),3,'X');RY=lambda g:M.Matrix.Rotation(math.radians(g),3,'Y');RZ=lambda g:M.Matrix.Rotation(math.radians(g),3,'Z')
# ---------- acabamento de cada ambiente
MET=(.80,.66,.50) if ENV!='E' else (.72,.70,.76)
FTE=dict(H='inter-tight-500-normal',R='instrument-serif-400-italic',S='bodoni-moda-400-normal',E='hanken-grotesk-300-normal',N='instrument-serif-400-normal')
P=dict(
H=dict(fundo=(.030,.027,.027),corpo=(.038,.036,.042),cm=.9,cr=.36,couro=(.018,.016,.019),texto=(.93,.88,.80),rim=(1,.80,.58),rim2=(1,.90,.78),mundo=.015),
R=dict(fundo=(.050,.0016,.007),corpo=(.085,.005,.011),cm=0.,cr=.32,couro=(.050,.004,.008),texto=(.95,.84,.72),rim=(1,.66,.48),rim2=(1,.88,.76),mundo=.02),
S=dict(fundo=(.56,.41,.28),corpo=(.68,.60,.50),cm=0.,cr=.42,couro=(.30,.125,.052),texto=(.060,.030,.018),rim=(1,.93,.84),rim2=(1,.95,.88),mundo=.10),
E=dict(fundo=(.006,.005,.010),corpo=(.62,.60,.64),cm=1.,cr=.22,couro=(.020,.017,.026),texto=(.93,.91,.97),rim=(.60,.42,1.),rim2=(.86,.80,1.),mundo=.012),
N=dict(fundo=(.020,.012,.034),corpo=(.038,.036,.042),cm=.9,cr=.36,couro=(.018,.016,.019),texto=(.93,.90,.86),rim=(.62,.44,1.),rim2=(1,.90,.78),mundo=.012))[ENV]
F,LD,AR=fone(P['corpo'],P['couro'])
def bs(n):return bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs
b=bs('corpo');b['Metallic'].default_value=P['cm'];b['Roughness'].default_value=P['cr'];b['Coat Weight'].default_value=.0 if P['cm'] else .25
for n in('aluminio','escovado'):b=bs(n);b['Base Color'].default_value=(*MET,1);b['Metallic'].default_value=1;b['Roughness'].default_value=.17 if n=='aluminio' else .30
T=bpy.data.materials['escovado'].node_tree;t=T.nodes.new('ShaderNodeTangent');t.direction_type='RADIAL';t.axis='X';T.links.new(t.outputs[0],T.nodes['Principled BSDF'].inputs['Tangent']);bs('escovado')['Anisotropic'].default_value=.85
for n in T.nodes:
    if n.type=='BUMP':n.inputs['Strength'].default_value=.10
b=bs('couro');b['Roughness'].default_value=.46;b['Coat Weight'].default_value=.10;b['Sheen Weight'].default_value=.05
for n in bpy.data.materials['couro'].node_tree.nodes:
    if n.type=='TEX_VORONOI':n.inputs['Scale'].default_value=150
    if n.type=='BUMP':n.inputs['Strength'].default_value=.16
bs('cone')['Base Color'].default_value=(.014,.012,.014,1);bs('placa')['Base Color'].default_value=(.010,.009,.011,1)
for _,pe in LD:pe['ima'].location.x+=.045
FONEOB=[o for o in s.objects if o.type=='MESH']
def area(loc,alvo,tam,e,cor=(1,1,1),ty=None):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.color=cor;d.size=tam
    if ty:d.shape='RECTANGLE';d.size_y=ty
    o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
def malha(n,v,f,m,liso=True):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f)
    for p in me.polygons:p.use_smooth=liso
    me.materials.append(m);o=bpy.data.objects.new(n,me);s.collection.objects.link(o);return o
def spot(loc,alvo,e,cor,ang,mol=.03,raio=.02):
    d=bpy.data.lights.new('s','SPOT');d.energy=e;d.color=cor;d.spot_size=math.radians(ang);d.spot_blend=mol;d.shadow_soft_size=raio;o=bpy.data.objects.new('s',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
NC=[0]
def grupo(obs):NC[0]+=1;c=bpy.data.collections.new('lk%d'%NC[0]);[c.objects.link(o) for o in obs];return c
def so(luz,obs):luz.light_linking.receiver_collection=grupo(obs)
# ---------- lugar
YF=3.2;pm=mat('parede',P['fundo'],.75);VIVO=[]        # VIVO: funcoes que mexem o lugar a cada quadro
def plano():
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.scale=(40,40,1);o.location=(0,YF,0);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(pm);return o
def bate(f,ls,q=3.4):
    b=[f-x for x in ls if f>=x];return math.exp(-min(b)/q) if b else 0.
def ch(o,c,f):o.keyframe_insert(c,frame=f)
if ENV=='R':
    nx,nz=900,60;v=[];f=[]
    for iz in range(nz+1):
        z=-6+12*iz/nz
        for ix in range(nx+1):x=-6+12*ix/nx;u=x+.05*math.sin(z*.9+x*2);v.append((x,.30*math.sin(u*7.2+.9*math.sin(u*1.9))+.09*math.sin(u*17+1.3),z))
    for iz in range(nz):
        for ix in range(nx):q=iz*(nx+1)+ix;f.append((q,q+1,q+nx+2,q+nx+1))
    PA=malha('cortina',v,f,pm);PA.location=(0,YF,0);q=pm.node_tree.nodes['Principled BSDF'].inputs;q['Sheen Weight'].default_value=.5;q['Sheen Tint'].default_value=(1,.12,.12,1);q['Roughness'].default_value=.8
    n=tex(pm,'ShaderNodeTexNoise',90,Detail=4);rel(pm,n.outputs[0],.12,.01)
    PA.shape_key_add(name='b');sk=PA.shape_key_add(name='onda')
    for i,p in enumerate(PA.data.vertices):x,y,z=p.co;sk.data[i].co=(x+.10*math.sin(z*1.3+x*.7),y*1.05+.16*math.sin(x*2.1+z*1.1),z)
    L1=spot((-2.4,-3.,6.),(.1,YF,.1),2300,(1,.50,.38),44,.55,.3);so(L1,[PA]);L2=area((3.8,1.,-3.),(0,YF,-1.),1.,70,(1,.25,.2));so(L2,[PA])
    def viv(f):
        PA.location.x=.10*math.sin(f*.035);ch(PA,'location',f);sk.value=.5+.5*math.sin(f*.11);sk.keyframe_insert('value',frame=f)
        h=[180,192,204,216,276,300,432,492,504,528,540];L1.data.energy=2300*(.80+.75*bate(f,h,4.));L1.data.keyframe_insert('energy',frame=f)
    VIVO.append(viv)
elif ENV=='S':
    PA=plano();n=tex(pm,'ShaderNodeTexNoise',5,Detail=9,Roughness=.7);rel(pm,n.outputs[0],.22,.05)
    fm=mat('folha',(.1,.1,.1),.6);rg=random.Random(4)
    def palma(o,dire,comp,cur,n=21):
        dire=V(dire).normalized();lat=dire.cross(V((0,1,0))).normalized();v=[];f=[]
        for i in range(n):
            t=(i+1.5)/n;p=dire*comp*t+V((0,0,-1))*cur*t*t;tam=comp*.40*math.sin(math.pi*min(1,.12+.92*t))**.7
            for sd in(-1,1):
                a=(lat*sd*1.0+dire*(.55+.3*t)+V((0,0,-.25))).normalized();w=dire*comp*.0185;k=len(v);m_=p+a*tam*.45;v+=[p-w*.4,p+w*.4,m_+w,p+a*tam*(1+rg.uniform(-.06,.06)),m_-w];f.append((k,k+1,k+2,k+3,k+4))
        for i in range(24):
            t=i/24;t2=(i+1)/24;q=lambda t:dire*comp*t+V((0,0,-1))*cur*t*t;w=lat*.018;k=len(v);v+=[q(t)-w,q(t)+w,q(t2)+w,q(t2)-w];f.append((k,k+1,k+2,k+3))
        x=malha('f',v,f,fm,False);x.location=o;x.visible_camera=x.visible_glossy=x.visible_diffuse=False;return x
    FO_=[palma((-3.6,-1.2,3.3),(1,0,-.42),3.5,.9),palma((-3.9,-1.0,1.1),(1,0,-.10),2.9,1.0),palma((1.9,-1.4,4.4),(-.25,0,-1),2.7,.2)]
    d=bpy.data.lights.new('sol','SUN');d.energy=8.5;d.color=(1,.86,.68);d.angle=math.radians(.5);sol=bpy.data.objects.new('sol',d);s.collection.objects.link(sol);sol.rotation_euler=(V((.42,1,-.50))).to_track_quat('-Z','Y').to_euler();so(sol,[PA]);sol.light_linking.blocker_collection=grupo(FO_)
    def viv(f):                                      # folhas balancam no suingue: um tempo e meio
        for i,o in enumerate(FO_):o.rotation_euler=(0,math.radians(4.2*math.sin(2*math.pi*(f/24)+i*1.1)+2.2*math.sin(2*math.pi*f/36+i)),math.radians(5*math.sin(2*math.pi*f/48+i)));ch(o,'rotation_euler',f)
    VIVO.append(viv)
elif ENV=='E':
    PA=plano();pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35;BR=[]
    for i in range(-5,6):
        dz=abs(i);bm_=bpy.data.materials.new('b');bm_.use_nodes=True;q=bm_.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(0,0,0,1);q['Emission Color'].default_value=(.36,.16,1.,1)
        bpy.ops.mesh.primitive_cylinder_add(radius=.016,depth=9,vertices=24,location=(i*.52,YF-.35-.12*dz,1.98-4.5));o=bpy.context.object;o.data.materials.append(bm_);BR.append((i,o,q['Emission Strength'],.12+.88*math.exp(-((dz-1.9)/1.1)**2)))
    def viv(f):                                      # as barras acendem em sequencia, uma a cada meio tempo
        topo=1.84 if f<420 else mx(1.84,.78,ease(L(f,452,462)))
        for i,o,em,k in BR:
            q=f-324;pos=(q/6)%6;d=min(abs(abs(i)-pos),6-abs(abs(i)-pos));em.default_value=5.5*k*(.42+1.15*math.exp(-(d/.75)**2)+.35*bate(f,range(324,660,12),3.));em.keyframe_insert('default_value',frame=f)
            o.location.z=topo-4.5+.10*bate(f-abs(i)*.8,range(324,660,12),3.);ch(o,'location',f)
    VIVO.append(viv)
else:
    PA=plano();n=tex(pm,'ShaderNodeTexNoise',4,Detail=10,Roughness=.72);rel(pm,n.outputs[0],.30,.05)
    if ENV=='H':
        L1=spot((0,-9.,.05),(0,YF,-.35),30000,(1,.50,.20),14.6,.02,.01);so(L1,[PA]);L2=spot((0,-6.,.05),(0,YF,-.35),900,(1,.55,.28),50,1.,.5);so(L2,[PA]);SIL=[]
        def viv(f):
            h=[84,132,96,120,144,168,420]+list(range(468,564,12));k=bate(f,h,4.);a=14.6*(eo(L(f,83,90)) if f<200 else 1)*(1+.055*k);L1.data.spot_size=math.radians(max(1.,a));L1.data.energy=30000*(1+.25*k)*(L(f,83,84) if f<200 else 1);L2.data.energy=900*(L(f,83,84) if f<200 else 1)
            for q,c in((L1.data,'spot_size'),(L1.data,'energy'),(L2.data,'energy')):q.keyframe_insert(c,frame=f)
        VIVO.append(viv)
    else:
        L1=spot((0,-3.,5.4),(0,YF,.0),1500,(.62,.20,1.),62,1.,.4);so(L1,[PA])
        def viv(f):L1.data.energy=1500*(1+.9*math.exp(-max(0,f-600)/7.)*(f>=600))*ease(L(f,560,580));L1.data.keyframe_insert('energy',frame=f)
        VIVO.append(viv)
# ---------- luz de estudio, so no fone e na letra
AL=[area((-3.4,.9,.6),(0,0,.1),.5,360,P['rim'],5.),area((3.3,1.2,.4),(0,0,.0),.4,300,P['rim2'],5.),area((0,.4,4.2),(0,0,0),2.4,190,P['rim2'],1.1),area((-2.6,-5.2,1.8),(0,0,-.1),1.0,115,(1,.96,.92),4.),area((3.6,-3.8,-.4),(0,0,-.3),.5,70,P['rim'],3.5)]
AE=[o.data.energy*(.55 if i in(1,3) and ENV in 'HN' else 1.) for i,o in enumerate(AL)]
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.97,.94,1);w.node_tree.nodes['Background'].inputs[1].default_value=P['mundo']
# ---------- barulhos em silhueta dentro do circulo de luz (so no hip-hop)
SOMB=[]
if ENV=='H' and any(84<=f<186 for f in FR):
    sm=mat('silhueta',(.004,.004,.004),.5)
    def silh(n,alto,rot):
        a0=set(s.objects);bpy.ops.import_scene.gltf(filepath=A_+f'a/{n}_2k/{n}.gltf');NO=[o for o in s.objects if o not in a0];rz=bpy.data.objects.new('i',None);ex=bpy.data.objects.new(n,None);s.collection.objects.link(rz);s.collection.objects.link(ex);rz.parent=ex
        for o in NO:
            if o.parent is None:o.parent=rz
        rz.rotation_euler=[math.radians(x) for x in rot];bpy.context.view_layer.update();ME=[o for o in NO if o.type=='MESH'];q=[o.matrix_world@V(c) for o in ME for c in o.bound_box];mi=V([min(p[i] for p in q) for i in range(3)]);ma=V([max(p[i] for p in q) for i in range(3)]);k=alto/max(ma-mi);rz.scale=(k,)*3;rz.location=-(mi+ma)/2*k
        for o in ME:
            o.visible_shadow=False
            for i in range(len(o.data.materials)):
                if 'Glass' in (o.data.materials[i].name if o.data.materials[i] else ''):o.hide_render=True
                o.data.materials[i]=sm
        return ex,ME
    SOMB=[(silh('cross_pein_hammer',1.0,(0,0,0)),(84,132),(0,-62,0),(0,34,0)),(silh('brass_pan_01',1.15,(0,0,0)),(96,144),(78,10,0),(0,-12,0)),(silh('alarm_clock_01',.86,(0,0,0)),(108,156),(4,0,10),(0,9,0)),(silh('Megaphone_01',1.0,(0,0,0)),(120,),(6,-8,30),(0,-10,0))]
# ---------- letras: planas, cada letra troca de fonte ao entrar (remix) ate parar na fonte do lugar
FN={k:bpy.data.fonts.load(A_+'fo/'+v+'.ttf') for k,v in FTE.items()};FN['r']=bpy.data.fonts.load(A_+'fo/inter-tight-400-normal.ttf')
def tinta():
    m=bpy.data.materials.new('texto');m.use_nodes=True;T=m.node_tree;[T.nodes.remove(x) for x in list(T.nodes) if x.type!='OUTPUT_MATERIAL'];o=T.nodes[0];oi=T.nodes.new('ShaderNodeObjectInfo');e=T.nodes.new('ShaderNodeEmission');t=T.nodes.new('ShaderNodeBsdfTransparent');x=T.nodes.new('ShaderNodeMixShader');e.inputs[0].default_value=(*P['texto'],1);e.inputs[1].default_value=1.75 if ENV!='S' else .6
    T.links.new(oi.outputs['Alpha'],x.inputs[0]);T.links.new(t.outputs[0],x.inputs[1]);T.links.new(e.outputs[0],x.inputs[2]);T.links.new(x.outputs[0],o.inputs[0]);return m
TM=tinta();TX=[];LET=[]
def medida(tx,fo,tam,esp):
    c=bpy.data.curves.new('m','FONT');c.body=tx+'|';c.font=fo;c.size=tam;c.space_character=esp;o=bpy.data.objects.new('m',c);s.collection.objects.link(o);bpy.context.view_layer.update();a=max(v[0] for v in o.bound_box);c.body='|';bpy.context.view_layer.update();b=max(v[0] for v in o.bound_box);bpy.data.objects.remove(o);return a-b
def palavra(tx,tam,z,y,ent,sai,fo=None,esp=1.,vagas=None,passo=1.,troca=True,x0=0.):
    f0=FN[fo or ENV];total=medida(tx,f0,tam,esp) if vagas is None else 0
    for i,c_ in enumerate(tx):
        if c_==' ':continue
        ocs=[]
        a=(medida(tx[:i],f0,tam,esp) if i else 0.);wi=medida(c_,f0,tam,esp);cx=(x0-total/2+a+wi/2) if vagas is None else vagas[i]
        for k in(('HRSE' if troca else '')+'*'):
            fnt=f0 if k=='*' else FN[k]
            if k==(fo or ENV) and k!='*':continue
            d=bpy.data.curves.new('g','FONT');d.body=c_;d.font=fnt;d.size=tam;d.align_x='CENTER';d.resolution_u=32;d.materials.append(TM);o=bpy.data.objects.new('g_'+c_,d);s.collection.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.visible_shadow=o.visible_glossy=o.visible_diffuse=False;ocs.append(o)
        TX.append((ocs,V((cx,y,z)),i*passo,ent,sai,vagas is not None))
usa=lambda a,b:any(a<=f<=b for f in FR)
if ENV=='H' and usa(84,184):palavra('Agora é',.34,2.02,1.2,85,168,passo=.7);palavra('música',1.22,1.05,1.2,95,170)
if ENV=='R' and usa(174,236):palavra('Rock',.98,-.90,.6,181,221)
if ENV=='S' and usa(222,284):palavra('Samba',.62,-.90,.6,229,268)
if ENV=='E' and usa(322,425):palavra('Eletrônica',.50,2.00,1.2,326,414,esp=1.10,passo=.8)
if MODO=='letras':
  for ENV_ in 'HRSE':
    n0=len(TX);palavra('Remix',1.22*{'R':1.24,'S':1.,'E':1.04}.get(ENV_,1.),1.06,1.2,466,999,vagas=(-1.15,-.45,.33,.96,1.30),troca=False,fo=ENV_)
    for i in range(n0,len(TX)):LET.append((ENV_,i-n0,TX[i][0][0]))
LG=None
if ENV=='N':
    palavra('Esse fone não existe.',.40,2.00,1.2,570,999,fo='N',passo=.45);palavra('O comercial, sim.',.40,1.54,1.2,582,999,fo='R',passo=.45)
    lm=bpy.data.materials.new('logo');lm.use_nodes=True;n=lm.node_tree.nodes;k=lm.node_tree.links;[n.remove(x) for x in list(n) if x.type!='OUTPUT_MATERIAL'];sd_=n[0];ii=n.new('ShaderNodeTexImage');ii.image=bpy.data.images.load(A_+'a/logo.png');ii.interpolation='Cubic';ee=n.new('ShaderNodeEmission');tt=n.new('ShaderNodeBsdfTransparent');xx=n.new('ShaderNodeMixShader');mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';k.new(ii.outputs[0],ee.inputs[0]);k.new(ii.outputs[1],mu.inputs[0]);k.new(mu.outputs[0],xx.inputs[0]);k.new(tt.outputs[0],xx.inputs[1]);k.new(ee.outputs[0],xx.inputs[2]);k.new(xx.outputs[0],sd_.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1);LG=bpy.context.object;LG.scale=(1.9,1.9*210/1731,1);LG.rotation_euler=(math.pi/2,0,0);LG.location=(0,-1.2,-.80);LG.data.materials.append(lm)
    palavra('@vitorantonio.edita',.150,-1.15,-1.2,599,999,fo='r',esp=1.04,passo=.2,troca=False);palavra('Orçamento na DM',.150,-1.42,-1.2,603,999,fo='r',esp=1.04,passo=.2,troca=False)
TXOB=[o for t in TX for o in t[0]]+([LG] if LG else [])
for o in AL:so(o,FONEOB)
# ---------- movimento do fone e da camera: um so para todos os lugares
cd=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',cd);s.collection.objects.link(C);s.camera=C;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=60
BASE={id(o):(o.location.copy(),o.rotation_euler.copy()) for _,pe in LD for o in pe.values()};BASE.update({id(o):(o.location.copy(),o.rotation_euler.copy()) for o in AR.values()})
def seg(f,K,cur=ease):
    v=K[0][2];v=V(v) if isinstance(v,tuple) else v
    for a,b,w_,*c in K[1:]:
        w_=V(w_) if isinstance(w_,tuple) else w_
        if f>=a:v=v+(w_-v)*(c[0] if c else cur)(L(f,a,b))
    return v
MO=('placa','anel','cone','borda','domo')
SAI={'botao':(0,1.32),'disco':(1,1.00),'aro':(2,.73),'garfo':(3,.39),'pino-1':(3,.39),'pino1':(3,.39),'pinop-1':(3,.39),'pinop1':(3,.39),'almofada':(4,-.86),'costura':(4,-.86),'costas':(4,-.15),**{k:(5,-.50) for k in MO},'ima':(5,-.26)}
VOLTA={**{k:444 for k in MO+('ima','almofada','costura','costas')},'garfo':456,'pino-1':456,'pino1':456,'pinop-1':456,'pinop1':456,'aro':456,'disco':468,'botao':468}
def abre(f,i,volta):
    a=324+12*i;return back(L(f,a,a+10),1.3)*(1-ei(L(f,volta-9,volta))) if f>=a else 0.
ESQ=[180,192,204,210,216]+[276,282,300,306];DIR=[228,237,243,252,261,267]+[288,294,312,317];JUN=list(range(96,170,12))+list(range(468,646,12));PE=[324+12*i for i in range(8)]+[432,444,456]
DU=lambda t:t;ant=[None]
def monta(f):
    # tremor pequeno so nos golpes grandes
    tr=V((0,0,0))
    for q,a_ in[(84,.05),(180,.03),(228,.03)]+[(q,.012) for q in PE]+[(468,.05)]:
        if f>=q:d=a_*math.exp(-(f-q)/3.);tr+=V((d*math.sin(f*2.6+q),0,d*math.cos(f*3.1+q)))
    cy=seg(f,[(0,0,-14.5),(96,172,-14.0,DU),(174,187,-7.9),(187,222,-7.35,DU),(223,235,-7.9),(235,270,-7.35,DU),(270,282,-14.4),(282,318,-13.9,DU),(320,336,-16.),(336,430,-15.3,DU),(446,466,-14.0,ei),(468,476,-14.5,eo),(476,562,-14.1,DU),(562,582,-14.5),(582,676,-14.1,DU)])
    cz=.2;al=.02
    C.location=V((0,cy,cz))+tr*.5;C.rotation_euler=(V((0,0,al))+tr-C.location).to_track_quat('-Z','Y').to_euler()
    bt=bate(f,JUN)
    loc=seg(f,[(0,0,(0,-6.,-.45)),(84,95,(0,0,-.62),eo),(174,187,(.80,0,.94)),(223,235,(-.80,0,.94)),(270,282,(0,0,.10)),(322,338,(-.20,0,-.62)),(446,467,(0,0,-.62)),(562,582,(0,0,.30))])-V((0,0,.025*bt))+V((0,0,.02*math.sin(f*.07)))
    passo=sum(ease(L(f,q,q+8)) for q in range(480,564,12))
    yaw=seg(f,[(0,0,20.),(84,98,-34.,eo),(98,172,-16.,DU),(174,187,0.),(322,338,34.),(338,430,58.,DU),(446,467,-34.),(562,584,-34.-63),(584,676,-24.-63,DU)])+9*passo
    roll=seg(f,[(0,0,-3.),(174,187,0.),(322,338,90.),(446,467,-3.)]);tilt=seg(f,[(0,0,3.),(174,187,0.),(322,338,19.),(446,467,3.)])
    F.location=loc;Q=RX(tilt)@RZ(yaw)@RY(roll);eu=Q.to_euler('XYZ',ant[0]) if ant[0] else Q.to_euler('XYZ');ant[0]=eu;F.rotation_euler=eu
    F.scale=(seg(f,[(0,0,1.12),(174,187,.98),(270,282,1.02),(322,338,.72),(446,467,1.12,ei),(562,582,.80)])*(1+.03*bt),)*3
    for (g,pe),sg in zip(LD,(1,-1)):
        gi=seg(f,[(0,0,0.),(175,188,1.,lambda t:back(t,1.2)),(320,333,0.)]) if sg<0 else seg(f,[(0,0,0.),(222,234,1.,lambda t:back(t,1.2)),(320,333,0.)])
        pu=bate(f,ESQ if sg<0 else DIR)+.7*bate(f,JUN)
        g.rotation_euler=(0,math.radians(sg*7*(1-gi)*(1-L(f,324,334)*(1-L(f,450,466)))),math.radians(sg*(68*gi-6*(1-gi))));g.location=(sg*(.735+.115*gi+seg(f,[(0,0,0.),(324,336,.685),(458,468,0.,ei)])),0,-.52);e=1+.022*pu;g.scale=(sg*e,e,e)
        for k,o in pe.items():
            l0,r0=BASE[id(o)];x=0.
            if k in SAI:i,d=SAI[k];x=d*abre(f,i,VOLTA[k])
            if k in('cone','borda','domo'):x-=(.032 if k!='borda' else .013)*pu*math.cos((f%12)*1.3)
            o.location=l0+V((x,0,0));ch(o,'location',f)
            if k in('disco','botao'):o.rotation_euler=(r0.x+(4.2*abre(f,SAI[k][0],VOLTA[k]) if f>=324 else 0),r0.y,r0.z);ch(o,'rotation_euler',f)
    for k,o in AR.items():
        l0,_=BASE[id(o)];d=V((0,0,0))
        if k in('pad','fio'):d=V((0,0,-.48 if k=='pad' else .26))*abre(f,6,432)
        elif k!='arco':d=V(((1 if k.endswith('1') and not k.endswith('-1') else -1)*(.26 if k[0]=='l' else .13),0,-.16 if k[:4]=='hast' else (-.30 if k[:4]=='liga' else 0)))*abre(f,7,432)
        o.location=l0+d;ch(o,'location',f)
    for o in[C,F]+[x for x,_ in LD]:
        for q in('location','rotation_euler','scale'):ch(o,q,f)
    lz=(.0 if f<84 else 1.)*(1+.30*bate(f,[84,468],4.))*seg(f,[(0,0,1.),(562,578,.85)])
    for o,e in zip(AL,AE):o.data.energy=e*lz;o.data.keyframe_insert('energy',frame=f)
    for v in VIVO:v(f)
    for (o,ME),hs,r0,dr in SOMB:                      # cada barulho aparece no circulo no tempo dele
        q=[f-h for h in hs if 0<=f-h<12];x=q[0] if q else -1;k=back(L(x,-1,4),1.6)*(1-ei(L(x,8,12))) if q else 0.;o.location=(0,YF-1.1,-.42);o.scale=(max(.001,k),)*3;z=math.exp(-x/2.5)*math.cos(x*.9) if q else 0;o.rotation_euler=[math.radians(a+b*z) for a,b in zip(r0,dr)]
        for c in('location','scale','rotation_euler'):ch(o,c,f)
        for m in ME:m.hide_render=not q or m.hide_viewport;ch(m,'hide_render',f)
    for ocs,b,at,ent,sai,rx in TX:
        x=f-ent-at;n=len(ocs);vis=n-1
        if n>1 and x<8:vis=max(0,min(n-1,int(max(0,x)//2)))
        y=f-sai-at*.5;a=ease(L(x,-.5,3.5))*(1-ease(L(y,0,5)));dz=-.16*(1-eo(L(x,0,8)))+.10*ei(L(y,0,6))
        for j,o in enumerate(ocs):
            o.hide_render=not(j==vis and a>0);o.location=b+V((0,0,dz*(b.z>-1.1 or 1)));o.color=(1,1,1,a);ch(o,'hide_render',f);ch(o,'location',f);ch(o,'color',f)
    for e_,i,o in LET:                                # cada letra inteira na fonte da faixa onde esta o centro dela
        c=(o.location.x*1920*2.5/(-1.2-C.location.y)+540)/1080;q=max(468,min(563,f));k=(q-468)%12;g=f if k<3 else 468+(q-468)//12*12+11
        d=[e for a,b,e in faixas(min(563,g)) if a<=c<=b+1e-6] or ['E'];o.hide_render=o.hide_render or d[0]!=e_;ch(o,'hide_render',f)
    if LG:mu.inputs[1].default_value=ease(L(f,597,602));ee.inputs[1].default_value=1.15+1.2*math.exp(-max(0,f-600)/5.);mu.inputs[1].keyframe_insert('default_value',frame=f);ee.inputs[1].keyframe_insert('default_value',frame=f)
FR=[f for f in FR if janela(f,ENV)]
if LG:LG.hide_render=True
if MODO=='letras':
    for o in list(s.objects):
        if o.type not in('FONT','CAMERA') :o.hide_render=True
    r_=s.render;r_.film_transparent=True;PA.hide_render=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
ALV=sorted({g for f in FR for g in(f-1,f,f+1)})
for f in ALV:monta(f)
for ac in bpy.data.actions:
    for la in ac.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR' if 'hide' not in fc.data_path else 'CONSTANT'
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_prefilter='ACCURATE' if esc>60 else 'FAST';s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03 if esc>60 else .1;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=esc;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';r.image_settings.color_depth='16' if esc>60 else '8'
r.image_settings.color_mode='RGBA' if MODO=='letras' else 'RGB';s.cycles.use_denoising=MODO!='letras';r.use_motion_blur=True;r.motion_blur_shutter=.3;r.fps=24;r.use_persistent_data=True;s.cycles.transparent_max_bounces=16
os.makedirs(A_+out+'/'+ENV,exist_ok=True)
for f in FR:
    p=f'{A_}{out}/{ENV}/{f:04d}.png'
    if os.path.exists(p):continue
    a,b=janela(f,ENV);r.use_border=b-a<.995;r.use_crop_to_border=False;r.border_min_x=max(0,a-.02);r.border_max_x=min(1,b+.02);r.use_border=True;r.border_min_y=Y0;r.border_max_y=Y1
    t=time.time();s.frame_set(f);r.filepath=p[:-4]+'_t.png';bpy.ops.render.render(write_still=True);os.rename(r.filepath,p);print('Q',ENV,f,'%.1fs'%(time.time()-t),file=sys.stderr,flush=True)
