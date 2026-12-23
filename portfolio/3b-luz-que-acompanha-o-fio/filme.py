# 3B salão animado: 450 quadros (15 s). A 0-72 fio sem luz | B 72-208 pincel | C 208-310 balanço | D 310-450 arco e marca
import sys;AR=sys.argv[1:];sys.argv=['x','r','x',AR[1],AR[2]]
import cena as ce;from cena import *
OUT=AR[0];FR=[int(x) for x in AR[3:]] if AR[3]!='p' else list(range(int(AR[4]),451,int(AR[5])))
from mathutils import Vector
io=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
mix=lambda a,b,u:np.array(a)*(1-u)+np.array(b)*u
# ---- arco luminoso + parede
def emis(n,cor,f):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f;nt.links.new(e.outputs[0],o.inputs[0]);return m,e
def arco(r,h,y,n=64):
    a=np.linspace(np.pi,0,n);return [(-r,y,-h)]+[(r*np.cos(t),y,r*np.sin(t)) for t in a]+[(r,y,-h)]
AX,AZ=0.,-.03;R_=.335
def tubo(pts,raio,mat):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=raio;c.bevel_resolution=8;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    o=bpy.data.objects.new('t',c);sc.collection.objects.link(o);c.materials.append(mat);o.location=(AX,0,AZ);return o
OURO=pbr('ouro',(.83,.52,.26),.22,1.);YA=.62
tubo(arco(R_,1.4,YA-.02),.0085,OURO);tubo(arco(R_+.045,1.4,YA+.01),.003,OURO)
P=arco(R_-.004,1.4,YA+.09);m=bpy.data.meshes.new('ni');m.from_pydata(P,[],[list(range(len(P)))]);ni=bpy.data.objects.new('ni',m);sc.collection.objects.link(ni);ni.location=(AX,0,AZ)
mn=bpy.data.materials.new('ni');mn.use_nodes=True;nt=mn.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');EM=nt.nodes.new('ShaderNodeEmission');g=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeVectorMath');mp.operation='LENGTH';sb=nt.nodes.new('ShaderNodeVectorMath');sb.operation='SUBTRACT';sb.inputs[1].default_value=(0,0,-.10)
sc_=nt.nodes.new('ShaderNodeVectorMath');sc_.operation='MULTIPLY';sc_.inputs[1].default_value=(1.5,0,1.);rp=nt.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(1.,.50,.30,1);rp.color_ramp.elements[1].color=(.13,.030,.028,1);rp.color_ramp.elements[1].position=.62;rp.color_ramp.interpolation='EASE'
nt.links.new(g.outputs['Object'],sb.inputs[0]);nt.links.new(sb.outputs[0],sc_.inputs[0]);nt.links.new(sc_.outputs[0],mp.inputs[0]);nt.links.new(mp.outputs['Value'],rp.inputs[0]);nt.links.new(rp.outputs[0],EM.inputs[0]);nt.links.new(EM.outputs[0],o.inputs[0]);m.materials.append(mn)
# parede com o vão do arco (moldura) e caneluras
def parede():
    V=[];F=[];pa=arco(R_,1.4,YA);n=len(pa)
    for (x,y,z) in pa:
        V.append((x,y,z));an=np.arctan2(max(z,0)+1e-6,x) if z>=0 else (0 if x>0 else np.pi);V.append((3*np.cos(an) if z>=0 else np.sign(x)*3,y,3*np.sin(an) if z>=0 else z));V.append((x,y+.10,z))
    for i in range(n-1):a=3*i;b=a+3;F+=[(a,a+1,b+1,b),(a,b,b+2,a+2)]
    m=bpy.data.meshes.new('pa');m.from_pydata(V,[],F);o=bpy.data.objects.new('pa',m);sc.collection.objects.link(o);o.location=(AX,0,AZ);m.materials.append(pbr('pa',(.085,.034,.034),.65))
parede()
# ---- pincel de mechas: cabo, virola e cerdas chatas; ponta em (0,0,0), cabo em +Z
def pincel():
    g=bpy.data.objects.new('pin',None);sc.collection.objects.link(g)
    def rev(perf,mat,ach=1.):
        n=32;V=[(r*np.cos(t),r*ach*np.sin(t),z) for r,z in perf for t in np.linspace(0,2*np.pi,n,endpoint=False)];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(perf)-1) for j in range(n)]
        m=bpy.data.meshes.new('p');m.from_pydata(V,[],F);m.shade_smooth();o=bpy.data.objects.new('p',m);sc.collection.objects.link(o);m.materials.append(mat);o.parent=g
    rev([(.0001,.0265),(.0128,.0265),(.0130,.0275),(.0129,.0290),(.0126,.0292),(.0126,.0305),(.0129,.0308),(.0126,.0350),(.0100,.0440),(.0068,.0520),(.0060,.0540)],OURO,.30)
    rev([(.0056,.053),(.0058,.062),(.0050,.085),(.0038,.120),(.0034,.155),(.0037,.185),(.0028,.191),(.0001,.192)],pbr('cabo',(.035,.008,.010),.12,Coat_Weight=1.))
    r=np.random.default_rng(1)
    def cerdas(nome,N,z0,z1,raio,cor,em,esp,rug):
        u=r.uniform(-1,1,N);v=np.clip(r.normal(0,.42,N),-1,1);z=np.linspace(z0,z1,8);s=np.clip(1-z/.028,0,1)[None];Q=np.zeros((N,8,3),'f4')
        Q[...,0]=u[:,None]*.0121*(1+.05*s);Q[...,1]=v[:,None]*.0032*esp*(1-.45*s);Q[...,2]=z[None]+(r.normal(0,.00035,N)[:,None]+.0006*u[:,None]**4)*s
        h=bpy.data.hair_curves.new(nome);h.add_curves([8]*N);o=bpy.data.objects.new(nome,h);sc.collection.objects.link(o);o.parent=g;h.attributes['position'].data.foreach_set('vector',Q.ravel())
        a=h.attributes.new('radius','FLOAT','POINT') if 'radius' not in h.attributes else h.attributes['radius'];a.data.foreach_set('value',np.full(N*8,raio,'f4'));mm=pbr(nome,cor,rug);b=mm.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.62,.32,1);b.inputs['Emission Strength'].default_value=em;h.materials.append(mm)
    cerdas('ce',1900,.028,0,.00012,(.42,.22,.10),.015,1.,.4)          # cerda castanho-mel
    cerdas('pr',1500,.0105,-.0006,.00034,(.86,.80,.74),.02,1.25,.28)  # produto cremoso na ponta
    return g
PIN=pincel();PIN.scale=(1.55,1.6,1.35)
lp=bpy.data.lights.new('lp','POINT');lp.color=(1,.62,.30);lp.shadow_soft_size=.02;LP=bpy.data.objects.new('lp',lp);sc.collection.objects.link(LP)
key=area((-.62,-1.0,.62),(0,0,-.10),.22,1.0,30);rd=area((.95,.40,.30),(0,0,-.1),.25,1.1,18,(1,.84,.70));re=area((-.95,.45,.2),(0,0,-.1),.2,1.,13,(1,.72,.72));fr=area((.62,-1.15,-.18),(0,0,-.28),.28,1.2,16,(1.,.91,.84))
# ---- passadas do pincel: (ini, fim, x em cima, x embaixo, z0, z1, meia largura da faixa pintada)
PAS=[(84,138,.030,.045,-.150,-.330,.050),(140,164,-.055,-.062,-.12,-.40,.062),(162,184,.062,.067,-.13,-.40,.055),(182,204,-.120,-.125,-.13,-.40,.060)]
def pos_pin(f):
    for a,b,x0,x1,z0,z1,l in PAS:
        if a<=f<=b:
            u=(f-a)/(b-a);u=u*u*(3-2*u)*.55+u*.45;return x0+(x1-x0)*u+.006*np.sin(u*7),z0+(z1-z0)*u
    return None
def pinta(X,Z,f):
    """0..1: quanto cada ponto já foi pintado (o pincel passou por ele)"""
    o=np.zeros_like(X)
    for a,b,x0,x1,z0,z1,l in PAS:
        if f<a:continue
        u=min(1,(f-a)/(b-a));u=u*u*(3-2*u)*.55+u*.45;zb=z0+(z1-z0)*u;w=np.clip((Z-zb)/.022,0,1) if f<=b else 1.;lat=1-sm(np.abs(X-(x0+x1)/2),l*.75,l*1.35);o=np.maximum(o,w*lat*(1. if f<=b else 1))
    return np.maximum(o,sm(np.float32(f),196,212))
LZ=float(os.environ.get('LZ',.12))
def visto(P,f):
    if f>=140:return np.ones(len(P),bool)
    m=P[:,::4];return ((m[...,1]<-.045)&(m[...,2]>-.50)&(m[...,2]<-.01)).sum(1)>=2
def monta(f):
    c=f>=208;bal=.0
    if f<72:u=f/72;loc=mix((.16,-.56,-.17),(.10,-.60,-.24),u);al=mix((.035,0,-.20),(.03,0,-.255),u);bal=.16
    elif f<140:u=io((f-72)/68);loc=mix((.02,-.50,-.17),(.12,-.50,-.26),u);al=mix((.03,0,-.185),(.04,0,-.275),u);bal=.10
    elif f<208:u=io((f-140)/66);loc=mix((.02,-.98,-.20),(-.02,-1.06,-.18),u);al=mix((0,0,-.245),(0,0,-.235),u);bal=.12
    elif f<310:u=(f-208)/102;loc=mix((-.34,-1.02,-.10),(.22,-1.05,-.12),io(u)*.6+u*.4);al=mix((0,0,-.205),(0,0,-.21),u);bal=1.0*np.sin(np.pi*np.clip((f-208)/96,0,1))**.7+.10
    else:u=1-(1-min(1,(f-310)/110))**3;loc=mix((.05,-1.22,-.05),(.0,-1.62,-.03),u);al=mix((0,0,-.17),(0,0,-.045),u);bal=.12
    mira(loc,al);cam.lens=70;cam.dof.use_dof=f<140;cam.dof.focus_distance=float(np.linalg.norm(np.array(loc)-np.array((al[0],-.105,al[2]))));cam.dof.aperture_fstop=3.6
    P,d,M,luz,cm,phi=fios(bal=bal,t=(f-208)/102*2*np.pi*1.25 if c and f<310 else f/30*1.3)
    P0=P;k=pinta(P[...,0],P[...,2],f);lz=np.clip(luz[M]*(1.5 if f<140 else 1.25),0,1)[:,None]*sm(d,.09,.30)*k*(P[...,1]<.02)if f<208 else np.clip(luz[M]*1.15,0,1)[:,None]*sm(d,.11,.36)
    op=1-sm(np.float32(f),150,212);RV=np.random.default_rng(8).normal(0,1,len(P))[:,None];ML=np.random.default_rng(9).normal(0,1,len(luz))[M][:,None];mel=np.clip(.83+.04*RV+.045*ML-.60*lz-.05*sm(d,.3,.6),.12,.95);rug=(.24+.18*op*(1-.8*(k if f<208 else 1)))*np.ones_like(mel);V=visto(P,f);poe_cabelo(P[V],mel[V],rug[V]);c_=sc.cycles;c_.max_bounces=5 if f<140 else 6;c_.transmission_bounces=4;c_.glossy_bounces=3
    e=(1.0 if f<72 else 1.15)*(1-sm(np.float32(f),140,150))+sm(np.float32(f),140,150)*(.7+.3*sm(np.float32(f),150,215));key.data.energy=30*e*(1.35 if f>=310 else 1);fr.data.energy=16*e;rd.data.energy=18*(.45+.55*e);re.data.energy=13*(.45+.55*e);key.data.color=tuple(mix((.90,.93,1),(1,.93,.86),e));EM.inputs[1].default_value=.10+.55*sm(np.float32(f),150,230)+.35*sm(np.float32(f),300,340)
    if 208<=f<310:                                          # brilho varre o cabelo duas vezes
        v=((f-208)/51)%1;key.location=(-1.1+2.2*v,-1.05,LZ);key.rotation_euler=(Vector((0,0,-.14))-key.location).to_track_quat('-Z','Y').to_euler();key.data.energy=36*np.sin(np.pi*v)**.6+8;key.data.color=(1,.86,.70)
    p=pos_pin(f);PIN.hide_render=False
    if p is None:PIN.location=(9,9,9);LP.location=(9,9,9);lp.energy=0
    else:
        x,z=p;y=float(np.interp(f,YF,YV));PIN.location=(x,y-.001,z);PIN.rotation_euler=(math.radians(30),math.radians(27),0);LP.location=(x-.035,y-.075,z+.035);lp.energy=.075 if f<140 else .20
# altura do cabelo sob o pincel, alisada no tempo
def tab():
    if os.path.exists('y.npy'):return np.load('y.npy')
    F=np.arange(84,205,3);o=[]
    for f in F:
        p=pos_pin(f) or pos_pin(f-1) or pos_pin(f+1);P=fios(bal=.10 if f<140 else .12,t=f/30*1.3)[0];n=(np.abs(P[...,0]-p[0])<.012)&(np.abs(P[...,2]-p[1])<.012);o.append(np.percentile(P[...,1][n],3) if n.sum()>20 else np.nan)
    o=np.array(o);i=np.isnan(o);o[i]=np.interp(F[i],F[~i],o[~i]);from scipy.ndimage import gaussian_filter1d as g;t=np.stack([F,g(o,1.6)]);np.save('y.npy',t);return t
YF,YV=tab();SO=os.environ.get('SO')            # SO=pincel: só o pincel, fundo transparente | SO=cabelo: tudo menos o pincel
if SO=='pincel':
    sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    for o in sc.objects:
        if o.type in('MESH','CURVE','CURVES') and o.parent!=PIN:o.hide_render=True
    poe_cabelo=lambda *a,**k:None
elif SO in('frente','fundo'):                   # camadas: mulher+cabelo (transparente) e cenário
    for o in PIN.children:o.hide_render=True
    FD=[o for o in sc.objects if o.name.split('.')[0] in('t','ni','pa')]
    if SO=='frente':
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
        for o in FD:o.visible_camera=False
    else:
        for o in sc.objects:
            if o.type=='MESH' and o not in FD:o.visible_camera=False;o.visible_glossy=False
        poe_cabelo=lambda *a,**k:None
elif SO=='cabelo':
    for o in PIN.children:o.hide_render=True
os.makedirs(OUT,exist_ok=True)
for f in FR:
    a=f'{OUT}/{f:04d}.png'
    if os.path.exists(a):continue
    t0=time.time();monta(f);sc.render.filepath=os.path.abspath(a);bpy.ops.render.render(write_still=True);print('tempo',f,'%.1f'%(time.time()-t0),flush=True)
