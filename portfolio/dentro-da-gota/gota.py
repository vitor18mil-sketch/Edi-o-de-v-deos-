# gota.py mundo saida escala amostras [imagem_do_proximo_mundo]
import bpy,sys,math,numpy as np,random,os
from mathutils import Vector as V
W,OUT,ESC,AM=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);PX=sys.argv[5] if len(sys.argv)>5 else None
M='/tmp/claude-0/s/699197924864/scratchpad/gota/m/';HD='/tmp/claude-0/s/699197924864/scratchpad/pf/mat/'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;c=s.cycles
s.render.engine='CYCLES';c.device='CPU';c.samples=AM;c.adaptive_threshold=.02;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=14;c.transmission_bounces=12;c.glossy_bounces=6;c.diffuse_bounces=3;c.sample_clamp_indirect=8;c.caustics_reflective=False;c.caustics_refractive=True;c.blur_glossy=.3
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1080,1920,ESC;s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','2'))
s.view_settings.view_transform='Khronos PBR Neutral';s.render.image_settings.file_format='PNG';s.render.filepath=OUT
random.seed(4);rs=np.random.default_rng(4)
def mat(n,cor,ru,me=0.,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(*cor,1);q['Roughness'].default_value=ru;q['Metallic'].default_value=me
    for a,b in k.items():q[a.replace('_',' ')].default_value=b
    return m
def emi(n,cor,f):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(e.outputs[0],o.inputs[0]);return m
def vidro(n,ior,cor=(1,1,1),dens=0.,ru=0.):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();g=t.nodes.new('ShaderNodeBsdfGlass');g.inputs['IOR'].default_value=ior;g.inputs['Roughness'].default_value=ru;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(g.outputs[0],o.inputs[0])
    if dens:
        a=t.nodes.new('ShaderNodeVolumeAbsorption');a.inputs[0].default_value=(*cor,1);a.inputs[1].default_value=dens;t.links.new(a.outputs[0],o.inputs[1])
    return m
def prisma(n,ior,d=.03,tint=(1,1,1)):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();g=[]
    for c_,i in(((tint[0],0,0),ior-d),((0,tint[1],0),ior),((0,0,tint[2]),ior+d)):
        x=t.nodes.new('ShaderNodeBsdfGlass');x.inputs['Roughness'].default_value=0.;x.inputs['Color'].default_value=(*c_,1);x.inputs['IOR'].default_value=i;g.append(x)
    a=t.nodes.new('ShaderNodeAddShader');b=t.nodes.new('ShaderNodeAddShader');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(g[0].outputs[0],a.inputs[0]);t.links.new(g[1].outputs[0],a.inputs[1]);t.links.new(a.outputs[0],b.inputs[0]);t.links.new(g[2].outputs[0],b.inputs[1]);t.links.new(b.outputs[0],o.inputs[0]);return m
def graos(n,caixa,ra,m,al=1.,evita=None):   # muitos graozinhos numa malha so
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=2,radius=1.);v0=np.array([v.co[:] for v in b.verts]);f0=np.array([[v.index for v in f.verts] for f in b.faces]);b.free();V_=[];F_=[];k=0
    while k<n:
        p=np.array([rs.uniform(*c_) for c_ in caixa])
        if evita and evita(p):continue
        r=ra[0]+(ra[1]-ra[0])*rs.random()**3;V_.append(v0*[r,r,r*rs.uniform(1,al)]+p);F_.append(f0+k*len(v0));k+=1
    return malha('graos',np.concatenate(V_),np.concatenate(F_),m)
def malha(n,v,f,m):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x) for x in f]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(m);o=bpy.data.objects.new(n,me);s.collection.objects.link(o);return o
def rev(n,z,r,m,nx=160,lo=(0,0,0)):
    a=np.arange(nx)/nx*2*np.pi;v=[];f=[];id0=[]
    for zz,rr in zip(z,r):
        id0.append(len(v))
        if rr<1e-5:v.append((lo[0],lo[1],lo[2]+zz))
        else:v+=[(lo[0]+rr*math.cos(x),lo[1]+rr*math.sin(x),lo[2]+zz) for x in a]
    for k in range(len(z)-1):
        A,B=id0[k],id0[k+1];pa,pb=r[k]<1e-5,r[k+1]<1e-5
        for i in range(nx):
            j=(i+1)%nx
            if pa and pb:continue
            f.append((A,B+j,B+i) if pa else (A+i,A+j,B) if pb else (A+i,A+j,B+j,B+i))
    o=malha(n,v,f,m);import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();return o
def gota(R=1.,H=2.6,m=1.5,n=150,e=0.):   # perfil: ponta em cima, centro da barriga perto de z=0
    t=np.linspace(0,np.pi,n);r=np.sin(t)*np.sin(t/2)**m;r=r/r.max()*R;z=np.cos(t)*H/2;z=z-z[r.argmax()];return z,r
def area(loc,alvo,t,e,cor=(1,1,1),ty=None,cam=False):
    l=bpy.data.lights.new('l','AREA');l.size=t;l.energy=e;l.color=cor
    if ty:l.shape='RECTANGLE';l.size_y=ty
    o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=cam;s.collection.objects.link(o);return o
def mundo(hdr,f,rot=0.,fundo=None):
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;t=w.node_tree;b=t.nodes['Background'];e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(HD+hdr);mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value[2]=rot;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],b.inputs[0]);b.inputs[1].default_value=f
def degrade(n,loc,sx,sz,cs,forca=1.,rad=True,cen=(.5,.5)):  # fundo com luz redonda
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(-cen[0]*2,-cen[1]*2,0);mp.inputs['Scale'].default_value=(2,2,0) ;g=t.nodes.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL' if rad else 'LINEAR';r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='EASE';e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');e.inputs[1].default_value=forca
    t.links.new(tc.outputs['UV'],mp.inputs[0]);t.links.new(mp.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    el=r.color_ramp.elements;el[0].color=(*cs[0],1);el[1].color=(*cs[-1],1)
    for i,k in enumerate(cs[1:-1]):x=el.new((i+1)/(len(cs)-1));x.color=(*k,1)
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(sx,sz,1);o.data.materials.append(m);return o
def proximo(loc,larg,inv=True,f=1.,cy=.5,ax=1.):   # o mundo seguinte, visto so de dentro da gota; fora da foto, espelha
    if not PX:return
    m=bpy.data.materials.new('px');m.use_nodes=True;t=m.node_tree;t.nodes.clear();i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(PX);i.extension='MIRROR';tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');S_=7.;mp.inputs['Scale'].default_value=(S_,S_,1);mp.inputs['Location'].default_value=(.5-S_/2,cy-S_/2,0);e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=f;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(tc.outputs['UV'],mp.inputs[0]);t.links.new(mp.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=(math.pi/2,0,0));p=bpy.context.object;k=S_*(-1 if inv else 1);p.scale=(larg*k*ax,larg*16/9*k,1);p.data.materials.append(m)
    p.visible_camera=False;p.visible_glossy=False;p.visible_diffuse=False;p.visible_shadow=False;return p
def cam(loc,alvo,mm):
    d=bpy.data.cameras.new('c');d.lens=mm;d.sensor_fit='VERTICAL';d.sensor_height=36;d.clip_end=500;o=bpy.data.objects.new('c',d);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o);s.camera=o
def traz(a,loc,esc=1.,rz=0.):
    x=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=M+f'{a}/{a}.gltf');n=[o for o in bpy.data.objects if o not in x];p=bpy.data.objects.new(a,None);s.collection.objects.link(p)
    for o in n:
        if o.parent is None:o.parent=p
    p.location=loc;p.scale=(esc,)*3;p.rotation_euler[2]=rz;return p
if W=='carro':
    mundo('studio_small_08.hdr',.35,1.2)
    degrade('fundo',(0,16,-2.2),34,34,[(.0005,.002,.004),(.002,.012,.020),(.012,.075,.110)],1.,True,(.5,.5))
    tin=mat('tinta',(.42,.004,.006),.30,.55,Coat_Weight=1.,Coat_Roughness=.015,Coat_IOR=1.6)
    t=tin.node_tree;vo=t.nodes.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=55;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],vo.inputs['Vector']);nm=t.nodes.new('ShaderNodeMix');nm.data_type='VECTOR';ge=t.nodes.new('ShaderNodeNewGeometry')
    nm.inputs[0].default_value=.10;t.links.new(ge.outputs['Normal'],nm.inputs[4]);sb=t.nodes.new('ShaderNodeVectorMath');sb.operation='SUBTRACT';sb.inputs[1].default_value=(.5,.5,.5);t.links.new(vo.outputs['Color'],sb.inputs[0]);t.links.new(sb.outputs[0],nm.inputs[5]);nn=t.nodes.new('ShaderNodeVectorMath');nn.operation='NORMALIZE';t.links.new(nm.outputs[1],nn.inputs[0]);t.links.new(nn.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    # farol e para-choque: lataria vermelha em cima, folga, farol preto com lamina de luz
    pret=mat('farol',(.004,.005,.006),.08,0.,Coat_Weight=1.,Coat_Roughness=.01);bor=mat('borracha',(.003,.003,.003),.6)
    K=lambda x:.022*x*x+.075*x
    def faixa(n,sc,m,x0=-9,x1=9,nx=140):
        v=[(x,y,z+K(x)) for x in np.linspace(x0,x1,nx) for y,z in sc];q=len(sc);f=[(i*q+j,i*q+j+1,(i+1)*q+j+1,(i+1)*q+j) for i in range(nx-1) for j in range(q-1)];return malha(n,v,f,m)
    q0=[(y,0) for y in np.linspace(6,1.0,10)]+[(.95-.95*math.sin(a),.95-.95*math.cos(a)) for a in np.linspace(.02,math.pi/2,40)]+[(0,z) for z in np.linspace(1.0,2.45,12)]+[(.12-.12*math.cos(a),2.45+.12*math.sin(a)) for a in np.linspace(.2,math.pi/2,8)]+[(1.2,2.57)]
    pn=faixa('farol',q0,pret)
    faixa('folga',[(.7,2.3),(.7,3.)],bor)
    q1=[(1.2,2.70)]+[(.14-.14*math.sin(a),2.84-.14*math.cos(a)) for a in np.linspace(.02,math.pi/2,12)]+[(-.10*math.sin(q),2.84+q) for q in np.linspace(.05,1.5,24)]+[(-.10+.16*(q-1.5)**1.6,2.84+q) for q in np.linspace(1.55,7,60)]
    pn2=faixa('lataria',q1,tin)
    led=emi('led',(.86,.95,1.),11.);quente=emi('quente',(1.,.80,.52),8.);cro=mat('cromo',(.8,.82,.85),.08,1.);esc=mat('fundo_f',(.006,.007,.009),.25);len_=vidro('lente',1.52)
    faixa('led',[(-.004,2.13),(-.040,2.145),(-.040,2.225),(-.004,2.24)],led,-9,9,260)
    for i in range(-5,6):                # projetores do farol
        x=i*1.34+.10;zc_=1.34+K(x)
        o=rev('aro',[-.02,.07,.10,.07,-.10,-.10],[.50,.50,.465,.43,.38,0],cro,96);o.rotation_euler=(math.pi/2,0,0);o.location=(x,0,zc_)
        u=np.linspace(0,math.pi/2,24);o=rev('len',np.r_[-.07,-.07+.30*np.cos(u)[::-1]],np.r_[0,.40*np.sin(u)[::-1]][::1] if 0 else np.r_[0,(.40*np.sin(u))[::-1]],len_,96);o.rotation_euler=(math.pi/2,0,0);o.location=(x,0,zc_)
        o=rev('anel',[-.02,.012,.02,.012,-.02],[.335,.335,.318,.300,.300],emi('anel',(.80,.90,1.),1.9),96);o.rotation_euler=(math.pi/2,0,0);o.location=(x,-.01,zc_)
        v=[];f=[];N_=18                     # refletor em gomos
        for g_ in range(N_):
            for e_ in range(3):
                k=len(v);r0,r1=.10+.065*e_,.10+.065*(e_+1)-.010;a0,a1=2*math.pi*g_/N_+.03,2*math.pi*(g_+1)/N_-.03;dy=.030*((g_+e_)%2)
                v+=[(x+r0*math.cos(a0),-.006-dy,zc_+r0*math.sin(a0)),(x+r1*math.cos(a0),-.020,zc_+r1*math.sin(a0)),(x+r1*math.cos(a1),-.020,zc_+r1*math.sin(a1)),(x+r0*math.cos(a1),-.006-dy,zc_+r0*math.sin(a1))];f.append((k,k+1,k+2,k+3))
        o=malha('gomos',v,f,cro);o.data.polygons.foreach_set('use_smooth',[False]*len(f))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.075,location=(x,-.03,zc_));bpy.ops.object.shade_smooth();bpy.context.object.data.materials.append(quente)
    bpy.context.view_layer.update()
    ag=vidro('agua',1.333);ar_=prisma('arco',1.34,.022)
    # gota principal
    yb=.72;zb=.95-.95*math.cos(math.asin((.95-yb)/.95));R=.95;H=2.75;z,r=gota(R,H,1.15);top=z.max();z=z-top+.30
    r=np.where(z>-.30,np.maximum(r,.13+.28*np.clip((z+.30)/.6,0,1)**2),r);z[0]=.30;zz=np.r_[z[0],z];rr=np.r_[0,r]
    g=rev('gota',zz,rr,ar_,200,(0,yb,zb))
    cz=zb+float(z[r[20:].argmax()+20])
    # gotinhas
    dg=bpy.context.evaluated_depsgraph_get();pts=[];k=0
    while len(pts)<760 and k<26000:
        k+=1;x=rs.uniform(-5.5,5.5);zc=rs.uniform(2.95,9.) if rs.random()<.86 else rs.uniform(.2,2.9);ra=min(.17,.022+.040*rs.exponential(1.));ra*=.55 if zc<2.8 else 1.;hit,lo,no,_,_,_=s.ray_cast(dg,V((x,-6,zc)),V((0,1,0)))
        if not hit or any((lo-p).length<(ra+q)*1.05 for p,q in pts):continue
        if (lo-V((0,yb,zb))).length<ra+.55:continue
        pts.append((lo.copy(),ra));hh=ra*rs.uniform(.70,.92);u=np.linspace(0,math.pi/2,16);o=rev('g',np.r_[-.02,hh*np.cos(u)[::-1]],np.r_[ra*.93,(ra*np.sin(u)**.8)[::-1]],ar_,40);o.rotation_euler=no.to_track_quat('Z','Y').to_euler();o.location=lo;o.scale=(1,1+.25*rs.random(),1)
    proximo((0,yb+4.4,cz),*((2.0,True,1.9,.47,1.5) if os.environ.get('PERTO') else (1.9,True,1.5,.50,1.7)))
    graos(1100,((-7,7),(-3,9),(cz-4.2,2.)),(.010,.050),ar_,2.4,lambda p:(abs(p[0])<1.5 and p[2]>cz-1.7 and p[1]<3) or p[2]>K(p[0])-.1)
    # teto e parede de luz em colmeia, como nos estudios de estetica
    def colmeia(R_,nx,ny,esp,m):
        E_={};h=R_*3**.5
        for i in range(-nx,nx+1):
            for j in range(-ny,ny+1):
                cx_,cy_=i*1.5*R_,j*h+(h/2 if i%2 else 0);p=[(cx_+R_*math.cos(math.pi/3*k),cy_+R_*math.sin(math.pi/3*k)) for k in range(6)]
                for k in range(6):
                    a_,b_=p[k],p[(k+1)%6];E_[tuple(sorted([(round(a_[0],2),round(a_[1],2)),(round(b_[0],2),round(b_[1],2))]))]=1
        v=[];f=[]
        for a_,b_ in E_:
            a_,b_=np.array(a_),np.array(b_);u=(b_-a_)/np.linalg.norm(b_-a_);w_=np.array([-u[1],u[0]])*esp/2;a_=a_+u*esp*.9;b_=b_-u*esp*.9;k=len(v)
            for q in(a_-w_,b_-w_,b_+w_,a_+w_):v.append((q[0],q[1],0))
            f.append((k,k+1,k+2,k+3))
        return malha('colmeia',v,f,m)
    o=colmeia(2.1,9,8,.060,emi('hex',(.42,.80,1.),2.6));o.location=(.9,15.55,-2.6);o.rotation_euler=(math.pi/2,0,0)
    pls=[mat('placa%d'%q_,c__,ru_,.55) for q_,(c__,ru_) in enumerate((((.012,.050,.075),.30),((.020,.085,.120),.22),((.006,.028,.048),.38)))]
    for q_ in range(3):
        v=[];f=[];R_=2.1;h=R_*3**.5
        for i in range(-9,10):
            for j in range(-8,9):
                if rs.integers(3)!=q_ and (i*7+j*13)%3!=q_:continue
                if (i*7+j*13)%3!=q_:continue
                cx_,cy_=.9+i*1.5*R_,-2.6+j*h+(h/2 if i%2 else 0);d0=rs.uniform(.10,.75);tx_,tz_=rs.normal(0,.055,2);k=len(v)
                for rr_,yy in((R_*.955,0.),(R_*.955,-d0),(R_*.86,-d0-.09)):
                    for g_ in range(6):X_,Z_=rr_*math.cos(math.pi/3*g_),rr_*math.sin(math.pi/3*g_);v.append((cx_+X_,15.9+yy+(tx_*X_+tz_*Z_ if yy else 0),cy_+Z_))
                for g_ in range(6):
                    h_=(g_+1)%6;f+=[(k+g_,k+h_,k+6+h_,k+6+g_),(k+6+g_,k+6+h_,k+12+h_,k+12+g_)]
                f.append(tuple(k+12+g_ for g_ in range(6)))
        o=malha('placas',v,f,pls[q_]);o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons))
    ch=mat('chao',(.006,.012,.016),.07);bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,cz-4.3));bpy.context.object.data.materials.append(ch);t=ch.node_tree;ns=t.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.1;ns.inputs['Detail'].default_value=3.;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],ns.inputs[0]);bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.06;t.links.new(ns.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    o=colmeia(1.9,8,8,.10,emi('hex2',(1.,.96,.92),13.));o.location=(0,-10,10.5);o.rotation_euler=(.95,0,0);o.visible_camera=False;o.visible_transmission=False
    area((-7,-6,7),(0,0,2),1.2,900,(1,.97,.93),9);area((7,-3,-1),(0,1,0),1.,420,(.55,.9,1.),8);area((-9,4,5),(2,16,-3),2.5,1500,(.55,.85,1.));area((9,6,-4),(0,16,-3),2.,700,(1.,.30,.22));area((0,5,-6),(0,1,-1),4,350,(.6,.95,1.))
    if os.environ.get('PERTO'):cam((0,-5.4,cz+.10),(0,1,cz+.16),60)
    else:cam((0,-13.6,cz-.1),(0,1,cz+1.15),60)
if W=='luz':
    mundo('brown_photostudio_02.hdr',.13,.6)
    def tx(n,esc,cor=None):
        m=mat(n,(1,1,1),.7);t=m.node_tree;q=t.nodes['Principled BSDF'].inputs;tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,)*3;t.links.new(tc.outputs['UV'],mp.inputs[0]);im={}
        for k in'dnr':
            i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(M+f'{n}_{k}.jpg');t.links.new(mp.outputs[0],i.inputs[0]);im[k]=i
            if k!='d':i.image.colorspace_settings.name='Non-Color'
        if cor:
            x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;t.links.new(im['d'].outputs[0],x.inputs[6]);x.inputs[7].default_value=(*cor,1);t.links.new(x.outputs[2],q['Base Color'])
        else:t.links.new(im['d'].outputs[0],q['Base Color'])
        nm=t.nodes.new('ShaderNodeNormalMap');t.links.new(im['n'].outputs[0],nm.inputs[1]);t.links.new(nm.outputs[0],q['Normal']);t.links.new(im['r'].outputs[0],q['Roughness']);return m
    bpy.ops.mesh.primitive_plane_add(size=10,location=(0,2.3,3),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(tx('plastered_wall',3.,(.75,.27,.12)))
    rip=mat('ripado',(.30,.125,.045),.42);t=rip.node_tree;ns=t.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=6.;ns.inputs['Detail'].default_value=8.;tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,9,.5);cr_=t.nodes.new('ShaderNodeValToRGB');cr_.color_ramp.elements[0].position=.3;cr_.color_ramp.elements[0].color=(.13,.045,.014,1);cr_.color_ramp.elements[1].position=.72;cr_.color_ramp.elements[1].color=(.46,.20,.075,1);t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],ns.inputs[0]);t.links.new(ns.outputs[0],cr_.inputs[0]);t.links.new(cr_.outputs[0],t.nodes['Principled BSDF'].inputs[0])
    fita=emi('fita',(1.,.42,.12),3.4);v=[];f=[]
    for i in range(44):
        x=-1.62+i*.046;k=len(v);x0,x1,y0,y1,z0,z1=x,x+.027,2.19,2.25,.0,3.6
        v+=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)];f+=[(k,k+1,k+2,k+3),(k,k+3,k+7,k+4),(k+1,k+5,k+6,k+2)]
    o=malha('ripas',v,f,rip);o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons))
    malha('fita',[(.43,2.21,0),(.455,2.21,0),(.455,2.21,3.6),(.43,2.21,3.6)],[(0,1,2,3)],fita);malha('rod',[(-1.7,2.18,.07),(.43,2.18,.07),(.43,2.18,.10),(-1.7,2.18,.10)],[(0,1,2,3)],fita)
    bpy.ops.mesh.primitive_plane_add(size=10,location=(0,0,0));bpy.context.object.data.materials.append(tx('herringbone_parquet',4.))
    traz('modern_arm_chair_01',(.62,1.25,0),1.,-.45);traz('round_wooden_table_01',(-.62,1.05,0),.62,0.);bpy.context.view_layer.update()
    tz=max((o.matrix_world@V(b)).z for o in bpy.data.objects if o.parent and o.parent.name.startswith('round') and o.type=='MESH' for b in o.bound_box);traz(os.environ.get('VA','potted_plant_04'),(-.62,1.05,tz),.9,.3)
    lat=mat('latao',(.86,.60,.26),.20,1.);pre=mat('fio',(.01,.01,.01),.5)
    Z=1.52;cr=prisma('cristal',1.47,.035);z,r=gota(.30,.98,1.3);zt=Z+z.max();rev('pend',z,r,cr,220,(0,0,Z))
    for a in range(46):
        h=rs.uniform(-.22,.30);rm=.17*math.cos(h*2.6);an=rs.uniform(0,6.28);q=rm*rs.random()**.5;b=.003+.008*rs.random()**2
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=b,location=(q*math.cos(an),q*math.sin(an),Z+h));bpy.ops.object.shade_smooth();bpy.context.object.data.materials.append(vidro('ar',1/1.47) if a==0 else bpy.data.materials['ar'])
    rev('capa',[-.11,-.11,-.10,.03,.05,.05],[0,.082,.086,.050,.046,0],lat,96,(0,0,zt));rev('cabo',[.05,3.],[.006,.006],pre,16,(0,0,zt))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=.030,location=(0,0,Z+.20));bpy.context.object.data.materials.append(emi('led',(1.,.66,.30),60))
    # cacho de gotas menores, com a luz dentro
    for x,y,z_,e_ in((-.52,.75,2.18,.44),(.50,.55,2.02,.52),(-.33,1.35,1.72,.34),(.80,1.25,1.62,.40),(-.80,1.45,1.42,.36),(.34,1.55,2.45,.38),(-.16,1.6,2.42,.30)):
        rev('p2',z*e_,r*e_,cr,110,(x,y,z_));q=z_+z.max()*e_;rev('c2',np.array([-.11,-.11,-.10,.03,.05,.05])*e_,np.array([0,.082,.086,.050,.046,0])*e_,lat,48,(x,y,q));rev('f2',[.02,3.],[.003,.003],pre,10,(x,y,q))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=.060*e_,location=(x,y,z_+.02*e_));bpy.ops.object.shade_smooth();bpy.context.object.data.materials.append(bpy.data.materials['led'])
        l=bpy.data.lights.new('q','POINT');l.energy=9*e_;l.color=(1,.60,.26);l.shadow_soft_size=.05;o=bpy.data.objects.new('q',l);o.location=(x,y,z_-.30*e_);o.visible_camera=False;o.visible_transmission=False;s.collection.objects.link(o)
    graos(300,((-1.3,1.3),(-1.6,2.0),(.1,2.9)),(.0016,.0075),emi('po',(1.,.52,.16),3.2),1.,lambda p:abs(p[0])<.34 and abs(p[2]-Z)<.55 and p[1]<1.2)
    pc=traz('pachira_aquatica_01',(0,0,0));bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.name.startswith('pachira') and o.type=='MESH':
            if o.name.startswith(('pachira_aquatica_01_bark_d','pachira_aquatica_01_leaves_d')):o.location=(-1.02,1.85,.0);o.rotation_euler=(math.pi/2,0,0) if 0 else o.rotation_euler
            else:bpy.data.objects.remove(o)
    l=bpy.data.lights.new('p','POINT');l.energy=60;l.color=(1,.64,.30);l.shadow_soft_size=.16;o=bpy.data.objects.new('p',l);o.location=(0,-.02,Z-.45);o.visible_camera=False;o.visible_transmission=False;o.visible_glossy=False;s.collection.objects.link(o)
    area((-3,-2.5,3.2),(0,.6,1),1.6,85,(1,.82,.62));area((2.4,-1,1.8),(0,0,Z),.3,16,(1,.9,.75),1.6)
    proximo((0,1.25,Z),.62,True,1.,.52,1.45)
    cam((0,-4.6,1.36),(0,0,1.30),62)
if W=='folha':
    mundo('brown_photostudio_02.hdr',.05,.6)
    degrade('fundo',(0,15,-1),30,34,[(.0004,.002,.004),(.002,.018,.018),(.030,.130,.075)],1.,True,(.5,.52))
    def folha(n,P,larg,m,nu=34,nv=120,cai=.25):
        P=[V(p) for p in P];v=[];f=[]
        for j in range(nv):
            q=j/(nv-1);c_=P[0]*(1-q)**3+P[1]*3*q*(1-q)**2+P[2]*3*q*q*(1-q)+P[3]*q**3;d=(P[1]-P[0])*3*(1-q)**2+(P[2]-P[1])*6*q*(1-q)+(P[3]-P[2])*3*q*q;d.normalize();l_=d.cross(V((0,-.55,1))).normalized();nn=l_.cross(d).normalized()
            w=larg*(max(0,math.sin(math.pi*min(1,q**.72)))**.85)*(1-.25*q)+.035*(1-q)+.02
            for i in range(nu+1):
                u=i/nu*2-1;on=.045*larg*math.sin(q*34+abs(u)*5)*abs(u)**2;v.append(c_+l_*u*w+nn*(-cai*larg*abs(u)**1.6*(w/larg)+on+.05*larg*math.exp(-(u*w/larg/.05)**2)*-.5))
        for j in range(nv-1):
            for i in range(nu):k=j*(nu+1)+i;f.append((k,k+1,k+nu+2,k+nu+1))
        o=malha(n,v,f,m);uv=o.data.uv_layers.new(name='uv');L_=np.zeros(len(o.data.loops),int);o.data.loops.foreach_get('vertex_index',L_);uv.data.foreach_set('uv',np.stack([L_%(nu+1)/nu,L_//(nu+1)/(nv-1)],-1).ravel());return o
    fo=mat('folha',(.02,.16,.03),.28,0.,Coat_Weight=.6,Coat_Roughness=.12);t=fo.node_tree;q=t.nodes['Principled BSDF'].inputs;uvn=t.nodes.new('ShaderNodeTexCoord');sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(uvn.outputs['UV'],sx.inputs[0])
    def mm(op,a,b=None,c_=None):
        n=t.nodes.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b,c_)):
            if hasattr(x,'default_value'):t.links.new(x,n.inputs[i])
            elif x is not None:n.inputs[i].default_value=x
        return n.outputs[0]
    au=mm('ABSOLUTE',mm('SUBTRACT',sx.outputs[0],.5));vei=mm('POWER',mm('ABSOLUTE',mm('SINE',mm('MULTIPLY',mm('SUBTRACT',sx.outputs[1],mm('MULTIPLY',au,.36)),44.))),.35);cen=mm('SMOOTH_MIN',mm('MULTIPLY',au,28.),1.,.3);ner=mm('MULTIPLY',vei,cen)
    ns=t.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=26.;ns.inputs['Detail'].default_value=5.;t.links.new(uvn.outputs['UV'],ns.inputs[0]);rp=t.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].color=(.20,.42,.10,1);e[1].color=(.006,.085,.022,1);e[1].position=.9;t.links.new(mm('ADD',mm('MULTIPLY',ner,.85),mm('MULTIPLY',ns.outputs[0],.18)),rp.inputs[0]);t.links.new(rp.outputs[0],q['Base Color'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.05;t.links.new(ner,bp.inputs['Height']);t.links.new(bp.outputs[0],q['Normal'])
    tr=t.nodes.new('ShaderNodeBsdfTranslucent');t.links.new(rp.outputs[0],tr.inputs[0]);mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.38;out=t.nodes['Material Output'];t.links.new(t.nodes['Principled BSDF'].outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0])
    hl=folha('heroi',[(-6.5,2.0,1.2),(-3.6,.8,5.4),(-.3,0,4.6),(0,0,1.45)],1.75,fo)
    folha('f2',[(6.5,5.,-5.),(5.,3.6,2.),(3.2,3.4,4.5),(2.3,3.2,3.0)],1.3,fo);folha('f3',[(-7,5.5,-7.),(-5,4.6,-1.5),(-3.6,4.2,1.),(-2.6,4.,-.4)],1.35,fo)
    for i in range(26):        # mata ao fundo
        x=rs.uniform(-9,9);y=rs.uniform(7,13.5);z0=rs.uniform(-9,2.);d_=(-1 if x>0 else 1)*rs.uniform(.6,2.6);h=rs.uniform(3.5,7.5)
        folha('mata',[(x*1.15,y+.6,z0),(x*1.1,y,z0+h*.6),(x+d_*.5,y-.3,z0+h),(x+d_,y-.5,z0+h*rs.uniform(.45,.8))],rs.uniform(.7,1.5),fo,14,50)
    R=.95;H=2.75;z,r=gota(R,H,1.15);top=z.max();z=z-top+1.62;ar_=prisma('arco',1.34,.035);rev('gota',np.r_[1.62,z],np.r_[0,np.maximum(r,.05)],ar_,200);cz=float(z[r.argmax()])
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();pts=[];k=0
    while len(pts)<150 and k<9000:       # orvalho
        k+=1;ra=.03+.05*rs.exponential(1.);ra=min(ra,.26);hit,lo,no,_,ob,_=s.ray_cast(dg,V((rs.uniform(-5,5),-8,rs.uniform(-4,8))),V((rs.uniform(-.03,.03),1,-.05)).normalized())
        if not hit or not ob.name.startswith(('heroi','f2','f3')) or any((lo-p).length<(ra+q_)*1.15 for p,q_ in pts) or (lo-V((0,0,1.3))).length<.7:continue
        if no.y>0:no=-no
        pts.append((lo.copy(),ra));u=np.linspace(0,math.pi/2,14);hh=ra*.85;o=rev('orv',np.r_[-.01,hh*np.cos(u)[::-1]],np.r_[ra*.9,(ra*np.sin(u)**.8)[::-1]],ar_ if ra>.1 else ar_,36);o.rotation_euler=no.to_track_quat('Z','Y').to_euler();o.location=lo
    def planta(a,nome,loc,esc,rot):
        x=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=M+f'{a}/{a}.gltf')
        for o in [o for o in bpy.data.objects if o not in x]:
            if o.type=='MESH' and nome in o.name:o.location=loc;o.scale=(esc,)*3;o.rotation_mode='XYZ';o.rotation_euler=rot
            else:bpy.data.objects.remove(o)
    A='anthurium_botany_01';C='calathea_orbifolia_01';F='fern_02'
    P_='periwinkle_plant'
    for a,n_,l_,e_,r_ in((A,'_01_a',(-4.2,7,-8.),9.5,(0,0,.4)),(A,'_01_b',(3.9,5.5,-8.),10.,(0,0,2.2)),(A,'_01_c',(.3,8.5,-8.),11,(0,0,1.2)),(C,'_01_a',(-2.5,3.8,-7.8),8.,(0,0,.9)),(C,'_01_b',(2.0,3.2,-7.6),8.,(0,0,2.6)),
        (F,'_b',(-5.2,10,-6.),15.,(0,0,0)),(F,'_c',(5.6,10.5,-5.5),15.,(0,0,1.4)),(F,'_b',(.8,13,-6.5),16.,(0,0,2.6)),(F,'_b',(-7.5,12,-1.),15.,(0,.5,1.)),(F,'_c',(8.2,12,.5),15.,(0,-.5,2.)),(A,'_01_a',(-7.,9.5,-3.5),10,(0,.5,1.1)),(A,'_01_b',(7.4,9.,-3.),11,(0,-.5,.3)),
        (P_,'_01_L',(-3.0,5.0,-7.4),16.,(0,0,0)),(P_,'_02_L',(2.9,5.4,-7.6),17.,(0,0,1.)),(P_,'_03_L',(.2,6.5,-7.5),16.,(0,0,2.)),(P_,'_02_L',(-4.9,7.5,-4.8),16.,(0,.2,2.5)),(P_,'_01_L',(5.2,8.,-5.),16.,(0,-.2,.5))):planta(a,n_,l_,e_,r_)
    graos(190,((-6,6),(-3.5,13),(-7.5,8)),(.012,.060),emi('vaga',(1.,.62,.10),5.),1.,lambda p:abs(p[0])<1.3 and abs(p[2]-cz)<1.9 and p[1]<5)
    graos(500,((-6,6),(-3,10),(-8,8)),(.006,.022),ar_,1.5,lambda p:abs(p[0])<1.3 and abs(p[2]-cz)<1.9)
    for x,y,z_ in((-2.6,4.5,-3.2),(2.9,4.2,-2.2),(-3.4,7,1.5),(3.3,7.5,2.6),(.6,6.5,-5.2)):
        l=bpy.data.lights.new('v','POINT');l.energy=170;l.color=(1,.80,.30);l.shadow_soft_size=.1;o=bpy.data.objects.new('v',l);o.location=(x,y,z_);o.visible_camera=False;s.collection.objects.link(o)
    proximo((0,4.4,cz),1.9,True,1.15,.57,1.6)
    area((-4,5,11),(-1,0,3),2.2,1500,(.72,1.,.70));area((6,-7,5),(0,0,0),1.,420,(.70,.62,1.),7);area((-7,-6,2),(0,0,0),.8,260,(1.,.55,.85),7)
    if os.environ.get('PERTO'):cam((0,-5.4,cz+.1),(0,0,cz+.16),60)
    else:cam((0,-13.6,cz-.1),(0,1,cz+.35),60)
bpy.ops.render.render(write_still=True)
