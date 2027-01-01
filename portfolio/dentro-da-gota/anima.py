# anima.py mundo escala amostras passo desloc pasta [quadros separados por virgula]
# tempo 0 = 0,19 s da gravacao. Chegada na sala = 2,71 s (batida grave de 2,90 s)
import sys,os,math,numpy as np
W_,ESC_,AM_,PASSO,DES,DIR=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
SO=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else None
os.environ['PERTO']='1';FPS=30;T1=2.71;NF=150
PX_='f_luz.png' if W_=='carro' else 'f_folha.png'
src=open('gota.py').read();i=src.rindex('bpy.ops.render.render');src=src[:i]
src=src.replace("2.19,2.25,.0,3.6","2.19,2.25,.0,6.").replace("2.21,3.6","2.21,6.").replace("for i in range(44):\n        x=-1.62+i*.046","for i in range(-34,44):\n        x=-1.62+i*.046").replace("(-1.7,2.18,.07)","(-3.2,2.18,.07)").replace("(-1.7,2.18,.10)","(-3.2,2.18,.10)")
src=src.replace("bpy.context.object.data.materials.append(quente)","_m=emi('quente%d'%i,(1.,.80,.52),8.);bpy.context.object.data.materials.append(_m)")
src=src.replace("bpy.context.object.data.materials.append(bpy.data.materials['led'])","_n=len([1 for k_ in bpy.data.materials if k_.name.startswith('bulbo')]);bpy.context.object.data.materials.append(emi('bulbo%d'%_n,(1.,.66,.30),60))")
sys.argv=['gota.py',W_,'x.png',ESC_,AM_,PX_];exec(compile(src,'gota.py','exec'))
from mathutils import Matrix as Mx
r_=s.render;r_.fps=FPS;r_.use_persistent_data=True;r_.use_motion_blur=True;r_.motion_blur_shutter=.45;c.adaptive_threshold=.05;c.max_bounces=10;c.transmission_bounces=9;c.glossy_bounces=4;c.diffuse_bounces=2
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
def forca(m,v):
    for n in bpy.data.materials[m].node_tree.nodes:
        if n.type=='EMISSION':n.inputs[1].default_value=v
BAT=[.23,.62,1.04,1.46,1.88,2.29,2.71,3.13,3.55,3.97,4.38,4.80]
pul=lambda t,d=.16:max([math.exp(-(t-b)/d) for b in BAT if t>=b-.001] or [0])
def onda(mn,base,amp,larg,coord='OBJ'):      # luz que corre pelo desenho: forca = base+amp*gauss(dist-raio)
    t=bpy.data.materials[mn].node_tree;e=[n for n in t.nodes if n.type=='EMISSION'][0];tc=t.nodes.new('ShaderNodeTexCoord');d=t.nodes.new('ShaderNodeVectorMath');d.operation='DISTANCE';t.links.new(tc.outputs['Object'],d.inputs[0])
    def mm(op,a,b):
        n=t.nodes.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b)):
            if hasattr(x,'default_value'):t.links.new(x,n.inputs[i])
            else:n.inputs[i].default_value=x
        return n
    a=mm('SUBTRACT',d.outputs['Value'],-9.);b=mm('DIVIDE',a.outputs[0],larg);g=mm('POWER',b.outputs[0],2.);g=mm('MULTIPLY',g.outputs[0],-1.);g=mm('EXPONENT',g.outputs[0],0);g=mm('MULTIPLY',g.outputs[0],amp);g=mm('ADD',g.outputs[0],base);t.links.new(g.outputs[0],e.inputs[1]);return a.inputs[1],d.inputs[1]
cam_=s.camera;cam_.rotation_mode='QUATERNION';lq=None
def poe(loc,alvo,f,roll=0.):
    global lq
    cam_.location=loc;q=(V(alvo)-V(loc)).to_track_quat('-Z','Y')
    if roll:q=q@__import__('mathutils').Quaternion((0,0,1),roll)
    if lq and q.dot(lq)<0:q=-q
    lq=q.copy();cam_.rotation_quaternion=q;cam_.keyframe_insert('location',frame=f);cam_.keyframe_insert('rotation_quaternion',frame=f)
def herm(ks,t):       # curva suave pelos pontos (t,valores)
    from scipy.interpolate import PchipInterpolator as P
    T=[k[0] for k in ks];return [float(P(T,[k[1][j] for k in ks])(min(max(t,T[0]),T[-1]))) for j in range(len(ks[0][1]))]
if W_=='carro':
    hx,hc=onda('hex',1.5,5.5,1.5);hc.default_value=(0,2.,0)
    lx,lc=onda('led',6.5,26.,1.1);lc.default_value=(-7,0,2.2)
    topo=V((0,yb,zb+.1));gr=bpy.data.objects['graos']
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get();bv=[BVHTree.FromObject(o,dg) for o in(pn,pn2)]
    gs=[o for o in bpy.data.objects if o.name.startswith('g.') or o.name=='g'];rn=np.random.default_rng(9)
    cai=[o for o in gs if abs(o.location.x)<3.2 and 3.0<o.location.z<6.5 and max(o.dimensions)>.10];rn.shuffle(cai);cai=cai[:26];ini=[(o.location.copy(),rn.uniform(0,1.2),rn.uniform(.5,1.5)) for o in cai]
    CAM=[(0,(-2.3,-12.2,cz+1.0)),(.9,(-1.15,-10.1,cz+.35)),(1.7,(-.22,-7.4,cz+.04)),(2.25,(0,-4.4,cz+.02)),(2.55,(0,-2.0,cz+.02)),(2.8,(0,-.75,cz+.02)),(3.0,(0,-.5,cz))]
    ALV=[(0,(-.25,1,cz+1.75)),(.9,(-.05,1,cz+1.05)),(1.7,(0,1,cz+.32)),(2.25,(0,1,cz+.08)),(3.0,(0,1,cz))]
    def quadro(f):
        t=f/FPS;poe(herm(CAM,t),herm(ALV,t),f,.05*(1-ss(0,1.8,t)))
        st=.045*math.sin(t*9.)*math.exp(-t*.5)+.05*ss(.4,2.4,t)+.020*pul(t,.12);sw=.035*math.sin(t*4.2+.6)*math.exp(-t*.35)
        g.matrix_world=Mx.Translation(topo)@Mx.Rotation(sw,4,'Y')@Mx.Diagonal((1/math.sqrt(1+st),1/math.sqrt(1+st),1+st,1))@Mx.Translation(-topo);g.keyframe_insert('location',frame=f);g.keyframe_insert('rotation_euler',frame=f);g.keyframe_insert('scale',frame=f)
        gr.location=(.10*math.sin(t*.7),-.12*t,-.30*t);gr.keyframe_insert('location',frame=f)
        for o,(p,t0,v_) in zip(cai,ini):          # gotinhas que escorrem e param
            q=max(0,t-t0);z_=p.z-v_*.55*(q-.12*math.sin(q*7));r_ay=[b.ray_cast(V((p.x+.02*math.sin(z_*9),-6,z_)),V((0,1,0))) for b in bv];r_ay=[h for h in r_ay if h[0]]
            if r_ay:h=min(r_ay,key=lambda h:h[3]);n_=h[1] if h[1].y<0 else -h[1];o.location=h[0];o.rotation_euler=n_.to_track_quat('Z','Y').to_euler()
            o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    def luzes(f):
        t=f/FPS;k=[i for i,b in enumerate(BAT[:7:2]) if t>=b];t0=BAT[:7:2][k[-1]] if k else -.25
        hx.default_value=(t-t0)*13.;lx.default_value=((t+.12)%.84)*17.
        for i in range(-5,6):
            b=.06*abs(i+1);a=1 if t>.0 else 0;forca('quente%d'%i,6+20*math.exp(-abs(t-.23-b)/.14)+9*pul(t,.12))
        forca('anel',1.5+1.7*pul(t,.18))
if W_=='luz':
    pv=V((0,0,5.));E0=bpy.data.objects.new('eixo',None);s.collection.objects.link(E0);E0.location=pv;bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type in('MESH','LIGHT') and not o.parent and abs(o.location.x)<1e-3+.35 and (o.name in('pend','capa','cabo') or (o.type=='MESH' and o.name.startswith('Sphere') and abs(o.location.y)<.35 and abs(o.location.x)<.2 and o.location.z<2.1) or o.name=='p'):
            mw=o.matrix_world.copy();o.parent=E0;o.matrix_parent_inverse=E0.matrix_world.inverted();o.matrix_world=mw
    gr=bpy.data.objects['graos'];pl=sorted([o for o in bpy.data.objects if o.type=='LIGHT' and o.data.name.split('.')[0]=='q'],key=lambda o:o.name);pp=[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.name.split('.')[0]=='p'][0];E_=[o.data.energy for o in pl];ordem=[0,1,2,3,5,4,6];print('lamp',len(pl),[m.name for m in bpy.data.materials if m.name.startswith('bulbo')])
    AR=[(o,o.data.energy) for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='AREA']
    CAM=[(2.0,(0,-11.5,1.50)),(T1,(0,-6.5,1.44)),(3.2,(.10,-5.15,1.40)),(3.9,(.16,-4.62,1.38)),(4.6,(.12,-4.30,1.39)),(5.1,(.03,-3.75,1.42))]
    ALV=[(2.0,(0,0,1.45)),(T1,(0,0,1.40)),(3.9,(0,0,1.32)),(5.1,(0,0,1.43))]
    def quadro(f):
        t=f/FPS;poe(herm(CAM,t),herm(ALV,t),f);u=max(0,t-T1);E0.rotation_euler=(.018*math.sin(u*3.1)*math.exp(-u*.35),.030*math.sin(u*2.5+.5)*math.exp(-u*.30),0);E0.keyframe_insert('rotation_euler',frame=f)
        gr.location=(.05*math.sin(t*.8),-.03*t,.07*t);gr.keyframe_insert('location',frame=f)
    def luzes(f):
        t=f/FPS
        def ac(tl):u=t-tl;return 0. if u<0 else (1+1.6*math.exp(-u/.13))*ss(0,.05,u)
        a=.35+.65*ac(T1);forca('led',60*a);pp.data.energy=60*a
        for k,i in enumerate(ordem):b=ac(T1+.208*(k+1));forca('bulbo%d'%i,.15+60*b);pl[i].data.energy=E_[i]*(.03+.97*b)
        am=.30+.70*ss(T1-.05,T1+1.3,t)+1.1*(t>=T1-.02)*math.exp(-max(0,t-T1)/.28)
        for o,e in AR:o.data.energy=e*am
        forca('fita',2.4+2.2*ss(T1-.1,T1+.1,t)*math.exp(-max(0,t-T1)/.5)+.8*pul(t,.2)*(t>T1))
F0,F1=(0,84) if W_=="carro" else (62,NF)
for f in range(F0-1,F1+2):quadro(f)
os.makedirs(DIR,exist_ok=True)
import time
for f in (SO or range(F0+DES,F1,PASSO)):
    o=f'{DIR}/{f:04d}.png'
    if os.path.exists(o) and not SO:continue
    t_=time.time();luzes(f);s.frame_set(f);r_.filepath=o;bpy.ops.render.render(write_still=True);print('QUADRO',f,round(time.time()-t_,1),flush=True)
