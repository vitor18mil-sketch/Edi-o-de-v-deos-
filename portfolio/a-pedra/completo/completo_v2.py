# "A pedra", teste: 160 quadros, 24 fps, 90 bpm (batida = 16 quadros). Uso: cena.py saida escala amostras quadros...
import bpy,sys,math,random,mathutils as M
V=M.Vector;B='/tmp/claude-0/s/699197924864/scratchpad/pd/';out,esc,am=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);FR=[]
for v in sys.argv[4:]:
    p=[int(z) for z in v.split('-')];FR+=range(p[0],p[1]+1,p[2] if len(p)>2 else 1) if len(p)>1 else [p[0]]
import os as _o
FR=[f for f in FR if not _o.path.exists(f'{B}{out}/{f:04d}.png') and not _o.path.exists(f'{B}{out}/{f:04d}.jp2')]
cl=lambda x:max(0.,min(1.,x));L=lambda f,a,b:cl((f-a)/(b-a));ease=lambda x:x*x*x*(x*(6*x-15)+10);eo=lambda x:1-(1-x)**3;ei=lambda x:x**3
mx=lambda a,b,k:a+(b-a)*k
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=B+'a/moon_rock_02_1k/moon_rock_02.gltf');P=[o for o in s.objects if o.type=='MESH'][0]
img=lambda n,cor=False:(lambda i:(setattr(i.colorspace_settings,'name','sRGB' if cor else 'Non-Color'),i)[1])(bpy.data.images.load(B+'a/'+n+'.jpg'))
def material(n,desloca,tile=None,molhado=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.displacement_method='BOTH' if desloca else 'BUMP';N=m.node_tree.nodes;K=m.node_tree.links;b=N['Principled BSDF'];co=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping')
    K.new(co.outputs['UV'],mp.inputs[0])
    if tile:mp.inputs['Scale'].default_value=(tile,tile,1);mp.inputs['Rotation'].default_value=(0,0,.9);mp.inputs['Location'].default_value=(.34,.12,0)
    def T(k,c=False):t=N.new('ShaderNodeTexImage');t.image=img(n+'_'+k,c);K.new(mp.outputs[0],t.inputs[0]);return t
    d=T('Diffuse',True);r=T('Rough');no=T('nor_gl');nm=N.new('ShaderNodeNormalMap');K.new(no.outputs[0],nm.inputs['Color']);K.new(nm.outputs[0],b.inputs['Normal']);h=T('Displacement');dp=N.new('ShaderNodeDisplacement');K.new(h.outputs[0],dp.inputs['Height']);dp.inputs['Scale'].default_value=desloca;dp.inputs['Midlevel'].default_value=.5;K.new(dp.outputs[0],N['Material Output'].inputs['Displacement'])
    return m,N,K,b,d,r,nm
mp_,N,K,b,d,r,nm=material('moon_rock_02',.004);nm.inputs['Strength'].default_value=1.35
cu=N.new('ShaderNodeRGBCurve');K.new(d.outputs[0],cu.inputs['Color']);c=cu.mapping.curves[3];c.points[0].location=(.10,0);c.points[1].location=(.62,.62);cu.mapping.update();hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.55;K.new(cu.outputs[0],hs.inputs['Color'])
# grao fino, para a pedra continuar pedra bem de perto
tc=N.new('ShaderNodeTexCoord');nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=520;nz.inputs['Detail'].default_value=8;nz.inputs['Roughness'].default_value=.72;K.new(tc.outputs['Object'],nz.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.42;bp.inputs['Distance'].default_value=.0011;K.new(nz.outputs[0],bp.inputs['Height']);K.new(nm.outputs[0],bp.inputs['Normal']);K.new(bp.outputs[0],b.inputs['Normal'])
mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=.62;mr.inputs['To Max'].default_value=1.25;K.new(nz.outputs[0],mr.inputs[0]);mm=N.new('ShaderNodeMix');mm.data_type='RGBA';mm.blend_type='MULTIPLY';mm.inputs[0].default_value=1;K.new(hs.outputs[0],mm.inputs[6]);K.new(mr.outputs[0],mm.inputs[7]);K.new(mm.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.86
DT=_o.environ.get('DET','rock_face')
def caixa(k,esc,c=False):
    t=N.new('ShaderNodeTexImage');t.image=img(DT+'_'+k,c);t.projection='BOX';t.projection_blend=.35;mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,)*3;K.new(tc.outputs['Object'],mp.inputs[0]);K.new(mp.outputs[0],t.inputs[0]);return t
cd_=caixa('Diffuse',4.2,True);bw=N.new('ShaderNodeRGBToBW');K.new(cd_.outputs[0],bw.inputs[0]);m9=N.new('ShaderNodeMapRange');m9.inputs['From Min'].default_value=.05;m9.inputs['From Max'].default_value=.45;m9.inputs['To Min'].default_value=.45;m9.inputs['To Max'].default_value=1.45;K.new(bw.outputs[0],m9.inputs[0]);m8=N.new('ShaderNodeMix');m8.data_type='RGBA';m8.blend_type='MULTIPLY';m8.inputs[0].default_value=.8;K.new(mm.outputs[2],m8.inputs[6]);K.new(m9.outputs[0],m8.inputs[7]);K.new(m8.outputs[2],b.inputs['Base Color'])
h1=caixa('Displacement',4.2);h2=caixa('Displacement',13.);b1=N.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.9;b1.inputs['Distance'].default_value=.006;K.new(h1.outputs[0],b1.inputs['Height']);K.new(nm.outputs[0],b1.inputs['Normal']);b2=N.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.8;b2.inputs['Distance'].default_value=.002;K.new(h2.outputs[0],b2.inputs['Height']);K.new(b1.outputs[0],b2.inputs['Normal']);K.new(b2.outputs[0],bp.inputs['Normal'])
# detalhe macro (so na abertura): foto de pedra em escala menor na cor e no relevo, no lugar do ruido fino
_dt=DT;DT=_o.environ.get('MAC','rock_08');A3,B3=dict(rock_08=(.076,.376),rock_boulder_dry=(.134,.598))[DT];h3=caixa('Displacement',float(_o.environ.get('ESM','9')));c3=caixa('Diffuse',float(_o.environ.get('ESM','9')),True);DT=_dt;b3=N.new('ShaderNodeBump');b3.inputs['Strength'].default_value=1;b3.inputs['Distance'].default_value=.0001;K.new(h3.outputs[0],b3.inputs['Height']);K.new(b2.outputs[0],b3.inputs['Normal']);K.new(b3.outputs[0],bp.inputs['Normal']);w3=N.new('ShaderNodeRGBToBW');K.new(c3.outputs[0],w3.inputs[0]);r3=N.new('ShaderNodeMapRange');r3.inputs['From Min'].default_value=A3;r3.inputs['From Max'].default_value=B3;r3.inputs['To Min'].default_value=.38;r3.inputs['To Max'].default_value=1.55;K.new(w3.outputs[0],r3.inputs[0]);x3=N.new('ShaderNodeMix');x3.data_type='RGBA';x3.blend_type='MULTIPLY';x3.inputs[0].default_value=0;K.new(m8.outputs[2],x3.inputs[6]);K.new(r3.outputs[0],x3.inputs[7]);K.new(x3.outputs[2],b.inputs['Base Color'])
RUIDO_B,RUIDO_C,MACRO,RELEVO,FUNDO=bp,mm,x3,b2,nm;PN_,PK_=N,K
def pele(f):
    m=f<64;RUIDO_B.inputs['Strength'].default_value=(.06 if m else .42);RUIDO_C.inputs[0].default_value=(.12 if m else 1.);MACRO.inputs[0].default_value=(.75 if m else 0.);b3.inputs['Distance'].default_value=(.0024 if m else .00001);RELEVO.inputs['Distance'].default_value=(.0010 if m else .002);b1.inputs['Distance'].default_value=(.0022 if m else .006);FUNDO.inputs['Strength'].default_value=(.75 if m else 1.35);MACRO.inputs[0].default_value=(.9 if m else 0.)
P.data.materials.clear();P.data.materials.append(mp_);
import bmesh
if P.data.has_custom_normals:
    bpy.context.view_layer.objects.active=P;P.select_set(True);bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(P.data);n0=len(bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);print('solda',n0,len(bm.verts),'bordas abertas',sum(e.is_boundary for e in bm.edges),file=sys.stderr);bm.to_mesh(P.data);bm.free()
sb=P.modifiers.new('s','SUBSURF');sb.levels=0;sb.render_levels=4
for q in P.data.polygons:q.use_smooth=True
pt=[P.matrix_world@V(c) for c in P.bound_box];ce=V([(min(p[i] for p in pt)+max(p[i] for p in pt))/2 for i in range(3)]);P.location-=V((ce.x,ce.y,min(p.z for p in pt)+.004));P.rotation_mode='XYZ';P.rotation_euler.z+=math.radians(float(__import__('os').environ.get('GIRO','20')));ALT=max(p.z for p in pt)-min(p.z for p in pt)
bpy.ops.mesh.primitive_plane_add(size=9);G=bpy.context.object;ga,N,K,b,d,r,nm=material('asphalt_02',.0045,5.2);
gm=N.new('ShaderNodeGamma');gm.inputs[1].default_value=1.7;K.new(d.outputs[0],gm.inputs[0]);K.new(gm.outputs[0],b.inputs['Base Color'])
tc=N.new('ShaderNodeTexCoord');nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=5;K.new(tc.outputs['Object'],nz.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.42;mr.inputs['From Max'].default_value=.60;mr.inputs['To Min'].default_value=.10;mr.inputs['To Max'].default_value=.55;K.new(nz.outputs[0],mr.inputs[0]);K.new(mr.outputs[0],b.inputs['Roughness']);m2=N.new('ShaderNodeMapRange');m2.inputs['From Min'].default_value=.42;m2.inputs['From Max'].default_value=.60;m2.inputs['To Min'].default_value=.16;m2.inputs['To Max'].default_value=1.1;K.new(nz.outputs[0],m2.inputs[0]);K.new(m2.outputs[0],nm.inputs['Strength']);b.inputs['Specular IOR Level'].default_value=.6
G.data.materials.append(ga);
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.0016,.0022,.0036,1)
def luz(e,sx,sy,co):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.color=co;o=bpy.data.objects.new('l',l);s.collection.objects.link(o);return o
def poe(o,p,alvo):o.location=V(p);o.rotation_euler=(V(alvo)-V(p)).to_track_quat('-Z','Y').to_euler()
KEY=luz(1,.16,.16,(1,.80,.58));RIM=luz(1,.10,.7,(.62,.78,1));TOP=luz(1,.5,.5,(.85,.9,1))
def palavra(t,fonte,tam,y,z,x=0):
    c=bpy.data.curves.new(t,'FONT');c.body=t;c.font=bpy.data.fonts.load(fonte);c.size=tam;c.align_x='CENTER';c.extrude=.004 if 'mont' in fonte else 0;o=bpy.data.objects.new(t,c);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);m=bpy.data.materials.new(t);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.002,.002,.002,1);b.inputs['Specular IOR Level'].default_value=.1;b.inputs['Emission Color'].default_value=(1,.965,.92,1);b.inputs['Emission Strength'].default_value=0;c.materials.append(m);return o,b
import os
MF,PF=os.environ['MONT'],os.environ['PLAY']
W1,E1=palavra('Isso é uma',PF,.062,.24,.374,-.062);W2,E2=palavra('pedra.',MF,.150,.24,.240)
bpy.ops.mesh.primitive_plane_add(size=1);HZ=bpy.context.object;HZ.scale=(7,5,1);HZ.rotation_euler=(math.pi/2,0,0);HZ.location=(0,3.2,1.2);HZ.visible_shadow=False;hm=bpy.data.materials.new('nevoa');hm.use_nodes=True;N=hm.node_tree.nodes;K=hm.node_tree.links;N.remove(N['Principled BSDF']);em=N.new('ShaderNodeEmission');K.new(em.outputs[0],N['Material Output'].inputs[0]);tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(-.5,-.5,0);gr=N.new('ShaderNodeTexGradient');gr.gradient_type='SPHERICAL';mp.vector_type='POINT';K.new(tc.outputs['UV'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1,1,1);sc=N.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=2.9;K.new(mp.outputs[0],sc.inputs[0]);K.new(sc.outputs[0],gr.inputs[0]);pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.2;K.new(gr.outputs[1],pw.inputs[0]);nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=4;K.new(tc.outputs['UV'],nz.inputs['Vector']);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';K.new(pw.outputs[0],mu.inputs[0]);K.new(nz.outputs[0],mu.inputs[1]);FO=N.new('ShaderNodeMath');FO.operation='MULTIPLY';K.new(mu.outputs[0],FO.inputs[0]);K.new(FO.outputs[0],em.inputs[1]);HZ.data.materials.append(hm)
def nevoa(forca,cor,x,z):FO.inputs[1].default_value=forca;em.inputs[0].default_value=(*cor,1);HZ.location=(x,3.2,z)
# poeira de verdade na luz: graos minusculos, com foco e borrao da camera
random.seed(4);PO=[(random.gauss(.04,.17),random.uniform(-.95,.18),random.uniform(.0,.40),random.uniform(.00018,.00055),random.uniform(0,6.28),random.uniform(.3,1)) for _ in range(380)];PO=[q for q in PO if not(abs(q[0])<.19 and -.30<q[1]<.19 and q[2]<.27)]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);IC=bpy.context.object;vs=[v.co.copy() for v in IC.data.vertices];fs=[tuple(p.vertices) for p in IC.data.polygons];bpy.data.objects.remove(IC);me=bpy.data.meshes.new('po');me.from_pydata([v*0 for _ in PO for v in vs],[],[tuple(i+k*len(vs) for i in q) for k in range(len(PO)) for q in fs]);DU=bpy.data.objects.new('po',me);s.collection.objects.link(DU);dm=bpy.data.materials.new('po');dm.use_nodes=True;dm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.9,.86,.8,1);me.materials.append(dm)
def poeira(f):
    t=f/24;a=[]
    for x,y,z,r,h,v in PO:
        p=V((x+.018*math.sin(t*.7*v+h)+.012*t*v,y+.015*math.cos(t*.5*v+h),z+.012*math.sin(t*.9*v+2*h)-.006*t))
        for q in vs:a+=list(p+q*r)
    me.vertices.foreach_set('co',a);me.update()
cd=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',cd);s.collection.objects.link(C);s.camera=C;cd.clip_start=.002;cd.dof.use_dof=True;cd.dof.aperture_blades=8;cd.sensor_fit='VERTICAL';cd.sensor_height=24
T=bpy.data.objects.new('foco',None);s.collection.objects.link(T);cd.dof.focus_object=T
pul=lambda f,bs,q=5.,at=1.6:sum(math.exp(-(f-b-at)/q)*(1. if f>=b+at else 0)+(max(0,(f-b)/at) if b<=f<b+at else 0) for b in bs)
pul=lambda f,bs,q=5.,at=1.6:sum(math.exp(-(f-b-at)/q)*(1. if f>=b+at else 0)+(max(0,(f-b)/at) if b<=f<b+at else 0) for b in bs)
def visivel(o,v):
    o.hide_render=not v
    for c in o.children:visivel(c,v)
def giro(f,a,b):
    """angulo do que esta em cena entre a e b: chega girando, freia com leve sobra, recua um pouco e sai"""
    e=0
    if a>192-1:
        t=(f-a)/11.;e=-78*(1-(1-(1-min(1,t))**3)) if t<1 else 0;e+=5.5*math.exp(-max(0,f-a-9)/5.)*math.sin(max(0,f-a-9)*.55)
    v=(f-(a+b)/2)*.16
    t=(f-(b-9))/9.
    if t>0:v+=-7*math.sin(min(1,t*2.2)*math.pi)*(1 if t<.4545 else 0)+80*max(0,(t-.35)/.65)**2.6
    return math.radians(e+v)
def cam(f):
    k=.55*eo(L(f,90,214))+.45*(f-96)/352
    return V((mx(-.19,.03,k),mx(-1.27,-1.12,k),mx(.105,.130,k))),V((0,.05,mx(.232,.240,k)))
def monta(f):
    ROXA.data.energy=0;FRENTE.data.energy=0
    pele(f)
    s.render.use_motion_blur=any(q-6<=f<=q+7 for q in(192,232,256,296,320,360,384))   # borrao so no giro
    for w in(W1,W2,FIM[0],FIM[2],FM_):w.hide_render=True
    for l in LET:l[0].hide_render=l[2].hide_render=True
    for o in(LG,A1,A2):o.hide_render=True
    k_=next((i for i in range(6) if TR[i]<=f<TR[i+1]),None)
    visivel(PR,k_ is None)
    for i,(e,_) in enumerate(OJ):visivel(e,i==k_)
    PR.rotation_euler=(0,0,0);PR.scale=(1,)*3;esc=0
    TINT=(1,.58,.30)
    if f<64:
        k=ease(L(f,-8,72));ang=mx(-.10,.18,k);p=V((math.sin(ang)*.30,-math.cos(ang)*.30,mx(.150,.188,k)));al=V((mx(-.015,.02,k),0,mx(.177,.178,k)));cd.lens=62;nevoa(0,(1,1,1),0,0)
        g=mx(.26,.92,ease(L(f,-34,56)));poe(KEY,(math.cos(g*1.35+.5)*-.62,math.sin(1.9-g*1.9)*.62,.22+.30*max(0,g)),(0,0,.13));pu=pul(f,(0,16,32,48),6)
        KEY.data.energy=mx(26,8,ease(L(f,10,54)))*(.75+.8*pu);poe(RIM,(.45,.42,.30),(0,0,.15));RIM.data.energy=2.2*(1+.5*pu)*(1+1.6*ease(L(f,26,50)));TOP.data.energy=0;poe(TOP,(0,0,1),(0,0,0))
    elif f<96:
        k=ease(L(f,56,96));q0,q1=cam(96);p=V((-.07,-1.06,.034)).lerp(q0,k);al=V((0,.02,.150)).lerp(q1,k);cd.lens=mx(38,36,k);PR.scale=(ESP,)*3;PR.rotation_euler=(0,0,(f-144)*math.radians(.16));a=eo(L(f,63,68))*(.72+.22*pul(f,(64,80),8))*(1-.80*ease(L(f,86,96)));h=ease(L(f,80,95))
        nevoa(1.0*a,tuple(mx(u,v,h) for u,v in zip((1,.58,.30),(.40,.52,1))),.10,.30);poe(KEY,(.40,.62,.40),(0,-.02,.13));KEY.data.energy=12*a;poe(RIM,(-.62,.42,.30),(0,0,.12));RIM.data.energy=10*a;TOP.data.energy=0;poe(TOP,(0,0,1),(0,0,0))
    else:
        p,al=cam(f);cd.lens=36
        for q,g_ in((128,1.),(384,.8)):
            d=g_*math.exp(-(f-q-1)/4.) if f>=q+1 else 0;al+=V((.0045*d*math.sin(f*2.3),0,.0060*d*math.cos(f*2.9)))
        PR.scale=(ESP,)*3
        a=eo(L(f,95.5,101))*(.62+.38*eo(L(f,127.5,130)))*(1+.10*pul(f,(128,144,176,208,240,272,304,336,368),5))
        # a luz faz a troca: cai antes do golpe, volta cheia nele
        for q in TR:
            if q-7<=f<q:a*=1-.90*ease(L(f,q-7,q-1))
            elif q<=f<q+9:a*=(.22+.78*eo(L(f,q-.8,q+4)))*(1+.22*math.exp(-abs(f-q-3)/3.)*(f>=q+1))
        if f>=456:a*=1-.22*ease(L(f,456,462))+.22*ease(L(f,463,468))
        nevoa(.16*a,(.50,.62,1),-.25,.62);poe(KEY,(.70,-.16,.46),(0,0,.12));KEY.data.energy=13*a;poe(RIM,(-.60,.34,.34),(0,0,.12));RIM.data.energy=13*a;poe(TOP,(0,.25,.95),(0,0,.1));TOP.data.energy=2.4*a
        poe(FRENTE,(-.12,-1.25,.62),(0,0,.14));FRENTE.data.energy=(4.2 if k_ is not None else 1.6)*a
        if f>=464:
            rx=eo(L(f,463,470));poe(ROXA,(-.10,.36,.52),(0,-.06,.14));ROXA.data.energy=9*rx
        fl=lambda t:0 if f<t else (1.3 if f<t+1 else .7 if f<t+2 else 1.12 if f<t+4 else 1.)
        def acende(o,e,t,fim,g_=2.6):
            v=fl(t)*(1-ease(L(f,fim-5,fim-1)))
            if f>=t and v>.02:o.hide_render=False;e.inputs['Emission Strength'].default_value=g_*v
        if k_ is None and f<192:
            PR.rotation_euler=(0,0,giro(f,96,192) if f>=176 else (f-144)*math.radians(.16));acende(W1,E1,112,190);acende(W2,E2,128,190)
        elif k_ is not None:
            e,_=OJ[k_];ax=giro(f,TR[k_],TR[k_+1]);e.rotation_euler=(math.radians(3.2)*math.exp(-(f-TR[k_])/6.)*math.sin((f-TR[k_])*.6) if k_==5 else 0,0,ax);l=LET[k_];acende(l[0],l[1],TR[k_],TR[k_+1]-1);acende(l[2],l[3],TR[k_]+(1 if k_==5 else 3 if TR[k_+1]-TR[k_]<30 else 5),TR[k_+1]-1)
            if k_==2:
                for n,v in(('minute_hand',9.),('second_hand',22.),('houd_hand',.75)):
                    if n in PONT:o,m0=PONT[n];o.matrix_basis=m0@M.Matrix.Rotation(math.radians(v*(f-256)*SENT),4,EIXO[n])
        else:
            PR.rotation_euler=(0,0,giro(f,384,900)+math.radians(186*.16));acende(FIM[0],FIM[1],388,456);acende(FM_,FE_,392,456);acende(FIM[2],FIM[3],400,457)
            if f>=464:LG.hide_render=False;le.inputs[1].default_value=2.6*fl(464)
            acende(A1,AE1,472,999,2.0);acende(A2,AE2,480,999)
    C.location=p;C.rotation_euler=(al-p).to_track_quat('-Z','Y').to_euler()
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=esc;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
cd.dof.use_dof=False;s.cycles.adaptive_threshold=.02;s.cycles.denoising_prefilter='ACCURATE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
for im in bpy.data.images:im.use_half_precision=False
DU.hide_render=True
def raiz(n):
    o=bpy.data.objects.new(n,None);s.collection.objects.link(o);return o
PR=raiz('pedra');P.parent=PR;ESP=1.13                                    # pedra um pouco maior no plano de frente (nao encolhe no corte)
def objeto(n,alto,ang):
    a0=set(s.objects);bpy.ops.import_scene.gltf(filepath=B+f'a/{n}_2k/{n}.gltf');NO=[o for o in s.objects if o not in a0];rz=raiz(n+'_i');ex=raiz(n);rz.parent=ex
    for o in NO:
        if o.parent is None:o.parent=rz
    bpy.context.view_layer.update();ME=[o for o in NO if o.type=='MESH']
    for o in ME:
        if n=='rubber_duck_toy':                                          # solda as emendas (o glTF separa os vertices) antes de suavizar
            import bmesh
            me_=o.data
            if me_.has_custom_normals:
                bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.mesh.customdata_custom_splitnormals_clear()
            bm_=bmesh.new();bm_.from_mesh(me_);n0=len(bm_.verts);d_=max(o.dimensions)/max(o.scale)*1e-4;bmesh.ops.remove_doubles(bm_,verts=bm_.verts,dist=d_);bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces)
            for f_ in bm_.faces:f_.smooth=True
            for e_ in bm_.edges:e_.smooth=True
            print('SOLDA',o.name,n0,len(bm_.verts),'abertas',sum(e_.is_boundary for e_ in bm_.edges),file=sys.stderr);bm_.to_mesh(me_);bm_.free();me_.update();o.modifiers.new('s','SUBSURF').render_levels=3
        for m in o.data.materials:
            if m.name.endswith('_Glass'):
                T_=m.node_tree;t0=T_.nodes.new('ShaderNodeBsdfTransparent');g0=T_.nodes.new('ShaderNodeBsdfGlossy');g0.inputs['Roughness'].default_value=.05;x0=T_.nodes.new('ShaderNodeMixShader');x0.inputs[0].default_value=.05;T_.links.new(t0.outputs[0],x0.inputs[1]);T_.links.new(g0.outputs[0],x0.inputs[2]);T_.links.new(x0.outputs[0],[q for q in T_.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
    q=[o.matrix_world@V(c) for o in ME for c in o.bound_box];mi=V([min(p[i] for p in q) for i in range(3)]);ma=V([max(p[i] for p in q) for i in range(3)]);k=alto/(ma.z-mi.z);rz.scale=(k,)*3;an=math.radians(ang);rz.rotation_euler=(0,0,an);c=V(((mi.x+ma.x)/2,(mi.y+ma.y)/2,mi.z))*k;c.rotate(M.Euler((0,0,an)));rz.location=-c
    return ex,NO
TR=(192,232,256,296,320,360,384)
LI=[('marble_bust_01',.292,22,'sua','arte.'),('dirty_football',.300,0,'seu','time.'),('alarm_clock_01',.308,16,'seu','tempo.'),('treasure_chest',.215,16,'sua','história.'),('Ukulele_01',.293,8,'sua','música.'),('rubber_duck_toy',.288,-30,'sua','ideia maluca.')]
OJ=[objeto(*l[:3]) for l in LI]
FRENTE=luz(0,.7,.5,(.86,.90,1));ROXA=luz(0,.40,.10,(.36,.13,1))
SENT=float(_o.environ.get('SENT','-1'))
PONT={o.name.split('.')[0]:(o,o.matrix_basis.copy()) for o in OJ[2][1] if 'hand' in o.name}
EIXO={n:'XYZ'[min(range(3),key=lambda i:o.dimensions[i]/max(1e-9,abs(o.scale[i])))] for n,(o,_) in PONT.items()};print('EIXO',EIXO,{n:[round(x,4) for x in o.dimensions] for n,(o,_) in PONT.items()},{n:[round(x,3) for x in o.location] for n,(o,_) in PONT.items()},file=sys.stderr)
# letras: mesma posicao sempre; a palavra encosta atras do objeto
YL=.24;za=lambda zb,tb:zb+.74*tb+.030
W2.location.z=.252;W1.location.z=za(.252,.150)
LET=[]
def par(a,b,tb,zb,ta=.062):
    o1,e1=palavra(a,PF,ta,YL,za(zb,tb));o2,e2=palavra(b,MF,tb,YL,zb)
    for o in(o1,o2):o.data.align_x='LEFT';o.location.x=-.215
    return o1,e1,o2,e2
W1.data.align_x=W2.data.align_x='LEFT';W1.location.x=W2.location.x=-.215
for n,(a,b) in enumerate([l[3:5] for l in LI]):LET.append(par(a,b,(.135,.135,.135,.112,.130,.080)[n],(.325,.325,.325,.243,.325,.319)[n]))
FIM=par('Imagina o que','com o que é seu.',.0622,.251);FM_,FE_=palavra('dá pra fazer',PF,.062,YL,.334);FM_.data.align_x='LEFT';FM_.location.x=-.215;FIM[0].location.z=.397
# assinatura dentro da cena: a logo oficial acende atras da pedra, como as frases
LW=.43;LH=LW*210/1731
bpy.ops.mesh.primitive_plane_add(size=1);LG=bpy.context.object;LG.scale=(LW,LH,1);LG.rotation_euler=(math.pi/2,0,0);LG.location=(0,YL,.402+LH/2)
lm=bpy.data.materials.new('logo');lm.use_nodes=True;ln=lm.node_tree.nodes;lk=lm.node_tree.links;[ln.remove(n) for n in list(ln) if n.type!='OUTPUT_MATERIAL'];lo=ln[0]
li=ln.new('ShaderNodeTexImage');li.image=bpy.data.images.load(B+'a/logo.png');li.interpolation='Cubic';li.extension='CLIP';le=ln.new('ShaderNodeEmission');lt=ln.new('ShaderNodeBsdfTransparent');lx=ln.new('ShaderNodeMixShader')
lk.new(li.outputs['Color'],le.inputs[0]);lk.new(li.outputs['Alpha'],lx.inputs[0]);lk.new(lt.outputs[0],lx.inputs[1]);lk.new(le.outputs[0],lx.inputs[2]);lk.new(lx.outputs[0],lo.inputs[0]);LG.data.materials.append(lm)
A1,AE1=palavra('@vitorantonio.edita',MF,.0450,YL,.335);A2,AE2=palavra('Orçamento na DM',MF,.0580,YL,.2450)
for o in(A1,A2):o.data.align_x='LEFT';o.location.x=-.215
A1.data.space_character=1.06
if _o.environ.get('CORTE'):
    q=[float(z) for z in _o.environ['CORTE'].split(',')];r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=q
import time
r.use_persistent_data=_o.environ.get("PERS")=="1"
if _o.environ.get("MEDIO")=="1":s.cycles.adaptive_threshold=.028;s.cycles.max_bounces=4
if _o.environ.get("RAPIDO")=="1":s.cycles.denoising_prefilter="FAST";s.cycles.adaptive_threshold=.06;s.cycles.max_bounces=3
LTR=_o.environ.get('SOLOGO')
for o in s.objects:
    if o.type=='FONT' or o is LG:o.visible_camera=bool(LTR)               # na cena principal a letra so ilumina e reflete
if LTR:
    r.film_transparent=True;s.view_settings.view_transform='Standard';s.view_settings.look='None';s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=0;r.image_settings.color_mode='RGBA'
    for o in s.objects:
        if o.type=='MESH' and o is not LG:o.is_holdout=True
    G.is_holdout=False
    w.node_tree.nodes['Background'].inputs[1].default_value=0
for f in FR:
    t=time.time();monta(f)
    if LTR:
        for o in s.objects:
            if o.type=='LIGHT' or o in(HZ,G):o.hide_render=True
            if o.type=='FONT' and not o.hide_render:
                b_=o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs;b_['Emission Strength'].default_value/=2.6 if o is not A1 else 2.0;b_['Emission Color'].default_value=(1,.965,.925,1);b_['Base Color'].default_value=(0,0,0,1);b_['Specular IOR Level'].default_value=0
        le.inputs[1].default_value/=2.6
        if all(o.hide_render for o in s.objects if o.type=='FONT' or o is LG):continue
    from bpy_extras.object_utils import world_to_camera_view as _w
    bpy.context.view_layer.update();_a=_w(s,C,V((-.215,YL,.258)));_b=_w(s,C,V((.215,YL,.258)));print('POS',f,_a.x*1080,(1-_a.y)*1920,_b.x*1080,file=sys.stderr);r.filepath=f'{B}{out}/{f:04d}.png';bpy.ops.render.render(write_still=True)
    if _o.environ.get('JP2'):
        import cv2
        p_=r.filepath;z_=cv2.imread(p_,-1)[...,:3];q_=p_[:-4]+'_.jp2';ok=cv2.imwrite(q_,z_,[cv2.IMWRITE_JPEG2000_COMPRESSION_X1000,110])
        if ok:_o.replace(q_,p_[:-4]+'.jp2');_o.remove(p_)
    print('Q',f,'%.1fs'%(time.time()-t),file=sys.stderr,flush=True)
