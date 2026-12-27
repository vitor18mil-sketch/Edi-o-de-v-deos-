# filme.py pasta escala amostras quadros...   pista vermelha (0-131) e agua azul (132-215)
import bpy,sys,math,mathutils as M,os,random,time
A_='/tmp/claude-0/s/699197924864/scratchpad/mv/';sys.path.insert(0,A_);from rot import *
V=M.Vector;out,esc,am=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);FR_=[int(x) for x in sys.argv[4:]];AZ=FR_[0]>=CO
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)
mix=lambda a,b,k:tuple(x*(1-k)+y*k for x,y in zip(a,b))
def mat(n,cor,r=.6,**kw):
    t=bpy.data.materials.new(n);t.use_nodes=True;b=t.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(*cor,1);b['Roughness'].default_value=r
    for k,v in kw.items():b[k].default_value=v
    return t
def emite(n,cor,f):
    t=bpy.data.materials.new(n);t.use_nodes=True;q=t.node_tree;q.nodes.clear();e=q.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f;o=q.nodes.new('ShaderNodeOutputMaterial');q.links.new(e.outputs[0],o.inputs[0]);return t
def no(t,tipo,**kw):
    n=t.nodes.new('ShaderNode'+tipo)
    for k,v in kw.items():
        if hasattr(n,k):setattr(n,k,v)
        else:n.inputs[k.replace('_',' ')].default_value=v
    return n
def malha(n,v,f,m,liso=False):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);[setattr(p,'use_smooth',liso) for p in me.polygons];me.materials.append(m);o=bpy.data.objects.new(n,me);s.collection.objects.link(o);return o
def ret(n,x0,x1,y0,y1,z,m):return malha(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)
def caixa(n,x0,x1,y0,y1,z0,z1,m):
    return malha(n,[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m)
def luz(tp,loc,alvo,e,cor,**kw):
    d=bpy.data.lights.new('l',tp);d.energy=e;d.color=cor
    for k,v in kw.items():setattr(d,k,v)
    o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
def ch(o,f,*cs):
    for c in cs:o.keyframe_insert(c,frame=f)
def tresq(fn):                                          # poe chaves em f-1,f,f+1 para o borrao verdadeiro
    for f in FR_:
        for g in(f-1,f,f+1):fn(g)
# ---------- a bola: borracha acetinada com um friso
bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=80,radius=R,location=(0,0,0));B=bpy.context.object;[setattr(p,'use_smooth',True) for p in B.data.polygons]
VM,AZU=(.72,.012,.010),(.004,.085,.62);bm=mat('bola',VM,.30);bi=bm.node_tree.nodes['Principled BSDF'].inputs;bi['Coat Weight'].default_value=.35;bi['Coat Roughness'].default_value=.12;t=bm.node_tree
tc=no(t,'TexCoord');sp=no(t,'SeparateXYZ');t.links.new(tc.outputs['Object'],sp.inputs[0])
fz=[]
for ax in(0,2):
    a=no(t,'Math',operation='ABSOLUTE');t.links.new(sp.outputs[ax],a.inputs[0]);r_=no(t,'MapRange',interpolation_type='SMOOTHSTEP');r_.inputs[1].default_value=.004;r_.inputs[2].default_value=.012;t.links.new(a.outputs[0],r_.inputs[0]);fz.append(r_.outputs[0])
mn=no(t,'Math',operation='MINIMUM');t.links.new(fz[0],mn.inputs[0]);t.links.new(fz[1],mn.inputs[1])
bp=no(t,'Bump',Strength=.9,Distance=.012);t.links.new(mn.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],bi['Normal'])
CM=no(t,'Mix',data_type='RGBA');CM.inputs[0].default_value=0;CM.inputs[6].default_value=(*VM,1);CM.inputs[7].default_value=(*AZU,1)
_g=no(t,'NewGeometry');_u=no(t,'SeparateXYZ');t.links.new(_g.outputs['Position'],_u.inputs[0]);_n=no(t,'TexNoise',Scale=5.,Detail=1.5);t.links.new(_g.outputs['Position'],_n.inputs[0]);_m=no(t,'Math',operation='MULTIPLY_ADD');_m.inputs[1].default_value=.22;t.links.new(_n.outputs[0],_m.inputs[0]);t.links.new(_u.outputs[2],_m.inputs[2]);NV=no(t,'Math',operation='SUBTRACT');NV.inputs[0].default_value=-99;t.links.new(_m.outputs[0],NV.inputs[1]);_q=no(t,'MapRange',interpolation_type='SMOOTHSTEP');_q.inputs[1].default_value=-.012;_q.inputs[2].default_value=.012;t.links.new(NV.outputs[0],_q.inputs[0]);t.links.new(_q.outputs[0],CM.inputs[0])
es=no(t,'Mix',data_type='RGBA',blend_type='MULTIPLY');es.inputs[0].default_value=1;t.links.new(CM.outputs[2],es.inputs[6]);ra=no(t,'ValToRGB');ra.color_ramp.elements[0].color=(.35,.35,.35,1);t.links.new(mn.outputs[0],ra.inputs[0]);t.links.new(ra.outputs[0],es.inputs[7]);t.links.new(es.outputs[2],bi['Base Color'])
B.data.materials.append(bm);E=bpy.data.objects.new('E',None);s.collection.objects.link(E);B.parent=E          # E estica; B gira
B.rotation_mode='XYZ'
cd=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',cd);s.collection.objects.link(C);cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_end=3000;s.camera=C
C.rotation_mode='QUATERNION'
def mira(p,a,mm,f,rol=0):
    C.location=p;C.rotation_quaternion=(V(a)-V(p)).to_track_quat('-Z','Y')@M.Quaternion((0,0,1),rol);cd.lens=mm;ch(C,f,'location','rotation_quaternion');cd.keyframe_insert('lens',frame=f)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;W=w.node_tree
if not AZ:
    # ceu: coral embaixo, creme em cima
    g=no(W,'TexCoord');z_=no(W,'SeparateXYZ');W.links.new(g.outputs['Generated'],z_.inputs[0]);rp=no(W,'ValToRGB');W.links.new(z_.outputs[2],rp.inputs[0]);e=rp.color_ramp.elements
    e[0].position=0;e[0].color=(*lin('#ffc9a6'),1);e[1].position=.75;e[1].color=(*lin('#d8452f'),1);q=e.new(.16);q.color=(*lin('#ff9c78'),1);W.links.new(rp.outputs[0],W.nodes['Background'].inputs[0]);W.nodes['Background'].inputs[1].default_value=.85
    # piso de pista: borracha granulada
    pm=mat('pista',lin('#c4301f'),.72);t=pm.node_tree;g=no(t,'TexCoord');n1=no(t,'TexNoise',Scale=95.,Detail=3.);n2=no(t,'TexNoise',Scale=1.1,Detail=5.);[t.links.new(g.outputs['Object'],n.inputs[0]) for n in(n1,n2)]
    b=no(t,'Bump',Strength=.55,Distance=.006);t.links.new(n1.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    c=no(t,'ValToRGB');c.color_ramp.elements[0].position=.3;c.color_ramp.elements[0].color=(*lin('#a92417'),1);c.color_ramp.elements[1].position=.7;c.color_ramp.elements[1].color=(*lin('#cf3a26'),1);t.links.new(n2.outputs[0],c.inputs[0]);t.links.new(c.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    caixa('piso',-6.4,6.4,-30,BD,-.7,0,pm);br=mat('tinta',lin('#fbeee2'),.6)
    for i in range(-5,6):ret('raia',i*1.22+.61-.025,i*1.22+.61+.025,-30,BD,.004,br)
    ret('largada',-6.1,6.1,-.62,-.55,.005,br);ret('beira',-6.4,6.4,BD-.30,BD-.12,.005,br)
    for k in range(1,9):
        for i in range(-5,5):ret('tique',i*1.22+.61+.12,i*1.22+.61+1.10,k*5-.025,k*5+.025,.005,br)
    fo=bpy.data.fonts.load(A_+'fo/barlow-condensed-800-normal.ttf')
    for i in range(-3,4):
        d=bpy.data.curves.new('n','FONT');d.body=str(i+4);d.font=fo;d.size=1.05;d.align_x='CENTER';o=bpy.data.objects.new('n',d);s.collection.objects.link(o);o.location=(i*1.22,1.25,.006);d.materials.append(br)
    # colunas dos dois lados: a sombra delas corta a pista e da a velocidade
    co=mat('coluna',lin('#e8674a'),.8);k=0
    for y in range(-24,int(BD)-1,4):
        for x in(-5.75,5.75):caixa('col',x-.28,x+.28,y-.28,y+.28,0,5.2,co)
    for x in(-5.75,5.75):caixa('viga',x-.36,x+.36,-30,BD-2.0,5.2,5.75,co)
    # mar ate o horizonte, 9 m abaixo
    mm_=mat('mar',lin('#0b5fc4'),.08,IOR=1.33);t=mm_.node_tree;g=no(t,'TexCoord');h=None
    for sc,a in((.35,1.),(1.5,.30),(6.,.07)):
        n=no(t,'TexNoise',Scale=sc,Detail=3.);t.links.new(g.outputs['Object'],n.inputs[0]);k=no(t,'Math',operation='MULTIPLY_ADD');t.links.new(n.outputs[0],k.inputs[0]);k.inputs[1].default_value=a
        if h:t.links.new(h,k.inputs[2])
        h=k.outputs[0]
    b=no(t,'Bump',Strength=.45,Distance=.5);t.links.new(h,b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']);ret('mar',-900,900,-200,1800,-9.0,mm_)
    luz('SUN',(-6,1.4,6.2),(0,0,0),4.6,(1,.86,.70),angle=.012)
    # marca de freada e graos soltos
    fm=mat('freada',lin('#74140c'),.85);t=fm.node_tree;g=no(t,'TexCoord');mp=no(t,'Mapping');mp.inputs['Scale'].default_value=(60,2.2,1);t.links.new(g.outputs['Object'],mp.inputs[0]);n=no(t,'TexNoise',Scale=1.,Detail=4.);t.links.new(mp.outputs[0],n.inputs[0]);u=no(t,'SeparateXYZ');t.links.new(g.outputs['Object'],u.inputs[0]);a=no(t,'Math',operation='ABSOLUTE');t.links.new(u.outputs[0],a.inputs[0]);q=no(t,'MapRange',interpolation_type='SMOOTHSTEP');q.inputs[1].default_value=.015;q.inputs[2].default_value=.085;q.inputs[3].default_value=1.15;q.inputs[4].default_value=-.25;t.links.new(a.outputs[0],q.inputs[0]);k=no(t,'Math',operation='SUBTRACT');t.links.new(n.outputs[0],k.inputs[1]);t.links.new(q.outputs[0],k.inputs[0]);k.use_clamp=True;t.links.new(k.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha']);F=malha('freada',[(-.10,-1,.007),(.10,-1,.007),(.10,0,.007),(-.10,0,.007)],[(0,1,2,3)],fm);F.scale=(1,.001,1)
    rn=random.Random(5);gm=mat('grao',lin('#b3281a'),.8);G=[]
    for i in range(90):
        q=rn.uniform(.005,.016);o=caixa('g',-q,q*.8,-q*.7,q,-q*.6,q*.9,gm);f0=rn.uniform(FR,PA-2);G.append((o,f0,yb(f0),rn.uniform(-.16,.16),rn.uniform(-.035,.035),rn.uniform(.04,.22)*(1-(f0-FR)/11),rn.uniform(.03,.10),rn.uniform(-.5,.5)))
    def anda(f):
        y,z,q,g=bola(f);E.location=(0,y,z)
        if f<L-2 or(FR<=f):n=1/math.sqrt(q);E.scale=(n,n,q) if f<FR else(n,1/q**.3,q) ;  E.location.z=z-(R-R*q)*(1 if Q<=f<TB else 0)
        else:n=1/math.sqrt(q);E.scale=(n,q,n);E.location.z=z-(R-R*n)
        B.rotation_euler=(g,.35 if f<Q else .35*(1-lp(f,Q,Q+4)),0);ch(E,f,'location','scale');ch(B,f,'rotation_euler')
        if f>=FR:F.location=(0,min(yb(f),BD-.02),0);F.scale=(1,max(.001,min(yb(f),BD-.02)-yb(FR)),1)
        else:F.location=(0,-60,0);F.scale=(1,.001,1)
        ch(F,f,'location','scale')
        for o,f0,y0,x0,vx,vy,vz,gi in G:
            t=f-f0
            if t<0:o.location=(0,-70,-2)
            else:o.location=(x0+vx*t,y0+vy*t,max(.02,.05+vz*t-.0085*t*t) if y0+vy*t<BD else .05+vz*t-.0085*t*t)
            o.rotation_euler=(gi*t,gi*t*1.3,0);ch(o,f,'location','rotation_euler')
        # camera: parada, vai atras com atraso, chega junto na beirada e se debruca
        k=lp(f,L,L+16);atr=.45*io(lp(f,L-1,L+10))*(1-io(lp(f,FR-10,PA+3)));d=4.7-1.45*io(lp(f,L-1,L+12))*(1-io(lp(f,FR-4,PA+6)))-1.0*io(lp(f,FR-6,PA+6));cz=1.35-.72*io(lp(f,L-4,L+10))+1.75*io(lp(f,FR-8,PA+8));cx=.55*io(lp(f,L,L+20))*(1-io(lp(f,FR,PA+6)))
        a=io(lp(f,PA+1,TB+8));cy=y-d-atr if f<TB else yb(PA)-d;cy=cy*(1-a)+(BD+.12)*a;cz=cz*(1-a)+3.3*a;tr=.012*math.exp(-abs(f-Q)/3.)*math.sin(f*2.4) if f>=Q else 0
        al=V((0,y+1.2*(1-io(lp(f,FR,PA))),mix((1.55,),(.62,),io(lp(f,Q-6,Q+10)))[0]));al=V((0,y+al.y-y,al.z)) if f<TB else V((0,y,z*min(1,1)))*1
        if TB<=f:al=V((0,y,z)).lerp(V((0,y+.0,.62)),1-io(lp(f,TB,TB+7)))
        lens=40-15*io(lp(f,L-1,L+9))+15*io(lp(f,FR-6,PA+4));mira((cx,cy+.02*f/48 if f<Q else cy,cz+tr),al,lens,f)
else:
    AG=dict(cima=lin('#5fd3f2'),meio=lin('#0f7fd0'),fundo=lin('#04225e'))
    g=no(W,'TexCoord');z_=no(W,'SeparateXYZ');W.links.new(g.outputs['Generated'],z_.inputs[0]);mr=no(W,'MapRange');mr.inputs[1].default_value=-.5;mr.inputs[2].default_value=.55;W.links.new(z_.outputs[2],mr.inputs[0]);rp=no(W,'ValToRGB');W.links.new(mr.outputs[0],rp.inputs[0]);e=rp.color_ramp.elements
    e[0].color=(*AG['fundo'],1);e[1].color=(*AG['cima'],1);q=e.new(.52);q.color=(*AG['meio'],1);W.links.new(rp.outputs[0],W.nodes['Background'].inputs[0]);W.nodes['Background'].inputs[1].default_value=.9
    # superficie vista por baixo: espelho que ondula e janela de luz
    sf=bpy.data.materials.new('sup');sf.use_nodes=True;t=sf.node_tree;t.nodes.clear();g=no(t,'TexCoord');mp=no(t,'Mapping');t.links.new(g.outputs['Object'],mp.inputs[0]);n=no(t,'TexNoise',Scale=.9,Detail=3.,Distortion=1.4);t.links.new(mp.outputs[0],n.inputs[0]);r_=no(t,'ValToRGB');t.links.new(n.outputs[0],r_.inputs[0]);e=r_.color_ramp.elements;e[0].position=.36;e[0].color=(*lin('#0f79cc'),1);e[1].position=.74;e[1].color=(*lin('#d9f7ff'),1);q=e.new(.54);q.color=(*lin('#37b4e8'),1)
    ds=no(t,'VectorMath',operation='LENGTH');t.links.new(g.outputs['Object'],ds.inputs[0]);fa=no(t,'MapRange',interpolation_type='SMOOTHSTEP');fa.inputs[1].default_value=3;fa.inputs[2].default_value=30;fa.inputs[3].default_value=1.15;fa.inputs[4].default_value=.0;t.links.new(ds.outputs['Value'],fa.inputs[0]);em=no(t,'Emission');t.links.new(r_.outputs[0],em.inputs[0]);t.links.new(fa.outputs[0],em.inputs[1]);tr=no(t,'BsdfTransparent');mx=no(t,'MixShader');al_=no(t,'MapRange',interpolation_type='SMOOTHSTEP');al_.inputs[1].default_value=8;al_.inputs[2].default_value=34;al_.inputs[3].default_value=1;al_.inputs[4].default_value=0;t.links.new(ds.outputs['Value'],al_.inputs[0]);t.links.new(al_.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);o_=no(t,'OutputMaterial');t.links.new(mx.outputs[0],o_.inputs[0]);SU=ret('sup',-60,60,-20,80,3.55,sf);SMP=mp;SU.visible_shadow=False
    # sol filtrado pela agua (causticas no proprio facho)
    LS=luz('SPOT',(-2.2,-2.6,9),(0,0,-.3),13000,(.80,.95,1.),spot_size=math.radians(50),spot_blend=.8,shadow_soft_size=.05);LS.data.use_nodes=True;t=LS.data.node_tree;em=[n for n in t.nodes if n.type=='EMISSION'][0];g=no(t,'TexCoord');mp=no(t,'Mapping');mp.inputs['Scale'].default_value=(17,17,17);t.links.new(g.outputs['Normal'],mp.inputs[0]);nz=no(t,'TexNoise',Scale=1.2,Detail=2.);t.links.new(mp.outputs[0],nz.inputs[0]);mxv=no(t,'Mix',data_type='VECTOR');mxv.inputs[0].default_value=.35;t.links.new(mp.outputs[0],mxv.inputs[4]);t.links.new(nz.outputs[1],mxv.inputs[5]);vo=no(t,'TexVoronoi',feature='SMOOTH_F1',voronoi_dimensions='4D');vo.inputs['Smoothness'].default_value=.25;t.links.new(mxv.outputs[1],vo.inputs[0]);pw=no(t,'Math',operation='POWER');t.links.new(vo.outputs[0],pw.inputs[0]);pw.inputs[1].default_value=2.6;ml=no(t,'Math',operation='MULTIPLY_ADD');t.links.new(pw.outputs[0],ml.inputs[0]);ml.inputs[1].default_value=6.;ml.inputs[2].default_value=.22;t.links.new(ml.outputs[0],em.inputs[1]);VW=vo.inputs['W']
    luz('AREA',(3.2,1.2,-.4),(0,0,0),130,(.10,.50,1.),size=2.2);luz('AREA',(-1.5,-4.5,1.5),(0,0,0),45,(.55,.85,1.),size=2.5)
    # fachos de luz: laminas transparentes que somam
    rn=random.Random(3);RA=[]
    for i in range(13):
        m=bpy.data.materials.new('raio');m.use_nodes=True;t=m.node_tree;t.nodes.clear();g=no(t,'TexCoord');u=no(t,'SeparateXYZ');t.links.new(g.outputs['UV'],u.inputs[0]);a=no(t,'Math',operation='PINGPONG');a.inputs[1].default_value=.5;t.links.new(u.outputs[0],a.inputs[0]);b=no(t,'Math',operation='POWER');t.links.new(a.outputs[0],b.inputs[0]);b.inputs[1].default_value=2.2;c=no(t,'Math',operation='MULTIPLY');t.links.new(b.outputs[0],c.inputs[0]);v2=no(t,'Math',operation='POWER');t.links.new(u.outputs[1],v2.inputs[0]);v2.inputs[1].default_value=1.7;t.links.new(v2.outputs[0],c.inputs[1]);d=no(t,'Math',operation='MULTIPLY');t.links.new(c.outputs[0],d.inputs[0]);d.inputs[1].default_value=1.;em=no(t,'Emission');em.inputs[0].default_value=(.45,.85,1,1);t.links.new(d.outputs[0],em.inputs[1]);tr=no(t,'BsdfTransparent');ad=no(t,'AddShader');t.links.new(em.outputs[0],ad.inputs[0]);t.links.new(tr.outputs[0],ad.inputs[1]);o_=no(t,'OutputMaterial');t.links.new(ad.outputs[0],o_.inputs[0])
        x=rn.uniform(-3.6,3.6);y=rn.uniform(1.2,7);wd=rn.uniform(.35,1.1);inc=.23*7.2+x*.20;o=malha('raio',[(x+inc,y,-4.2),(x+inc+wd*1.7,y,-4.2),(x+wd,y,3.5),(x,y,3.5)],[(0,1,2,3)],m);uv=o.data.uv_layers.new();[setattr(uv.data[k],'uv',p) for k,p in enumerate(((0,0),(1,0),(1,1),(0,1)))];o.visible_shadow=False;o.visible_diffuse=o.visible_glossy=False;RA.append((d.inputs[1],rn.uniform(.8,2.4),rn.uniform(.5,1.4),rn.uniform(0,6)))
    # bolhas do mergulho
    bo=mat('bolha',(1,1,1),.0,IOR=1.18);bo.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=1;bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1);b0=bpy.context.object;[setattr(p,'use_smooth',True) for p in b0.data.polygons];b0.data.materials.append(bo);b0.location=(0,-60,0);b0.hide_render=True;BO=[]
    for i in range(290):
        o=b0.copy();o.hide_render=False;s.collection.objects.link(o);o.visible_shadow=False;n=rn.uniform(-2,26)*(rn.random()**1.4);q=rn.uniform(.010,.030) if rn.random()<.75 else rn.uniform(.03,.085);an=rn.uniform(0,6.283);rr=R*rn.uniform(.2,1.25);BO.append((o,CO+n,q,an,rr,rn.uniform(.9,1.9)*(.75+q*7),rn.uniform(2,6),rn.uniform(0,6)))
    def anda(f):
        x,z,q=fundo(f);E.location=(x,0,z);n=1/math.sqrt(q);E.scale=(n,n,q);t=(f-CO)/24;B.rotation_euler=(-.4-1.5*(1-math.exp(-t*1.4))-.08*t,.35+.10*t,.12*math.sin(t));ch(E,f,'location','scale');ch(B,f,'rotation_euler')
        NV.inputs[0].default_value=z+.11+mix((-.62,),(.62,),io(lp(f,CO+2,CO+13)))[0] if f<CO+14 else 99;NV.inputs[0].keyframe_insert('default_value',frame=f)
        VW.default_value=t*1.1;VW.keyframe_insert('default_value',frame=f);SMP.inputs[1].default_value=(t*.35,t*.22,t*.5);SMP.inputs[1].keyframe_insert('default_value',frame=f)
        for a,vv,k,fa_ in RA:a.default_value=k*(.75+.45*math.sin(t*vv+fa_));a.keyframe_insert('default_value',frame=f)
        for o,f0,q_,an,rr,ve,wb,fa_ in BO:
            g=(f-f0)/24
            if g<0:o.location=(0,-60,0);o.scale=(q_,)*3
            else:
                xb,zb,_=fundo(max(CO,f0));e_=1-math.exp(-g*5);zz=zb+rr*math.sin(an)*.6-.55*e_*(f0<CO+7)+ve*max(0,g-.12)*(1-math.exp(-g*2.5));k_=1 if zz<3.5 else 0
                o.location=(xb+rr*math.cos(an)*(1+.7*e_)+.05*math.sin(g*wb+fa_),rr*math.sin(an*2.3)*(1+.6*e_)+.04*math.cos(g*wb*1.1),zz);o.scale=(q_*(1+.10*math.sin(g*9+fa_))*k_,q_*k_,q_*(1-.10*math.sin(g*9+fa_))*k_)
            ch(o,f,'location','scale')
        k=io(lp(f,CO,FIM));mira((.10*math.sin(t*.7),-6.3+.55*k,-.75+.10*math.sin(t*.9)),(0,0,.02),46,f,.010*math.sin(t*.8))
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.transparent_max_bounces=24;s.cycles.use_fast_gi=False;r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,esc;s.view_settings.view_transform='Khronos PBR Neutral';r.threads_mode='FIXED';r.threads=2;r.use_persistent_data=True
setattr(r,'use_motion_blur',True);r.motion_blur_shutter=.5;r.motion_blur_position='CENTER'
r.image_settings.file_format='JPEG2000';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.quality=96;r.image_settings.jpeg2k_codec='JP2';os.makedirs(out,exist_ok=True)
FR_=[f for f in FR_ if not os.path.exists(f'{out}/{f:04d}.jp2')]
tresq(anda)
for f in FR_:
    t0=time.time();s.frame_set(f);r.filepath=f'{os.path.abspath(out)}/tmp{os.getpid()}.jp2';bpy.ops.render.render(write_still=True);os.replace(r.filepath,f'{out}/{f:04d}.jp2');print('Q',f,'%.1fs'%(time.time()-t0),flush=True)
