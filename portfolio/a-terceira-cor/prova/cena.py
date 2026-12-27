# cena.py saida escala amostras tema(poltrona|navio|carro|leao) k(0=duas cores, 1=terceira)
import bpy,sys,glob,math,mathutils as M,os,random
V=M.Vector;out,esc,am,T,K=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],float(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)
def mix(a,b,k):return tuple(x*(1-k)+y*k for x,y in zip(a,b))
def carrega(n,larg=None,alt=None,rz=0,pos=(0,0,0)):
    a=set(s.objects);bpy.ops.import_scene.gltf(filepath=glob.glob(f'a/{n}_1k/*.gltf')[0]);N=[o for o in s.objects if o not in a];E=bpy.data.objects.new(n,None);s.collection.objects.link(E)
    for o in N:
        if o.parent is None:o.parent=E
    ms=[o for o in N if o.type=='MESH'];E.rotation_euler[2]=math.radians(rz);bpy.context.view_layer.update()
    P=[o.matrix_world@v.co for o in ms for v in o.data.vertices];mi=V([min(p[i] for p in P) for i in range(3)]);ma=V([max(p[i] for p in P) for i in range(3)]);k=alt/(ma-mi).z if alt else larg/(ma-mi).x
    E.scale=(k,)*3;c=(mi+ma)/2;E.location=V(pos)-V((c.x*k,c.y*k,mi.z*k));bpy.context.view_layer.update();return E,ms,(ma-mi)*k
def mat(n,cor,r=.6,m=0,**kw):
    t=bpy.data.materials.new(n);t.use_nodes=True;b=t.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(*cor,1);b['Roughness'].default_value=r;b['Metallic'].default_value=m
    for k,v in kw.items():b[k].default_value=v
    return t
def recor(o,faz):
    for sl in o.material_slots:
        t=sl.material.node_tree;b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0];faz(t,b)
def cinza(t,b):                                         # textura em cinza, para tingir
    L=b.inputs['Base Color'].links;h=t.nodes.new('ShaderNodeRGBToBW')
    if L:t.links.new(L[0].from_socket,h.inputs[0])
    return h.outputs[0]
def tinge(t,b,cor,a=.0,g=1.6):                             # cor * (a + g*cinza)
    f=t.nodes.new('ShaderNodeMath');f.operation='MULTIPLY_ADD';t.links.new(cinza(t,b),f.inputs[0]);f.inputs[1].default_value=g;f.inputs[2].default_value=a
    v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=cor;t.links.new(f.outputs[0],v.inputs['Scale']);t.links.new(v.outputs[0],b.inputs['Base Color'])
def area(loc,alvo,tam,e,cor=(1,1,1),ty=None,cam=False):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.color=cor;d.size=tam
    if ty:d.shape='RECTANGLE';d.size_y=ty
    o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=cam;return o
def ponto(loc,e,cor,r=.05):
    d=bpy.data.lights.new('p','POINT');d.energy=e;d.color=cor;d.shadow_soft_size=r;o=bpy.data.objects.new('p',d);s.collection.objects.link(o);o.location=loc;o.visible_camera=False;return o
def spot(loc,alvo,e,cor,ang,mol=.2,raio=.02):
    d=bpy.data.lights.new('s','SPOT');d.energy=e;d.color=cor;d.spot_size=math.radians(ang);d.spot_blend=mol;d.shadow_soft_size=raio;o=bpy.data.objects.new('s',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def malha(n,v,f,m):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);[setattr(p,'use_smooth',True) for p in me.polygons];me.materials.append(m);o=bpy.data.objects.new(n,me);s.collection.objects.link(o);return o
def ciclo(m,yf=2.2,r=1.0,h=14,w=30):                        # parede e chao numa curva so
    p=[(-14,0)]+[(yf-r,0)]+[(yf-r+r*math.sin(a),r-r*math.cos(a)) for a in[math.pi/2*i/24 for i in range(1,25)]]+[(yf,h)];v=[(x,y,z) for y,z in p for x in(-w,w)];return malha('ciclo',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(p)-1)],m)
def disco(loc,r,m,n=160):
    return malha('disco',[(loc[0]+r*math.cos(6.28318*i/n),loc[1],loc[2]+r*math.sin(6.28318*i/n)) for i in range(n)],[tuple(range(n))],m)
def emite(n,cor,f):
    t=bpy.data.materials.new(n);t.use_nodes=True;q=t.node_tree;q.nodes.clear();e=q.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f;o=q.nodes.new('ShaderNodeOutputMaterial');q.links.new(e.outputs[0],o.inputs[0]);return t
def globo(p,ra,c,f):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=ra,location=p);o=bpy.context.object;[setattr(q,'use_smooth',True) for q in o.data.polygons];m=mat('g',(.01,.05,.4),.18);t=m.node_tree;b=t.nodes['Principled BSDF'];w=t.nodes.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;x=t.nodes.new('ShaderNodeValToRGB');e=x.color_ramp.elements;e[0].color=(.10,.36,1,1);e[1].color=(0,.03,.45,1);n=e.new(.35);n.color=(.03,.20,1,1);t.links.new(w.outputs[1],x.inputs[0]);t.links.new(x.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.15*f;b.inputs['Coat Weight'].default_value=.6;o.data.materials.append(m);return o
def mundo(cor,f):
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'].inputs;b[0].default_value=(*cor,1);b[1].default_value=f
def camera(loc,alvo,mm,sh=0):
    sh=dict(poltrona=.045,navio=.075,carro=.03,leao=.085,marca=0)[T]
    d=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',d);s.collection.objects.link(C);C.location=loc;C.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=mm;d.shift_y=sh;s.camera=C
def fino(m,esc_,f,d=.004):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=esc_;n.inputs['Detail'].default_value=6;c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs[0]);b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=f;b.inputs['Distance'].default_value=d;t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
if T=='poltrona':
    A,B,C3=lin('#dba67e'),lin('#7c3022'),(0,.085,.62);m=mat('p',A,.85);fino(m,60,.15);ciclo(m,1.9,.5);mundo((1,.90,.82),.95-.10*K)
    E,ms,_=carrega('mid_century_lounge_chair',alt=1.25,rz=-28,pos=(0,0,0))
    for o in ms:                                        # so as almofadas (pecas soltas 2011 e 3387) recebem a cor nova
        me=o.data;k={};rep=[k.setdefault(tuple(round(c,5) for c in v.co),i) for i,v in enumerate(me.vertices)];p=rep[:]
        def ra(i):
            while p[i]!=i:p[i]=p[p[i]];i=p[i]
            return i
        for e in me.edges:
            a,b=ra(rep[e.vertices[0]]),ra(rep[e.vertices[1]]);p[a]=b
        al={ra(rep[2011]),ra(rep[3387])};at=me.attributes.new('couro','FLOAT','POINT')
        for i in range(len(me.vertices)):at.data[i].value=float(ra(rep[i]) in al)
    def f(t,b):
        h=t.nodes.new('ShaderNodeSeparateColor');h.mode='HSV';src=b.inputs['Base Color'].links[0].from_socket;t.links.new(src,h.inputs[0]);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.62;r.inputs[2].default_value=.74;q_=t.nodes.new('ShaderNodeAttribute');q_.attribute_name='couro';t.links.new(q_.outputs['Fac'],r.inputs[0]);r.inputs[1].default_value=1;r.inputs[2].default_value=0
        g=cinza(t,b);out_=[]
        for c,a,k in((mix(B,C3,K),.45,4.4),(B,.35,3.2)):
            q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY_ADD';t.links.new(g,q.inputs[0]);q.inputs[1].default_value=k;q.inputs[2].default_value=a;v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=c;t.links.new(q.outputs[0],v.inputs['Scale']);out_.append(v.outputs[0])
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';t.links.new(r.outputs[0],x.inputs[0]);t.links.new(out_[0],x.inputs[6]);t.links.new(out_[1],x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color']);b.inputs['Specular IOR Level'].default_value=.5-.15*K
    [recor(o,f) for o in ms]
    # sol de janela: grade de luz na parede
    L=spot((-4.6,-4.2,4.3),(.15,1.5,1.05),2600-200*K,(1,.90,.78),17,.05,.03)
    jm=mat('j',(0,0,0),1);n=(V((.15,1.5,1.05))-L.location).normalized();ce=L.location+n*3.2;u=n.cross(V((0,0,1))).normalized();w=u.cross(n)
    for a,b,c,d in((-.035,.035,-1,1),(-1,1,-.03,.03),(-1,1,.27,.33)):
        o=malha('v',[ce+u*x+w*z for x,z in((a,c),(b,c),(b,d),(a,d))],[(0,1,2,3)],jm);o.visible_camera=False
    area((3,-4.5,4),(0,0,.6),3,190-20*K,(1,.92,.85))
    if K:area((1.5,.9,1.9),(0,0,.8),.9,26*K,(.12,.38,1.));globo((-.72,-.30,.235),.235,(.01,.13,1.),1.15*K);ponto((-.72,-.30,.60),9*K,(.03,.24,1.),.2);area((-.9,-2.2,1.1),(0,0,.7),.6,9*K,(.05,.28,1.))
    camera((0,-7.2,1.2),(0,0,1.10),70,0)
if T=='navio':
    A,B,C3=lin('#efb487'),lin('#0a1a3f'),lin('#d8122f');mundo(A,.55)
    ce=emite('ceu',A,1);t=ce.node_tree;g=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(g.outputs['Object'],sp.inputs[0]);r=t.nodes.new('ShaderNodeValToRGB');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=110;t.links.new(sp.outputs[2],mr.inputs[0]);t.links.new(mr.outputs[0],r.inputs[0])
    e=r.color_ramp.elements;e[0].color=(*mix(lin('#f7d3b0'),lin('#ff9a76'),K*.8),1);e[1].color=(*mix(lin('#d99a72'),lin('#cf7d5e'),K*.5),1);t.links.new(r.outputs[0],[n for n in t.nodes if n.type=='EMISSION'][0].inputs[0]);malha('ceu',[(-300,200,-5),(300,200,-5),(300,200,220),(-300,200,220)],[(0,1,2,3)],ce)
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.scale=(700,420,1);o.location=(0,-10,0);w=mat('mar',lin('#123a86'),.13,0);w.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.33;o.data.materials.append(w)
    q=w.node_tree;tc=q.nodes.new('ShaderNodeTexCoord');mp=q.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(700,420*2.6,1);q.links.new(tc.outputs['Object'],mp.inputs[0]);h=None
    for sc,am_ in((.10,1.),(.42,.35),(1.6,.09)):
        n=q.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=3;q.links.new(mp.outputs[0],n.inputs[0]);k=q.nodes.new('ShaderNodeMath');k.operation='MULTIPLY_ADD';q.links.new(n.outputs[0],k.inputs[0]);k.inputs[1].default_value=am_
        if h:q.links.new(h,k.inputs[2])
        h=k.outputs[0]
    b=q.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=1.6;q.links.new(h,b.inputs['Height']);q.links.new(b.outputs[0],q.nodes['Principled BSDF'].inputs['Normal'])
    E,ms,_=carrega('dutch_ship_large_01',alt=33,rz=32,pos=(0,0,-2.4));[recor(o,lambda t,b:tinge(t,b,lin('#1c3a86'),.7,3.0)) for o in ms]
    if K:
        disco((0,190,46),46,emite('sol',lin('#f00f2c'),1.25*K));area((0,120,42),(0,0,14),60,90000*K,(1,.10,.14))
    area((-60,-90,50),(0,0,12),60,42000,(.62,.74,1.))
    camera((0,-92,7.5),(0,0,19),47)
if T=='carro':
    A,B,C3=lin('#0d8b86'),lin('#0a1838'),lin('#ff5a1c');mundo((.02,.10,.12),.35);m=mat('p',lin('#0c5f63'),.55);ciclo(m,5.2,2.2)
    fl=mat('chao',(.004,.030,.036),.12,0);fino(fl,3.2,.10,.02);malha('chao',[(-30,-14,.002),(30,-14,.002),(30,3.1,.002),(-30,3.1,.002)],[(0,1,2,3)],fl)
    E,ms,_=carrega('covered_car',alt=1.41,rz=28,pos=(0,0,0))
    def f(t,b):
        tinge(t,b,lin('#1b3a8c'),.7,2.6);b.inputs['Roughness'].default_value=.62;b.inputs['Sheen Weight'].default_value=.35;b.inputs['Sheen Tint'].default_value=(.3,.8,.85,1)
        tr=t.nodes.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(.85,.62,.50,1);mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.30;sd=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0];t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],sd)
    print([ (o.name,[round(x,2) for x in o.dimensions]) for o in ms],flush=True);recor(max(ms,key=lambda o:o.dimensions.length),f)
    area((-4,2.5,4.5),(0,0,.6),3,420,(.35,1,.95));area((4.5,-1,3.6),(0,0,.6),1.4,170,(.55,.95,1));area((0,4.2,.6),(0,5.2,2.2),7,150,(.2,1,.92),.5)
    if K:
        g=max(ms,key=lambda o:o.dimensions.length);R=E.matrix_world
        fr=V((math.sin(math.radians(28)),-math.cos(math.radians(28)),0));la=V((fr.y,-fr.x,0))
        for d in(-.50,.50):ponto(fr*2.0+la*d+V((0,0,.60)),15*K,(1,.25,.04),.045)
        o=malha('fio',[(-9,3.4,.02),(9,3.4,.02),(9,3.4,.05),(-9,3.4,.05)],[(0,1,2,3)],emite('fio',(1,.27,.05),14*K));area((0,3.3,.3),(0,0,.8),9,120*K,(1,.30,.07),.3)
    camera((0,-13,1.2),(0,0,1.45),60)
if T=='leao':
    A,B,C3=lin('#5b2170'),lin('#c23a7c'),lin('#ffb400');m=mat('p',lin('#7a1f24'),.8);fino(m,50,.12);ciclo(m,1.5,.5);mundo((.75,.42,.40),.30-.12*K)
    E,ms,_=carrega('lion_head',alt=1.5,rz=14,pos=(0,0,.18))
    def f(t,b):
        tinge(t,b,mix(lin('#b4cdc2'),(1.,.62,.16),K),mix((.75,),(.75,),K)[0],mix((2.6,),(1.6,),K)[0]);[t.links.remove(l) for l in list(b.inputs['Metallic'].links)];b.inputs['Metallic'].default_value=K;[t.links.remove(l) for l in list(b.inputs['Roughness'].links)];b.inputs['Roughness'].default_value=.38-.12*K
    [recor(o,f) for o in ms]
    bpy.ops.mesh.primitive_cylinder_add(radius=.62,depth=.18,location=(0,0,.09),vertices=128);bpy.context.object.data.materials.append(mat('b',lin('#8a2a2c'),.5))
    area((-2.6,-1.8,2.6),(0,0,1),1.2,190,(.86,1,.94));area((2.6,-.3,1.8),(0,0,1),.8,70,(1,.62,.55));area((0,-4,2.2),(0,0,1),2,24,(1,.95,.92))
    if K:
        me=emite('aro',(1,.50,.05),5*K);bpy.ops.mesh.primitive_torus_add(major_radius=.93,minor_radius=.014,major_segments=200,location=(0,.75,1.12),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(me)
        area((0,.7,1.12),(0,1.5,1.12),1.7,11*K,(1,.52,.10));area((-2.,-2.6,3),(0,0,1),1.2,85*K,(1,.80,.44)).data.spread=math.radians(70);area((1.9,.6,1.7),(0,0,1.1),.7,120*K,(1,.62,.16))
    camera((0,-6.8,1.15),(0,0,1.02),62)
if T=='marca':
    m=mat('p',(.020,.019,.024),.55);fino(m,40,.12);ciclo(m,2.4,1.9);mundo((1,1,1),.02);area((0,-3,4.6),(0,1.6,1.4),1.6,150*(1-.85*K),(1,.98,.95));area((-3,-2,2),(0,0,1),1,10,(1,1,1))
    if K:me=emite('aro',(.19,.035,1.),7*K);bpy.ops.mesh.primitive_torus_add(major_radius=.93,minor_radius=.014,major_segments=200,location=(0,.9,1.22),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(me);area((0,1.0,1.22),(0,2,1.22),1.7,60*K,(.22,.05,1.))
    camera((0,-6.8,1.15),(0,0,1.02),62)
if K and T in('leao','poltrona'):                          # a luz nova pinta o objeto, nao a parede
    c_=bpy.data.collections.new('k');[c_.objects.link(o) for o in s.objects if o.type=='MESH' and o.name not in('ciclo',)]
    for l in s.objects:
        if l.type=='LIGHT' and (l.data.color[2]<.5 and l.location.y<.65 if T=='leao' else l.data.color[0]<.3):l.light_linking.receiver_collection=c_
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.max_bounces=8;r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,esc;s.view_settings.view_transform='Khronos PBR Neutral';r.threads_mode='FIXED';r.threads=2
r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.filepath=os.path.abspath(f'{out}/{T}{int(K)}.png');bpy.ops.render.render(write_still=True)
