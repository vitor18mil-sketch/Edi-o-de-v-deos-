# cidade.py saida escala amostras K(0=duas cores,1=terceira) cor(hex da terceira) [yb = posicao do bonde]
import bpy,sys,glob,math,random,mathutils as M
V=M.Vector;out,esc,am,K,C3=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5];YB=float(sys.argv[6]) if len(sys.argv)>6 else 15.
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;R=random.Random(7)
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)
IND=lin('#2a3ba6');ESC=lin('#1a2470');AR=lin('#f2bd8c');AL=lin('#d9824f');F=lin(C3)
def no(t,n,**k):
    q=t.nodes.new('ShaderNode'+n)
    for a,b in k.items():
        if a in q.inputs.keys():q.inputs[a].default_value=b
        else:setattr(q,a,b)
    return q
def nevoa(m,d=150.):                                           # ar da distancia: a cidade some na cor do ceu
    t=m.node_tree;o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];L=o.inputs[0].links[0].from_socket;c=no(t,'CameraData');a=no(t,'Math',operation='DIVIDE');a.inputs[1].default_value=-d;t.links.new(c.outputs['View Z Depth'],a.inputs[0]);e=no(t,'Math',operation='EXPONENT');t.links.new(a.outputs[0],e.inputs[0]);x=no(t,'MixShader');em=no(t,'Emission');em.inputs[0].default_value=(*lin('#6a62d8'),1);em.inputs[1].default_value=.9;t.links.new(e.outputs[0],x.inputs[0]);t.links.new(em.outputs[0],x.inputs[1]);t.links.new(L,x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
def mat(n,cor,r=.6,m=0,ne=True,**kw):
    t=bpy.data.materials.new(n);t.use_nodes=True;b=t.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(*cor,1);b['Roughness'].default_value=r;b['Metallic'].default_value=m
    for k,v in kw.items():b[k].default_value=v
    return nevoa(t) if ne else t
def luzm(n,cor,f):
    t=bpy.data.materials.new(n);t.use_nodes=True;q=t.node_tree;q.nodes.clear();e=no(q,'Emission');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f;o=no(q,'OutputMaterial');q.links.new(e.outputs[0],o.inputs[0]);return t
def tinge(m,cor,g=1.5,a=.05,r=None):                                 # textura vira um tom so
    t=m.node_tree;b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0];L=b.inputs['Base Color'].links;h=no(t,'RGBToBW');[t.links.remove(l) for q in('Metallic','Roughness') for l in list(b.inputs[q].links)];b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=.12
    if L:t.links.new(L[0].from_socket,h.inputs[0])
    else:h.inputs[0].default_value=b.inputs['Base Color'].default_value
    f=no(t,'Math',operation='MULTIPLY_ADD');f.inputs[1].default_value=g;f.inputs[2].default_value=a;t.links.new(h.outputs[0],f.inputs[0]);v=no(t,'VectorMath',operation='SCALE');v.inputs[0].default_value=cor;t.links.new(f.outputs[0],v.inputs['Scale']);t.links.new(v.outputs[0],b.inputs['Base Color']);t.links.new(v.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.85-.42*K;return nevoa(m)
def importa(n):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=glob.glob(f'a/{n}_1k/*.gltf')[0]);bpy.context.view_layer.update();N=[o for o in bpy.data.objects if o not in a];D={}
    for o in N:
        if o.type=='MESH':D[o.name]=(o.data,o.matrix_world.copy())
    for o in N:s.collection.objects.unlink(o) if o.name in s.collection.objects else None
    return D
P=importa('modular_urban_apartments_facade')
VID=mat('vidro',lin('#10153f'),.05,0,Specular_IOR_Level=.9) if 0 else mat('vidro',lin('#10153f'),.05);VQ=mat('janela quente',lin('#3a2a3a'),.2,**{'Emission Color':(*AL,1),'Emission Strength':1.5});VN=mat('janela nova',(.02,.02,.05),.2,**{'Emission Color':(*F,1),'Emission Strength':1.6*K})
ms={m for d,_ in P.values() for m in d.materials}
for m in list(ms):
    if 'glass' in m.name.lower() or 'window' in m.name.lower():continue
    tinge(m,IND if 'plaster' in m.name else lin('#3a48a0') if 'trim' in m.name else ESC,1.7,.04)
vid=[m.name for m in ms];print('mats',vid)
def poe(n,G,ox,oz,gl=None):
    d,W=P[n];o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.matrix_world=G@M.Matrix.Translation((-ox,0,-oz))@W
    if gl:
        for i,sl in enumerate(o.material_slots):
            if 'glass' in sl.material.name.lower():sl.link='OBJECT';sl.material=gl
    return o
JAN=[('centered_large_01',8,4),('centered_large_02',8,8),('centered_double_01',16,4),('centered_double_02',16,8),('centered_small_01',12,4),('centered_small_02',12,8)]
AC=importa('exterior_aircon_unit')
for m in {m for d,_ in AC.values() for m in d.materials}:tinge(m,lin('#46549f'),1.,.05)
def predio(lado,x,y,col,and_,tom=0):
    # face virada para a rua. lado=-1 esquerda, +1 direita. y = comeco (mais perto)
    rz=math.pi/2 if lado<0 else -math.pi/2;tp=R.choice([0,2,4])
    for c in range(col):
        for a in range(and_):
            yy=y+c*3 if lado<0 else y+(c+1)*3;G=M.Matrix.Translation((x,yy,.9+a*3))@M.Matrix.Rotation(rz,4,'Z')
            u=R.random();gl=VN if (u<.34) else VQ if u<.6 else VID
            if a==0:
                poe('wall_door_centered_large_01',G,8,0);poe('door_centered_large_01',G,8,0,VN if u<.6 else VQ)
            else:
                n,ox,oz=JAN[tp+(a%2)];poe('wall_window_'+n,G,ox,oz);poe('window_'+n,G,ox,oz,gl)
                if R.random()<.22:
                    for d,W in AC.values():
                        o=bpy.data.objects.new('ac',d);s.collection.objects.link(o);o.matrix_world=G@M.Matrix.Translation((.55,-.32,.15))@W
            poe('cornice_standard_standard_01',G,-3,.4 )
        poe('crown_standard_standard_01',M.Matrix.Translation((x,yy,.9+and_*3))@M.Matrix.Rotation(rz,4,'Z'),-3,4)
        poe('base_standard_01',M.Matrix.Translation((x,yy,.9))@M.Matrix.Rotation(rz,4,'Z'),-3,-1.1)
    h=.9+and_*3;d=7*lado;caixa((x+.12*lado,y+.02,0),(x+d,y+col*3-.02,h),SOL)
def caixa(a,b,m,bev=0):
    v=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])];me=bpy.data.meshes.new('c');me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.materials.append(m);o=bpy.data.objects.new('c',me);s.collection.objects.link(o)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=6;[setattr(p,'use_smooth',True) for p in me.polygons]
    return o
SOL=mat('fundo predio',IND,.8)
LG=5.2                                                          # meia largura da rua, de fachada a fachada
y=-1.
for i,(n,h) in enumerate([(3,5),(2,7),(3,4),(3,8),(2,6),(4,9),(3,7),(4,10)]):predio(-1,-LG-R.choice([0,0,.3]),y,n,h);y+=n*3+.05
y=2.
for i,(n,h) in enumerate([(2,6),(3,4),(2,8),(3,5),(3,9),(3,6),(4,8),(4,11)]):predio(1,LG+R.choice([0,0,.3]),y,n,h);y+=n*3+.05
for i in range(26):
    x=R.uniform(-60,60);yy=R.uniform(95,170);w=R.uniform(6,14);hh=R.uniform(14,46)*(.55 if abs(x)<9 else 1);caixa((x-w/2,yy,0),(x+w/2,yy+8,hh),SOL)
# rua molhada, calcada e trilho
def chao():
    m=mat('asfalto',lin('#161c52'),.3,ne=False);t=m.node_tree;b=t.nodes['Principled BSDF'];g=no(t,'NewGeometry');n=no(t,'TexNoise',Scale=.55,Detail=5.);t.links.new(g.outputs['Position'],n.inputs[0]);q=no(t,'MapRange',interpolation_type='SMOOTHSTEP');q.inputs[1].default_value=.40;q.inputs[2].default_value=.60;q.inputs[3].default_value=.035;q.inputs[4].default_value=.34;t.links.new(n.outputs[0],q.inputs[0]);t.links.new(q.outputs[0],b.inputs['Roughness'])
    n2=no(t,'TexNoise',Scale=26.,Detail=6.);t.links.new(g.outputs['Position'],n2.inputs[0]);bu=no(t,'Bump');bu.inputs['Distance'].default_value=.01;t.links.new(q.outputs[0],bu.inputs['Strength']);t.links.new(n2.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.8;return nevoa(m,120)
caixa((-60,-12,-.2),(60,220,0),chao());CAL=mat('calcada',lin('#2b3785'),.35);[caixa((l*2.95,-12,0),(l*7,96,.16),CAL,.02) for l in(-1,1)]
TR=mat('trilho',lin('#8b93cc'),.18,1);[caixa((x-.035,-12,0),(x+.035,140,.022),TR) for x in(-.75,.75)]
# postes e fios
for n,l,ys in(('street_lamp_01',-1,(4,16.5,27,41)),('street_lamp_01',1,(4,17.5,29,43))):
    D=importa(n) if n not in globals() else globals()[n];globals()[n]=D
    if ys[0]==6:
        for m in {m for d,_ in D.values() for m in d.materials}:tinge(m,ESC,1.2,.1)
    al=max((W@V(c)).z for d,W in D.values() for c in [v.co for v in d.vertices][:4000])
    for y_ in ys:
        for d,W in D.values():o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.matrix_world=M.Matrix.Translation((l*3.35,y_,.16))@M.Matrix.Rotation(0 if l<0 else math.pi,4,'Z')@M.Matrix.Scale(4.6/al,4)@W
FIO=mat('fio',lin('#0c1036'),.6)
def curva(pts,r,m):
    c=bpy.data.curves.new('f','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;p=c.splines.new('POLY');p.points.add(len(pts)-1);[setattr(p.points[i],'co',(*q,1)) for i,q in enumerate(pts)];c.materials.append(m);o=bpy.data.objects.new('f',c);s.collection.objects.link(o);return o
def cabo(a,b,q,r=.012,m=None):curva([tuple(V(a).lerp(V(b),i/24)-V((0,0,q*4*(i/24)*(1-i/24)))) for i in range(25)],r,m or FIO)
for y_ in(5,9.5,14,21,29,37,48):cabo((-LG,y_,7+R.uniform(-.5,1)),(LG,y_+R.uniform(-2,2),7.4+R.uniform(-.5,1)),.5)
[cabo((x,-6,5.6),(x,90,5.6),.0,.012) for x in(-.05,.05)]
# ---------- letreiros: contam a historia ("falta uma cor") e acendem quando a terceira chega
NE=luzm('neon',F,11.*K) if K>0 else luzm('letra laranja',lin('#ff9a52'),1.5);CX=mat('caixa letreiro',lin('#11164a'),.35);BR=mat('borda',lin('#4a58ae'),.3,.6)
FT={k:bpy.data.fonts.load(v) for k,v in dict(a='../mv/fo/barlow-condensed-800-italic.ttf',b='../mv/fo/fredoka-500-normal.ttf',c='../mv/fo/urbanist-200-normal.ttf').items()}
def neon(tx,fo,tam,G,fill=False,r=.022,esp=1.):
    c=bpy.data.curves.new(tx,'FONT');c.body=tx;c.font=FT[fo];c.size=tam;c.align_x='CENTER';c.align_y='CENTER';c.space_character=esp
    if fill:c.extrude=.02
    else:c.fill_mode='NONE';c.bevel_depth=r;c.bevel_resolution=3
    c.materials.append(NE);o=bpy.data.objects.new(tx,c);s.collection.objects.link(o);o.matrix_world=G;return o
RX=M.Matrix.Rotation(math.pi/2,4,'X')
def bandeira(l,y_,z,tx,w=1.05,tam=.92,fo='a',r=.02,x=None):              # placa vertical saindo da parede, de frente para quem vem
    x0=l*LG;xc=x0-l*(w/2+.35);h=len(tx)*tam*1.02+.35;caixa((xc-w/2,y_,z),(xc+w/2,y_+.28,z+h),CX,.04);[caixa((xc-w/2-.03,y_-.02,zz-.03),(xc+w/2+.03,y_+.3,zz+.03),BR) for zz in(z,z+h)];[curva([(x0,y_+.14,zz),(xc,y_+.14,zz)],.03,BR) for zz in(z+.4,z+h-.4)]
    [neon(ch,fo,tam*1.12,M.Matrix.Translation((xc,y_-.045,z+h-.18-tam*1.02*(i+.5)))@RX,r=r) for i,ch in enumerate(tx)]
    a=.07;q=[(xc-w/2+a,y_-.03,z+a),(xc+w/2-a,y_-.03,z+a),(xc+w/2-a,y_-.03,z+h-a),(xc-w/2+a,y_-.03,z+h-a),(xc-w/2+a,y_-.03,z+a)];curva(q,.014,NE)
def placa(l,y_,z,tx,tam,fo,w,h,r=.02):
    x0=l*LG;xc=x0-l*(w/2+.2);caixa((xc-w/2,y_,z),(xc+w/2,y_+.2,z+h),CX,.05);neon(tx,fo,tam,M.Matrix.Translation((xc,y_-.04,z+h/2-.03))@RX,r=r)
bandeira(-1,11.6,4.2,'FALTA',1.15,1.);bandeira(1,13.2,5.6,'UMA',1.3,1.15)
caixa((-1.9,21,6.9),(1.9,21.3,9.1),CX,.05);neon('COR','a',2.05,M.Matrix.Translation((0,20.95,7.95))@RX,r=.035,esp=1.1);curva([(-1.8,20.96,7.),(1.8,20.96,7.),(1.8,20.96,9.),(-1.8,20.96,9.),(-1.8,20.96,7.)],.018,NE);[cabo((x,21.15,9.1),(x*2.9,21.15,12.5),.0,.02) for x in(-1.8,1.8)]
placa(1,10.4,3.3,'bar',.9,'b',1.5,.9);placa(-1,12.2,3.25,'cinema',.62,'c',2.1,.8,.014);bandeira(1,27,6,'VINIL',1.3,1.15);bandeira(-1,30,4.5,'SONHO',1.3,1.2)
# fitas de led nas marquises
LED=luzm('led',F,10.*K) if K>0 else BR
for l,ys in((-1,((-1,8),(19,28),(38,50))),(1,((19.5,27),(33,42),(41,50)))):
    for a,b in ys:
        caixa((l*LG,a,3.72),(l*(LG-1.0),b,3.86),CX,.02);x=l*(LG-1.0)-l*.02;caixa((x-.02,a,3.76),(x+.02,b,3.81),LED)
if K>0:
    for p,e in(((-4.1,10.9,6.8),260),((4.0,12.5,7.3),260),((0,20.2,7.9),420),((-4,11.6,3.7),110),((4,9.8,3.7),110),((-4.2,29,7),300),((4.2,26,8.5),300),((-4,34,3),300),((4,36,3),300)):
        d=bpy.data.lights.new('p','POINT');d.energy=e;d.color=F;d.shadow_soft_size=.5;o=bpy.data.objects.new('p',d);s.collection.objects.link(o);o.location=p;o.visible_glossy=False;o.visible_camera=False
# ---------- o bonde que traz a cor
if K>0:
    y0=YB;CB=mat('bonde',lin('#1b2468'),.16,.2,ne=False,**{'Coat Weight':1.});caixa((-1.25,y0,.32),(1.25,y0+11,3.35),CB,.34);caixa((-1.02,y0-.03,1.35),(1.02,y0+.3,2.62),mat('para-brisa',(.004,.005,.02),.03,ne=False),.16);caixa((-.95,y0-.035,2.74),(.95,y0+.2,3.12),mat('painel',(.003,.003,.01),.2,ne=False),.05)
    c=neon('TERCEIRA COR','a',.33,M.Matrix.Translation((0,y0-.06,2.92))@RX,fill=True,esp=1.12)
    bpy.ops.mesh.primitive_torus_add(major_radius=.21,minor_radius=.035,major_segments=64,minor_segments=12)
    T=bpy.context.object;T.data.materials.append(luzm('farol',F,16.));T.matrix_world=M.Matrix.Translation((-.78,y0-.03,.92))@RX;T2=T.copy();s.collection.objects.link(T2);T2.matrix_world=M.Matrix.Translation((.78,y0-.03,.92))@RX
    BL=luzm('farol branco',tuple(.55+.45*a for a in F),9.)
    for x in(-.78,.78):bpy.ops.mesh.primitive_cylinder_add(radius=.13,depth=.05,vertices=48);o=bpy.context.object;o.matrix_world=M.Matrix.Translation((x,y0-.03,.92))@RX;o.data.materials.append(BL)
    p=[];w,zb,zt,r=1.13,.5,3.22,.3
    for cx,cz,a0 in((w-r,zb+r,-90),(w-r,zt-r,0),(-w+r,zt-r,90),(-w+r,zb+r,180)):p+=[(cx+r*math.cos(math.radians(a0+j*9)),y0-.015,cz+r*math.sin(math.radians(a0+j*9))) for j in range(11)]
    curva(p+[p[0]],.022,luzm('contorno',F,11.));[caixa((l*1.255-.01,y0+.4,1.0),(l*1.255+.01,y0+10.7,1.05),luzm('lat',F,8.)) for l in(-1,1)]
    d=bpy.data.lights.new('f','SPOT');d.energy=2600;d.color=F;d.spot_size=1.5;d.spot_blend=.8;d.shadow_soft_size=.25;o=bpy.data.objects.new('f',d);s.collection.objects.link(o);o.matrix_world=M.Matrix.Translation((0,y0-.2,1.))@M.Matrix.Rotation(math.radians(82),4,'X')@M.Matrix.Rotation(math.pi,4,'Z') if 0 else M.Matrix.Translation((0,y0-.3,1.));o.rotation_euler=(V((0,-1,-.09))).to_track_quat('-Z','Y').to_euler()
# ceu: o degrade do navio
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;W=w.node_tree;g=no(W,'TexCoord');u=no(W,'SeparateXYZ');W.links.new(g.outputs['Generated'],u.inputs[0]);rp=no(W,'ValToRGB');W.links.new(u.outputs[2],rp.inputs[0]);e=rp.color_ramp.elements;e[0].position=0.;e[0].color=(*lin('#ffe2b4'),1);e[1].position=.85;e[1].color=(*lin('#e0704a'),1);q=e.new(.34);q.color=(*lin('#ffb078'),1);lp_=no(W,'LightPath');mx=no(W,'Mix',data_type='RGBA');W.links.new(lp_.outputs['Is Diffuse Ray'],mx.inputs[0]);W.links.new(rp.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*[a*(2.0-.9*K) for a in lin('#5f7bff')],1);W.links.new(mx.outputs[2],W.nodes['Background'].inputs[0]);W.nodes['Background'].inputs[1].default_value=1.12-.22*K
d=bpy.data.lights.new('sol','SUN');d.energy=3.2*(1-.6*K);d.color=lin('#ffb37a');d.angle=.05;o=bpy.data.objects.new('sol',d);s.collection.objects.link(o);o.rotation_euler=V((-.42,-1,-.30)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',d);s.collection.objects.link(C);C.location=(-.35,-3.2,1.25);C.rotation_euler=(V((.05,12,3.15))-V(C.location)).to_track_quat('-Z','Y').to_euler();d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=27;s.camera=C
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.max_bounces=5;r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,esc;s.view_settings.view_transform='Khronos PBR Neutral';r.threads_mode='FIXED';r.threads=2;r.image_settings.file_format='PNG';r.filepath=out;bpy.ops.render.render(write_still=True)
