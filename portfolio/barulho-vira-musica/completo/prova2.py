# prova2.py saida escala amostras ambiente(H|R|S|E|N) quadro(heroi|lado|solta|remix|fim)
import random
SRC=open('/tmp/claude-0/s/699197924864/scratchpad/bm/prova.py').read()
import sys;ENV,QD=sys.argv[4],sys.argv[5]
MET=(.80,.66,.50)
PP=dict(
H=dict(fundo=(.030,.027,.027),corpo=(.038,.036,.042),cm=.9,cr=.36,couro=(.018,.016,.019),texto=(.93,.88,.80),fonte='inter-tight-500-normal',rim=(1,.80,.58),rim2=(1,.90,.78),mundo=.015),
R=dict(fundo=(.050,.0016,.007),corpo=(.085,.005,.011),cm=0.,cr=.32,couro=(.050,.004,.008),texto=(.95,.84,.72),fonte='instrument-serif-400-italic',rim=(1,.66,.48),rim2=(1,.88,.76),mundo=.02),
S=dict(fundo=(.56,.41,.28),corpo=(.68,.60,.50),cm=0.,cr=.42,couro=(.30,.125,.052),texto=(.060,.030,.018),fonte='bodoni-moda-400-normal',rim=(1,.93,.84),rim2=(1,.95,.88),mundo=.10),
E=dict(fundo=(.006,.005,.010),corpo=(.62,.60,.64),cm=1.,cr=.22,couro=(.020,.017,.026),texto=(.93,.91,.97),fonte='hanken-grotesk-300-normal',rim=(.60,.42,1.),rim2=(.86,.80,1.),mundo=.012),
N=dict(fundo=(.020,.012,.034),corpo=(.038,.036,.042),cm=.9,cr=.36,couro=(.018,.016,.019),texto=(.93,.90,.86),fonte='inter-tight-500-normal',rim=(.62,.44,1.),rim2=(1,.90,.78),mundo=.012))
i=SRC.index('P=dict(');j=SRC.index(')[DI]')
SRC=SRC[:i]+'P=dict(PP[ENV],metal=MET if ENV!="E" else (.72,.70,.76),brilho=PP[ENV]["fundo"],e=1.)'+SRC[j+5:]
K0=SRC.index('# fundo: parede');K1_=SRC.index("e=P['e']");K2_=SRC.index("if QD=='heroi':")
exec(compile(SRC[:K0],'p','exec'))
def malha(n,v,f,m,liso=True):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f)
    for p in me.polygons:p.use_smooth=liso
    me.materials.append(m);o=bpy.data.objects.new(n,me);s.collection.objects.link(o);return o
def spot(loc,alvo,e,cor,ang,mol=.03,raio=.02):
    d=bpy.data.lights.new('s','SPOT');d.energy=e;d.color=cor;d.spot_size=math.radians(ang);d.spot_blend=mol;d.shadow_soft_size=raio;o=bpy.data.objects.new('s',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def so_fundo(luz,obs):
    c=bpy.data.collections.new('lk');[c.objects.link(o) for o in obs];luz.light_linking.receiver_collection=c
YF=3.2;pm=mat('parede',P['fundo'],.75)
def plano():
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.scale=(40,40,1);o.location=(0,YF,0);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(pm);return o
if ENV=='R':                                         # palco: cortina de veludo
    nx,nz=900,60;v=[];f=[]
    for iz in range(nz+1):
        z=-5+10*iz/nz
        for ix in range(nx+1):x=-5+10*ix/nx;u=x+.05*math.sin(z*.9+x*2);v.append((x,YF+.30*math.sin(u*7.2+.9*math.sin(u*1.9))+.09*math.sin(u*17+1.3),z))
    for iz in range(nz):
        for ix in range(nx):q=iz*(nx+1)+ix;f.append((q,q+1,q+nx+2,q+nx+1))
    PA=malha('cortina',v,f,pm);q=pm.node_tree.nodes['Principled BSDF'].inputs;q['Sheen Weight'].default_value=.5;q['Sheen Tint'].default_value=(1,.12,.12,1);q['Roughness'].default_value=.8
    n=tex(pm,'ShaderNodeTexNoise',90,Detail=4);rel(pm,n.outputs[0],.12,.01)
    L1=spot((-2.4,-3.,6.),(.1,YF,.1),2300,(1,.50,.38),44,.55,.3);so_fundo(L1,[PA]);L2=area((3.8,1.,-3.),(0,YF,-1.),1.,70,(1,.25,.2));so_fundo(L2,[PA])
elif ENV=='S':                                       # parede clara com sol e sombra de folhas
    PA=plano();n=tex(pm,'ShaderNodeTexNoise',5,Detail=9,Roughness=.7);rel(pm,n.outputs[0],.22,.05)
    fm=mat('folha',(.1,.1,.1),.6);rg=random.Random(4)
    def palma(o,dire,comp,cur,n=34):
        dire=V(dire).normalized();lat=dire.cross(V((0,1,0))).normalized();v=[];f=[]
        for i in range(n):
            t=(i+1.5)/n;p=V(o)+dire*comp*t+V((0,0,-1))*cur*t*t;tam=comp*.40*math.sin(math.pi*min(1,.12+.92*t))**.7
            for sd in(-1,1):
                a=(lat*sd*1.0+dire*(.55+.3*t)+V((0,0,-.25))).normalized();w=dire*comp*.0105;k=len(v);m_=p+a*tam*.45;v+=[p-w*.4,p+w*.4,m_+w,p+a*tam*(1+rg.uniform(-.06,.06)),m_-w];f.append((k,k+1,k+2,k+3,k+4))
        for i in range(24):
            t=i/24;t2=(i+1)/24;q=lambda t:V(o)+dire*comp*t+V((0,0,-1))*cur*t*t;w=lat*.018;k=len(v);v+=[q(t)-w,q(t)+w,q(t2)+w,q(t2)-w];f.append((k,k+1,k+2,k+3))
        x=malha('f',v,f,fm,False);x.visible_camera=False;x.visible_glossy=False;x.visible_diffuse=False;return x
    FO_=[palma((-3.6,-1.2,3.3),(1,0,-.42),3.5,.9),palma((-3.9,-1.0,1.1),(1,0,-.10),2.9,1.0),palma((1.9,-1.4,4.4),(-.25,0,-1),2.7,.2)]
    d=bpy.data.lights.new('sol','SUN');d.energy=8.5;d.color=(1,.86,.68);d.angle=math.radians(1.1);so=bpy.data.objects.new('sol',d);s.collection.objects.link(so);so.rotation_euler=(V((.42,1,-.50))).to_track_quat('-Z','Y').to_euler();so_fundo(so,[PA]);bc=bpy.data.collections.new('bl');[bc.objects.link(o) for o in FO_];so.light_linking.blocker_collection=bc
elif ENV=='E':                                       # corredor de barras de luz
    PA=plano();pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35
    for i in range(-5,6):
        dz=abs(i)
        k=.12+.88*math.exp(-((dz-1.9)/1.1)**2);bm_=bpy.data.materials.new('b');bm_.use_nodes=True;q=bm_.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(0,0,0,1);q['Emission Color'].default_value=(.36,.16,1.,1);q['Emission Strength'].default_value=5.5*k
        bpy.ops.mesh.primitive_cylinder_add(radius=.016,depth=9,vertices=24,location=(i*.52,YF-.35-.12*dz,1.98-4.5));bpy.context.object.data.materials.append(bm_)
else:
    PA=plano();n=tex(pm,'ShaderNodeTexNoise',4,Detail=10,Roughness=.72);rel(pm,n.outputs[0],.30,.05)
    if ENV=='H':                                     # circulo de luz quente na parede
        L1=spot((0,-9.,.05),(0,YF,-.35),30000,(1,.50,.20),14.6,.02,.01);so_fundo(L1,[PA]);L2=spot((0,-6.,.05),(0,YF,-.35),900,(1,.55,.28),50,1.,.5);so_fundo(L2,[PA])
    else:
        L1=spot((0,-3.,5.4),(0,YF,.0),1500,(.62,.20,1.),62,1.,.4);so_fundo(L1,[PA])
NA_=0
exec(compile(SRC[K1_:K2_].replace("q['Emission Strength'].default_value=.62","q['Emission Strength'].default_value=1.5").replace("if DI!='B'","if ENV!='S'"),'p2','exec'))
if True:
    for o in s.objects:
        if o.type=='LIGHT' and o.data.type=='AREA' and not o.light_linking.receiver_collection:so_f=[x for x in s.objects if x is not PA and x.type in('MESH','FONT')];so_fundo(o,so_f)
def camera(l,p,a):cd.lens=l;C.location=p;C.rotation_euler=(V(a)-V(p)).to_track_quat('-Z','Y').to_euler()
BA=(-1.42,-.70,.02,.72,1.38)                          # vagas fixas das letras do remix
if QD in('heroi','remix','fim'):
    camera(60,(0,-14.5,.2),(0,0,.02));F.rotation_euler=(RX(3)@RZ(-34)@RY(-3)).to_euler();F.location=(0,0,-.62);F.scale=(1.12,)*3
    if QD=='heroi':letra('Agora é',.34,0,2.02,1.2);letra('música',1.22,0,1.05,1.2,esp=.95)
    elif QD=='remix':
        k={'R':1.24,'S':1.0,'E':1.04}.get(ENV,1.)
        for ch,x in zip('Remix',(-1.25,-.49,.36,1.04,1.41)):letra(ch,1.30*k,x,1.06,1.2)
    else:
        F.location=(0,0,-.72);F.scale=(.92,)*3
        letra('Esse fone não existe.',.40,0,2.02,1.2,fonte='instrument-serif-400-normal');letra('O comercial, sim.',.40,0,1.56,1.2,fonte='instrument-serif-400-italic')
        lm=bpy.data.materials.new('logo');lm.use_nodes=True;n=lm.node_tree.nodes;k=lm.node_tree.links;[n.remove(x) for x in list(n) if x.type!='OUTPUT_MATERIAL'];ii=n.new('ShaderNodeTexImage');ii.image=bpy.data.images.load(A_+'a/logo.png');ii.interpolation='Cubic';ee=n.new('ShaderNodeEmission');tt=n.new('ShaderNodeBsdfTransparent');xx=n.new('ShaderNodeMixShader');k.new(ii.outputs[0],ee.inputs[0]);ee.inputs[1].default_value=1.15;k.new(ii.outputs[1],xx.inputs[0]);k.new(tt.outputs[0],xx.inputs[1]);k.new(ee.outputs[0],xx.inputs[2]);k.new(xx.outputs[0],n['Material Output'].inputs[0] if 'Material Output' in n else [x for x in n if x.type=='OUTPUT_MATERIAL'][0].inputs[0])
        bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.scale=(1.9,1.9*210/1731,1);o.rotation_euler=(math.pi/2,0,0);o.location=(0,-1.2,-1.80);o.data.materials.append(lm)
        letra('@vitorantonio.edita',.150,0,-2.12,-1.2,fonte='inter-tight-400-normal',esp=1.04);letra('Orçamento na DM',.150,0,-2.38,-1.2,fonte='inter-tight-400-normal',esp=1.04)
elif QD=='lado':
    sd=-1 if ENV=='R' else 1
    camera(70,(0,-9.,.1),(0,0,0))
    for (g,pe),sg in zip(LD,(1,-1)):g.rotation_euler=(0,0,math.radians(sg*68));g.location=(sg*.85,0,-.52)
    F.location=(-sd*.80,0,.62);F.scale=(1.05,)*3
    letra({'R':'Rock','S':'Samba'}[ENV],1.02 if ENV=='R' else .70,0,-1.36,.6)
elif QD=='solta':
    camera(60,(0,-16.,.2),(0,0,0))
    exec(open(A_+'parteB.py').read().split("def abre(")[0].split("MO=(")[1].join(["MO=(",""]))
    for (g,pe),sg in zip(LD,(1,-1)):
        g.rotation_euler=(0,0,0);g.location=(sg*1.42,0,-.52)
        for k_,o in pe.items():
            if k_ in SAI:o.location.x+=SAI[k_][1]*1.08
    for k_,o in AR.items():
        if k_ in('pad','fio'):o.location.z+=-.46 if k_=='pad' else .24
    F.rotation_euler=(RX(19)@RZ(40)@RY(90)).to_euler();F.location=(-.20,0,-.55);F.scale=(.745,)*3
    letra('Eletrônica',.50,0,2.16,1.2,esp=1.10)
exec(compile(SRC[SRC.index("r=s.render;"):],'p3','exec'))
