# "A pedra", teste: 160 quadros, 24 fps, 90 bpm (batida = 16 quadros). Uso: cena.py saida escala amostras quadros...
import bpy,sys,math,random,mathutils as M
V=M.Vector;B='/tmp/claude-0/s/699197924864/scratchpad/pd/';out,esc,am=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);FR=[]
for v in sys.argv[4:]:
    p=[int(z) for z in v.split('-')];FR+=range(p[0],p[1]+1,p[2] if len(p)>2 else 1) if len(p)>1 else [p[0]]
import os as _o
FR=[f for f in FR if not _o.path.exists(f'{B}{out}/{f:04d}.png')]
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
def monta(f):
    for e in(E1,E2):e.inputs['Emission Strength'].default_value=0
    W1.hide_render=f<112;W2.hide_render=f<128
    if f<64:                                                             # parece um planeta: a luz nasce atras e cada tambor (0,16,32,48) acende mais
        k=ease(L(f,-8,72));ang=mx(-.10,.18,k);p=V((math.sin(ang)*.30,-math.cos(ang)*.30,mx(.150,.188,k)));al=V((mx(-.015,.02,k),0,mx(.177,.178,k)));cd.lens=62;cd.dof.aperture_fstop=13;kf=ease(L(f,22,52));fo=V((0,mx(.0,-.095,kf),mx(.19,.15,kf)));nevoa(0,(1,1,1),0,0)
        g=mx(.17,.90,ease(L(f,-22,66)));poe(KEY,(math.cos(g*1.35+.5)*-.62,math.sin(1.9-g*1.9)*.62,.22+.30*max(0,g)),(0,0,.13));pu=pul(f,(0,16,32,48),6)
        KEY.data.energy=mx(11,5.6,L(f,20,50))*(.75+1.0*pu);poe(RIM,(.45,.42,.30),(0,0,.15));RIM.data.energy=1.2*eo(L(f,0,16))*(1+.5*pu);TOP.data.energy=0;poe(TOP,(0,0,1),(0,0,0))
    elif f<96:                                                           # o grave: silhueta contra a luz
        k=eo(L(f,60,112));p=V((mx(-.10,.05,k),mx(-.96,-1.06,k),mx(.030,.058,k)));al=V((0,0,mx(.115,.135,k)));cd.lens=38;cd.dof.aperture_fstop=2.8;fo=V((0,-.08,.1));a=eo(L(f,63,68))*(.72+.22*pul(f,(64,80),8))*(1-.85*ease(L(f,88,96)))
        nevoa(1.25*a,(1,.58,.30),.10,.30);poe(KEY,(.40,.62,.40),(0,-.02,.13));KEY.data.energy=17*a;poe(RIM,(-.62,.42,.30),(0,0,.12));RIM.data.energy=9*a;TOP.data.energy=0;poe(TOP,(0,0,1),(0,0,0))
    else:                                                                # e so uma pedra: luz cheia, frase acesa atras dela
        k=eo(L(f,90,214));p=V((mx(-.19,-.02,k),mx(-1.34,-1.12,k),mx(.100,.125,k)));al=V((0,.05,mx(.202,.210,k)));cd.lens=36;cd.dof.aperture_fstop=8;fo=V((0,-.02,.14))
        d=math.exp(-(f-129)/4.) if f>=129 else 0;al+=V((.0045*d*math.sin(f*2.3),0,.0060*d*math.cos(f*2.9)))
        a=eo(L(f,95.5,101))*(.62+.38*eo(L(f,127.5,130)))*(1+.10*pul(f,(128,144,176),5));nevoa(.16*a,(.50,.62,1),-.25,.62)
        poe(KEY,(.66,-.22,.50),(0,0,.12));KEY.data.energy=13*a;poe(RIM,(-.60,.34,.34),(0,0,.12));RIM.data.energy=13*a;poe(TOP,(0,.25,.95),(0,0,.1));TOP.data.energy=2.4*a
        fl=lambda t:0 if f<t else (1.3 if f<t+1 else .4 if f<t+2 else 1.15 if f<t+4 else 1.)
        E1.inputs['Emission Strength'].default_value=2.4*fl(112);E2.inputs['Emission Strength'].default_value=2.7*fl(128)*(1+.12*pul(f,(144,176),4))
    C.location=p;C.rotation_euler=(al-p).to_track_quat('-Z','Y').to_euler();T.location=fo;poeira(f)
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=esc;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
cd.dof.use_dof=False;s.cycles.adaptive_threshold=.02;s.cycles.denoising_prefilter='ACCURATE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
for im in bpy.data.images:im.use_half_precision=False
OB=_o.environ.get('OBJ')
DU.hide_render=True;W1.hide_viewport=True
if OB:
    P.hide_render=True;a0=set(s.objects);bpy.ops.import_scene.gltf(filepath=B+f'a/{OB}_2k/{OB}.gltf');NO=[o for o in s.objects if o not in a0];rz=bpy.data.objects.new('raiz',None);s.collection.objects.link(rz)
    for o in NO:
        if o.parent is None:o.parent=rz
    bpy.context.view_layer.update();ME=[o for o in NO if o.type=='MESH']
    for o in ME:                                                          # vidro do relogio: transparente com um reflexo leve
        for m in o.data.materials:
            if m.name.endswith('_Glass'):
                T_=m.node_tree;t0=T_.nodes.new('ShaderNodeBsdfTransparent');g0=T_.nodes.new('ShaderNodeBsdfGlossy');g0.inputs['Roughness'].default_value=.05;x0=T_.nodes.new('ShaderNodeMixShader');x0.inputs[0].default_value=.05;T_.links.new(t0.outputs[0],x0.inputs[1]);T_.links.new(g0.outputs[0],x0.inputs[2]);T_.links.new(x0.outputs[0],[n for n in T_.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    if OB=='rubber_duck_toy':
        for o in ME:o.modifiers.new('s','SUBSURF').render_levels=2
    q=[o.matrix_world@V(c) for o in ME for c in o.bound_box];mi=V([min(p[i] for p in q) for i in range(3)]);ma=V([max(p[i] for p in q) for i in range(3)]);k=float(_o.environ.get('ALTO','.25'))/(ma.z-mi.z);rz.scale=(k,)*3;an=math.radians(float(_o.environ.get('ANG','0')));rz.rotation_euler=(0,0,an);c=V(((mi.x+ma.x)/2,(mi.y+ma.y)/2,mi.z))*k;c.rotate(M.Euler((0,0,an)));rz.location=-c
if _o.environ.get('CORTE'):
    q=[float(z) for z in _o.environ['CORTE'].split(',')];r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=q
import time
for f in FR:
    t=time.time();monta(f);W1.hide_render=W2.hide_render=bool(OB) or f<112;r.filepath=f'{B}{out}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('Q',f,'%.1fs'%(time.time()-t),file=sys.stderr,flush=True)
