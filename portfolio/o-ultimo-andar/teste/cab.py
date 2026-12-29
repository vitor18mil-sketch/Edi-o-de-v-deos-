import bpy,math,sys,os,numpy as np,time
# cab.py modo res amostras saida [ids...]   modo: luz | porta | bloco | teste
modo,esc,am,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];ids=[int(i) for i in sys.argv[5:]]
s=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
W_,H_,D_=1.80,2.46,2.75;PW,PH=1.26,2.10        # cabine e vao da porta (m)
def mat(n,cor,r,me=0,spec=.5,an=0,clear=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Anisotropic'].default_value=an;b.inputs['Coat Weight'].default_value=clear;return m
def esc_(m,sx,sy,sz,fr,am_,rug):
    '''escovado: ruido esticado na rugosidade e no relevo'''
    T=m.node_tree;L=T.links;c=T.nodes.new('ShaderNodeTexCoord');mp=T.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sx,sy,sz);n=T.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=fr;n.inputs['Detail'].default_value=6;L.new(c.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],n.inputs['Vector'])
    b=T.nodes['Principled BSDF'];r=T.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=rug[0];r.inputs['To Max'].default_value=rug[1];r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness'])
    u=T.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=am_;u.inputs['Distance'].default_value=.002;L.new(n.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
def cx(n,x0,x1,y0,y1,z0,z1,m,bv=.004):
    me=bpy.data.meshes.new(n);v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m)
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    if bv:q=o.modifiers.new('b','BEVEL');q.width=bv;q.segments=3
    return o
aco=mat('aco',(.52,.50,.48),.3,1);esc_(aco,1,1,90,6,.25,(.24,.40))
esc2=mat('escuro',(.105,.088,.078),.3,1);esc_(esc2,60,60,1,6,.18,(.20,.36))
lat=mat('latao',(.62,.42,.20),.22,1);pre=mat('preto',(.012,.012,.014),.35);ped=mat('pedra',(.018,.017,.018),.12,0,.6)
T=ped.node_tree;c=T.nodes.new('ShaderNodeTexCoord');n=T.nodes.new('ShaderNodeTexVoronoi');n.inputs['Scale'].default_value=160;r=T.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.10,.09,.085,1);r.color_ramp.elements[0].position=.02;r.color_ramp.elements[1].color=(.014,.013,.014,1);r.color_ramp.elements[1].position=.16;T.links.new(c.outputs['Object'],n.inputs['Vector']);T.links.new(n.outputs[0],r.inputs[0]);T.links.new(r.outputs[0],T.nodes['Principled BSDF'].inputs['Base Color'])
n2=T.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=5;n2.inputs['Detail'].default_value=7;r2=T.nodes.new('ShaderNodeMapRange');r2.inputs['To Min'].default_value=.07;r2.inputs['To Max'].default_value=.20;r2.inputs['From Min'].default_value=.35;r2.inputs['From Max'].default_value=.65;T.links.new(n2.outputs[0],r2.inputs[0]);T.links.new(r2.outputs[0],T.nodes['Principled BSDF'].inputs['Roughness'])
w,d=W_/2,D_
# piso, teto, fundo atras da camera
cx('piso',-w,w,-d-.6,0,-.05,0,ped,0);cx('teto',-w,w,-d-.6,0,H_,H_+.05,pre,0);cx('fundo',-w,w,-d-.65,-d-.6,0,H_,esc2,0)
# laterais em paineis com friso
for sg in(-1,1):
    ys=np.linspace(-d-.6,0,5)
    for k in range(4):
        for z0,z1 in((.12,.96),(1.0,H_-.03)):cx('pl',*sorted((sg*w,sg*(w+.03))),ys[k]+.006,ys[k+1]-.006,z0,z1,esc2,.005)
    cx('rod',*sorted((sg*(w-.012),sg*(w+.03))),-d-.6,0,0,.11,aco,.004);cx('fun',*sorted((sg*(w+.012),sg*(w+.05))),-d-.6,0,0,H_,pre,0)
    for z in(.98,):   # corrimao de latao
        bpy.ops.mesh.primitive_cylinder_add(radius=.019,depth=d-.25,location=(sg*(w-.055),-d/2-.05,z),rotation=(math.pi/2,0,0),vertices=48);bpy.context.object.data.materials.append(lat);bpy.ops.object.shade_smooth()
        for y in(-.35,-1.2,-2.05):bpy.ops.mesh.primitive_cylinder_add(radius=.009,depth=.06,location=(sg*(w-.03),y,z),rotation=(0,math.pi/2,0),vertices=24);bpy.context.object.data.materials.append(lat)
# frente: colunas, travessa, batentes
pw=PW/2;cx('cE',-w,-pw,0,.09,0,H_,aco,.006);cx('cD',pw,w,0,.09,0,H_,aco,.006);cx('tr',-pw,pw,0,.09,PH,H_,aco,.006);cx('sol',-pw,pw,-.0,.16,-.03,.004,lat,.002)
for y in(.03,.06,.10):cx('ran',-pw,pw,y,y+.008,.002,.006,pre,0)
cx('visor',-.17,.17,-.008,.0,PH+.10,PH+.255,pre,.006)
# botoeira na coluna direita
bx=pw+(w-pw)/2;cx('bp',bx-.075,bx+.075,-.010,0,.86,1.66,esc2,.006)
for k in range(8):
    bpy.ops.mesh.primitive_cylinder_add(radius=.026,depth=.014,location=(bx,-.014,.93+k*.092),rotation=(math.pi/2,0,0),vertices=64);o=bpy.context.object;o.data.materials.append(aco);q=o.modifiers.new('b','BEVEL');q.width=.004;q.segments=3
# teto: duas linhas de luz
def emi(n,f=1.,cor=(1,1,1)):
    m=bpy.data.materials.new(n);m.use_nodes=True;T=m.node_tree;T.nodes.clear();e=T.nodes.new('ShaderNodeEmission');o=T.nodes.new('ShaderNodeOutputMaterial');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f;T.links.new(e.outputs[0],o.inputs[0]);return m,e
if modo in('luz','porta'):
    m,_=emi('teto_luz',9.,(1,.86,.70))
    for sg in(-1,1):cx('lz',sg*.52-.035,sg*.52+.035,-d-.4,-.18,H_-.012,H_+.002,m,0)
    m2,_=emi('fio',2.2,(1,.80,.62));cx('fz',-w+.05,w-.05,-.03,-.018,H_-.010,H_-.004,m2,0)
else:
    for sg in(-1,1):cx('lz',sg*.52-.035,sg*.52+.035,-d-.4,-.18,H_-.012,H_+.002,mat('dif',(.5,.5,.5),.5),0)
# portas fechadas ou plano do mundo
if modo=='porta' or modo=='luz':
    if modo=='porta':
        for sg in(-1,1):
            o=cx('pt',*sorted((sg*.0015,sg*(pw+.02))),.05,.085,.006,PH+.01,aco,.003)
    else:cx('vz',-pw-.1,pw+.1,.35,.36,-.1,PH+.2,pre,0)
NX,NZ=5,9
if modo=='bloco' or modo=='teste':
    me=bpy.data.meshes.new('mu');me.from_pydata([(-pw,.12,0),(pw,.12,0),(pw,.12,PH),(-pw,.12,PH)],[],[(0,1,2,3)]);uv=me.uv_layers.new();[setattr(uv.data[i],'uv',u) for i,u in enumerate(((0,0),(1,0),(1,1),(0,1)))];mu=bpy.data.objects.new('mu',me);s.collection.objects.link(mu)
    m,e=emi('mundo',1.);T=m.node_tree;uvn=T.nodes.new('ShaderNodeUVMap');sp=T.nodes.new('ShaderNodeSeparateXYZ');T.links.new(uvn.outputs[0],sp.inputs[0])
    def nm(op,x,y=None,z=None):
        q=T.nodes.new('ShaderNodeMath');q.operation=op
        for k,v in enumerate((x,y,z)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[k].default_value=v
            else:T.links.new(v,q.inputs[k])
        return q.outputs[0]
    VC=[]
    def eixo(s_,N):
        c_=T.nodes.new('ShaderNodeValue');VC.append(c_);p=nm('MINIMUM',nm('MAXIMUM',nm('MULTIPLY_ADD',s_,float(N),-.5),0.),float(N-1));return nm('MAXIMUM',nm('SUBTRACT',1.,nm('ABSOLUTE',nm('SUBTRACT',p,c_.outputs[0]))),0.)
    T.links.new(nm('MULTIPLY',nm('MULTIPLY',eixo(sp.outputs[0],NX),eixo(sp.outputs[1],NZ)),6.),e.inputs[1]);me.materials.append(m);mu.visible_camera=False
    def hat(i):VC[0].outputs[0].default_value=float(i%NX);VC[1].outputs[0].default_value=float(i//NX)

wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0.
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);s.collection.objects.link(cam);s.camera=cam;cam.location=(0,-2.72,1.30);cam.rotation_euler=(math.pi/2,0,0);c.sensor_fit='VERTICAL';c.sensor_height=24;PM=500.;c.lens=24*PM*2.72/1920;c.shift_y=.035;c.clip_start=.02
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_prefilter='FAST' if modo=='bloco' else 'ACCURATE';s.cycles.max_bounces=7;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.05 if modo=='bloco' else .015;s.cycles.sample_clamp_indirect=6;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=esc;s.view_settings.view_transform='Raw';r.use_persistent_data=True;s.cycles.caustics_reflective=False
r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16'
if modo in('luz','porta'):r.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
else:
    for i in ids:
        f=os.path.abspath(f'{out}{i:03d}.exr')
        if os.path.exists(f):continue
        t0=time.time();hat(i);r.filepath=f;bpy.ops.render.render(write_still=True);print('B',i,round(time.time()-t0,1),flush=True)
