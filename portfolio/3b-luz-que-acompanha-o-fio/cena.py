import bpy,sys,os,time,numpy as np,math
from cabelo import *
a=sys.argv;OUT,MODO,LARG,AM=a[1],a[2],int(a[3]),int(a[4]);FR=[float(x) for x in a[5:]]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=AM;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=7;c.transmission_bounces=5;c.glossy_bounces=4;c.diffuse_bounces=2;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','4'));sc.render.resolution_x=LARG;sc.render.resolution_y=LARG*16//9;sc.cycles_curves.shape='RIBBONS' if hasattr(sc,'cycles_curves') else None
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.image_settings.file_format='PNG'
def no(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for i,v in k.items():n.inputs[i].default_value=v
    return n
def mat_cabelo():
    m=bpy.data.materials.new('cab');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');h=nt.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='MELANIN'
    A=nt.nodes.new('ShaderNodeAttribute');A.attribute_name='mel';R=nt.nodes.new('ShaderNodeAttribute');R.attribute_name='rug'
    nt.links.new(A.outputs['Fac'],h.inputs['Melanin']);nt.links.new(R.outputs['Fac'],h.inputs['Roughness']);h.inputs['Melanin Redness'].default_value=.52;h.inputs['Radial Roughness'].default_value=.35;h.inputs['Coat'].default_value=.0;h.inputs['Random Color'].default_value=.18 if 'Random Color' in h.inputs else 0;h.inputs['Random Roughness'].default_value=.15;h.inputs['Offset'].default_value=math.radians(2.5)
    nt.links.new(h.outputs[0],o.inputs[0]);return m
def pbr(n,cor,ru,me=0,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Roughness'].default_value=ru;b.inputs['Metallic'].default_value=me
    for i,v in k.items():b.inputs[i.replace('_',' ')].default_value=v
    return m
def area(loc,alvo,tx,ty,pot,cor=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=tx;l.size_y=ty;l.energy=pot;l.color=cor;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc
    from mathutils import Vector
    o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
cab=None
def poe_cabelo(P,mel,rug,raio=.00006):
    global cab
    N,K=P.shape[:2]
    if cab is not None and len(cab.data.curves)!=N:
        h=cab.data;bpy.data.objects.remove(cab);bpy.data.hair_curves.remove(h);cab=None
    if cab is None:
        h=bpy.data.hair_curves.new('h');h.add_curves([K]*N);cab=bpy.data.objects.new('h',h);sc.collection.objects.link(cab);h.materials.append(MC)
        for n in('mel','rug'):h.attributes.new(n,'FLOAT','POINT')
        h.attributes.new('radius','FLOAT','POINT') if 'radius' not in h.attributes else None
        s=np.linspace(0,1,K)[None];h.attributes['radius'].data.foreach_set('value',np.repeat(raio*(1-.75*sm(s,.75,1)),N,0).ravel().astype('f4'))
    h=cab.data;h.attributes['position'].data.foreach_set('vector',P.ravel());h.attributes['mel'].data.foreach_set('value',mel.ravel().astype('f4'));h.attributes['rug'].data.foreach_set('value',rug.ravel().astype('f4'));h.update_tag()
MC=mat_cabelo()
# corpo: ombros e costas em tecido escuro (só silhueta)
def corpo():
    from scipy.interpolate import PchipInterpolator as PI
    zk=[-1.6,-.95,-.72,-.45,-.33,-.275,-.242,-.215,-.19,-.16,-.08];oP=PI(zk,[.30,.205,.158,.165,.190,.184,.160,.112,.074,.056,.054]);pP=PI(zk,[.20,.13,.10,.092,.092,.085,.075,.066,.060,.056,.056])
    n=150;z=np.linspace(-1.6,-.085,n);V=[];F=[]
    for zz in z:
        om=float(oP(zz));pr=float(pP(zz))
        for t in np.linspace(0,2*np.pi,64,endpoint=False):
            cx,sx=np.cos(t),np.sin(t);V.append((np.sign(cx)*abs(cx)**.85*om,np.sign(sx)*abs(sx)**.85*pr+.018,zz))
    for i in range(n-1):
        for j in range(64):F.append((i*64+j,i*64+(j+1)%64,(i+1)*64+(j+1)%64,(i+1)*64+j))
    m=bpy.data.meshes.new('c');m.from_pydata(V,[],F);m.shade_smooth();o=bpy.data.objects.new('c',m);sc.collection.objects.link(o);m.materials.append(pbr('tec',(.010,.006,.008),.5,Specular_IOR_Level=.12))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=32);h=bpy.context.object;h.scale=(.083,.1,.115);h.data.materials.append(pbr('cr',(.03,.017,.012),.7))
corpo()
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.020,.013,.012,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
cam=bpy.data.cameras.new('k');ca=bpy.data.objects.new('k',cam);sc.collection.objects.link(ca);sc.camera=ca;cam.lens=70;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36
def mira(loc,alvo):
    from mathutils import Vector
    ca.location=loc;ca.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
if __name__=='__main__':
    pre=0 if MODO=='opaco' else 1
    area((-.62,-1.0,.62),(0,0,-.10),.22,1.0,30 if pre else 16,(1,.93,.86) if pre else (.86,.92,1));area((.95,.40,.30),(0,0,-.1),.25,1.1,20*(.35+.65*pre),(1,.84,.70));area((-.95,.50,.2),(0,0,-.1),.2,1.,14*(.35+.65*pre),(1,.72,.72));area((.62,-1.15,-.18),(0,0,-.28),.28,1.2,17 if pre else 8,(1.,.91,.84))
    mira((.08,-1.02,-.06),(0,0,-.205))
    for f in FR:
        t0=time.time();P,d,M,luz,cm,phi=fios(bal=1. if MODO=='bal' else 0,t=f)
        lz=np.clip(luz[M]*1.15,0,1)[:,None]*sm(d,.11,.36)*(0 if MODO=='opaco' else 1);mel=.76-.52*lz-.05*sm(d,.3,.6);rug=np.full_like(mel,.42 if MODO=='opaco' else .24)
        poe_cabelo(P,mel,rug);print('geo %.1f'%(time.time()-t0));sc.render.filepath=os.path.abspath(f'{OUT}/{MODO}_{int(f*100):04d}.png');bpy.ops.render.render(write_still=True);print('tempo %.1f'%(time.time()-t0),flush=True)
