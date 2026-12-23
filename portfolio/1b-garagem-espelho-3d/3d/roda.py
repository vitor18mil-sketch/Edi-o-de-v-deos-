import bpy,math,random,sys
from math import sin,cos,pi,sqrt,radians
from mathutils import Vector,Matrix
V=Vector
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
def mesh(n,v,f,mats,fm=None,sm=True,sub=0,ang=None):
    m=bpy.data.meshes.new(n);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(o)
    for a in mats if isinstance(mats,(list,tuple)) else [mats]:m.materials.append(a)
    if fm:m.polygons.foreach_set('material_index',fm)
    m.polygons.foreach_set('use_smooth',[sm]*len(m.polygons))
    if ang:m.set_sharp_from_angle(angle=radians(ang))
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
# eixo da roda = Y (frente = -Y). perfil: lista (raio, y)
def lathe(n,p,mat,seg=192,sm=True,ang=30,fn=None):
    v=[];f=[];k=len(p)
    for i in range(seg):
        a=2*pi*i/seg
        for j,(r,y) in enumerate(p):
            if fn:r,y=fn(r,y,a,j)
            v.append((r*cos(a),y,r*sin(a)))
    for i in range(seg):
        for j in range(k-1):
            a,b=i*k+j,((i+1)%seg)*k+j;f.append((a,b,b+1,a+1))
    return mesh(n,v,f,mat,sm=sm,ang=ang)
def nos(m):
    m.use_nodes=True;t=m.node_tree;return t,t.nodes,t.links,t.nodes['Principled BSDF']
# ---- sujeira: a mesma peça, com uma camada que o jato remove. controle: empties 'jato' (x) por driver simples (valor global)
def sujar(m,forca=1.,escala=1.):
    t,N,L,b=nos(m);out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]
    d=N.new('ShaderNodeBsdfPrincipled');g=N.new('ShaderNodeNewGeometry')
    n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=.55*escala;n1.inputs['Detail'].default_value=8;n1.inputs['Roughness'].default_value=.62
    n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=7*escala;n2.inputs['Detail'].default_value=10;n2.inputs['Roughness'].default_value=.7
    for n in(n1,n2):L.new(g.outputs['Position'],n.inputs['Vector'])
    cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.035,.020,.011,1);cr.color_ramp.elements[1].color=(.23,.145,.085,1);cr.color_ramp.elements[0].position=.34;cr.color_ramp.elements[1].position=.68
    L.new(n2.outputs['Fac'],cr.inputs[0]);L.new(cr.outputs[0],d.inputs['Base Color']);d.inputs['Roughness'].default_value=.86;d.inputs['Specular IOR Level'].default_value=.25
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.9;bp.inputs['Distance'].default_value=.09
    ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L.new(n1.outputs['Fac'],ad.inputs[0]);ad.inputs[1].default_value=1.6;L.new(n2.outputs['Fac'],ad.inputs[2]);L.new(ad.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],d.inputs['Normal'])
    # máscara: ruído grosso + detalhe, mais barro embaixo
    s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0])
    def M(op,a,bb,c=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,bb,c)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:L.new(x,q.inputs[i])
        return q.outputs[0]
    al=M('MULTIPLY',s.outputs['Z'],-.055);x=M('ADD',M('ADD',M('MULTIPLY',n1.outputs['Fac'],1.5),M('MULTIPLY',n2.outputs['Fac'],.8)),al)
    lim=N.new('ShaderNodeMapRange');L.new(x,lim.inputs[0]);lim.inputs[1].default_value=1.12-.22*forca;lim.inputs[2].default_value=1.27-.22*forca
    # frente do jato
    jv=N.new('ShaderNodeValue');jv.name=jv.label='JATO';jv.outputs[0].default_value=-50
    fr=M('ADD',M('ADD',s.outputs['X'],M('MULTIPLY',M('SUBTRACT',n1.outputs['Fac'],.5),2.2)),M('MULTIPLY',M('SUBTRACT',n2.outputs['Fac'],.5),.8))
    w=N.new('ShaderNodeMapRange');L.new(M('SUBTRACT',fr,jv.outputs[0]),w.inputs[0]);w.inputs[1].default_value=-.05;w.inputs[2].default_value=.12
    fac=M('MULTIPLY',lim.outputs[0],w.outputs[0])
    mx=N.new('ShaderNodeMixShader');L.new(fac,mx.inputs[0]);src=out.inputs[0].links[0].from_socket;L.new(src,mx.inputs[1]);L.new(d.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],out.inputs[0]);return m
def mat(n,cor,met=0,ro=.4,**k):
    m=bpy.data.materials.new(n);t,N,L,b=nos(m);b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ro
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def riscado(m,ani=.75):# torneado: micro sulcos circulares
    t,N,L,b=nos(m);b.inputs['Anisotropic'].default_value=ani;tg=N.new('ShaderNodeTangent');tg.direction_type='RADIAL';tg.axis='Y';L.new(tg.outputs[0],b.inputs['Tangent'])
    tc=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],s.inputs[0]);cb=N.new('ShaderNodeCombineXYZ');L.new(s.outputs[0],cb.inputs[0]);L.new(s.outputs[2],cb.inputs[1]);ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';L.new(cb.outputs[0],ln.inputs[0])
    n=N.new('ShaderNodeTexNoise');n.noise_dimensions='1D';n.inputs['Scale'].default_value=60;n.inputs['Detail'].default_value=3;L.new(ln.outputs['Value'],n.inputs['W']);
    if m.name=='usinado':
        rr=N.new('ShaderNodeMapRange');rr.inputs[1].default_value=.3;rr.inputs[2].default_value=.7;rr.inputs[3].default_value=.13;rr.inputs[4].default_value=.26;L.new(n.outputs['Fac'],rr.inputs[0]);L.new(rr.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.03;bp.inputs['Distance'].default_value=.02;L.new(n.outputs['Fac'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
def loft(secs):# secs: anéis de pontos -> malha fechada
    k=len(secs[0]);v=[p for s in secs for p in s];f=[]
    for i in range(len(secs)-1):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;f.append((a,b,b+k,a+k))
    f.append(tuple(range(k))[::-1]);f.append(tuple((len(secs)-1)*k+j for j in range(k)));return v,f
def cena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M={}
    M['usinado']=sujar(riscado(mat('usinado',(.86,.86,.88),1,.17)),1.18)
    M['grafite']=sujar(mat('grafite',(.030,.029,.036),.75,.30,Coat_Weight=.9,Coat_Roughness=.06),1.1)
    M['borracha']=sujar(mat('borracha',(.012,.012,.013),0,.52,Specular_IOR_Level=.45),1.15)
    M['letra']=sujar(mat('letra',(.028,.028,.031),0,.42),.9)
    M['disco']=sujar(riscado(mat('disco',(.24,.24,.26),1,.30),.8),.72);M['furo']=mat('furo',(.004,.004,.005),0,.9)
    M['pinca']=sujar(mat('pinca',(.30,.03,.72),.15,.26,Coat_Weight=1.,Coat_Roughness=.04),.55)
    M['escuro']=sujar(mat('escuro',(.008,.008,.010),.2,.45),.30);M['cromo']=sujar(mat('cromo',(.75,.75,.78),1,.12),.62)
    # ---- pneu
    R=3.42;p=[];ys=1.12
    for r,y in((2.50,-.90),(2.515,-1.0),(2.525,-1.055),(2.54,-1.085),(2.565,-1.08),(2.60,-1.12),(2.72,-1.185),(2.80,-1.21),(2.815,-1.195),(2.83,-1.215),(2.96,-1.22),(3.06,-1.205),(3.075,-1.185),(3.09,-1.20),(3.17,-1.16),(3.25,-1.09),(3.32,-1.0)):p.append((r,y))
    nb=len(p);tr=[]
    y=-.96
    while y<=.961:tr.append((R-.05*abs(y)**3,y));y+=.04
    p+=tr;p+=[(r,-y) for r,y in p[:nb][::-1]]
    def banda(r,y,a,j):
        if nb-3<=j<nb+len(tr)+3:
            g=any(abs(y-c)<.055 for c in(-.52,0,.52));pas=2*pi/76;ph=(a+.10*abs(y)*(1 if y<0 else -1))%pas/pas
            if g and nb<=j<nb+len(tr):r-=.17
            elif ph<.16 and abs(y)>.56:r-=.13
            elif ph<.09:r-=.09
        z=r*sin(a)
        if z<-2.7:y*=1+.04*smooth((-z-2.7)/.66)
        if z<-3.365:r=3.365/-sin(a)
        return r,y
    pneu=lathe('pneu',p,M['borracha'],seg=1216,ang=32,fn=banda)
    b=lathe('barra',[(3.12,-1.186),(3.115,-1.20),(3.13,-1.195),(3.13,-1.18)],M['letra'],seg=360)
    # letras em relevo
    fo=bpy.data.fonts.load(FONTE)
    def arco(s,r,a0,h,esp):
        a=a0
        for c in s:
            cu=bpy.data.curves.new('l','FONT');cu.body=c;cu.font=fo;cu.size=h;cu.extrude=.013;cu.bevel_depth=.004;cu.align_x='CENTER';o=bpy.data.objects.new('l',cu);bpy.context.collection.objects.link(o);o.data.materials.append(M['letra'])
            mw=Matrix.Rotation(-(a-pi/2),4,'Y')@Matrix.Translation((0,-1.215,r))@Matrix.Rotation(pi/2,4,'X')
            me=bpy.data.meshes.new_from_object(o);me.transform(mw);bpy.data.objects.remove(o)
            for q in me.vertices:
                if q.co.z<-2.7:q.co.y*=1+.04*smooth((-q.co.z-2.7)/.66)
            o=bpy.data.objects.new('l',me);bpy.context.collection.objects.link(o);a-=esp*(.6 if c in 'I ' else 1.12 if c in 'GMO' else 1)
    arco('GARAGEM ESPELHO',2.865,pi/2+.60,.20,.082);arco('GARAGEM ESPELHO',2.865,-pi/2+.60,.20,.082)
    # ---- aro
    lathe('labio',[(2.29,-.55),(2.31,-.85),(2.335,-1.02),(2.36,-1.10),(2.40,-1.135),(2.455,-1.135),(2.485,-1.115),(2.495,-1.07),(2.49,-.93)],M['usinado'],seg=256,ang=40)
    lathe('tambor',[(2.31,-.56),(2.20,-.45),(2.10,-.2),(2.06,.3),(2.10,.9),(2.35,1.0)],M['grafite'],seg=256)
    ns=5
    for i in range(ns):
        for lado in(-1,1):
            S=[];fr=[]
            K=22
            for q in range(K):
                t=q/(K-1);r=lerp(.69,2.41,t);ab=lado*lerp(.125,.255,smooth(t*1.05))*(1+.25*sin(t*pi)*.3)
                wd=lerp(.165,.115,smooth(t))+.13*max(0,(t-.80)/.20)**2.2;yf=lerp(-.60,-.925,t**1.7)+.05*sin(pi*t)-.10*max(0,(t-.80)/.20)**2;de=lerp(.42,.30,t)
                a=i*2*pi/ns+pi/2+ab*(1.0 if t<.02 else 1);e=V((cos(a),0,sin(a)));tg=V((-sin(a),0,cos(a)));c=e*r
                w=wd;ch=.032
                pr=[(-w+ch,yf),(w-ch,yf),(w,yf+ch),(w*1.10,yf+de*.6),(w*.72,yf+de),(-w*.72,yf+de),(-w*1.10,yf+de*.6),(-w,yf+ch)]
                S.append([tuple(c+tg*x+V((0,y,0))) for x,y in pr])
            v,f=loft(S);fm=[0 if (k%8==0 and k<(K-1)*8) else 1 for k in range(len(f))];o=mesh('raio',v,f,[M['usinado'],M['grafite']],fm,ang=28)
            if lado<0:par=o;continue
            bo=o.modifiers.new('u','BOOLEAN');bo.operation='UNION';bo.solver='EXACT';bo.object=par;par.hide_render=True;bv=o.modifiers.new('b','BEVEL');bv.width=.010;bv.segments=3;bv.limit_method='ANGLE';bv.angle_limit=radians(25);bv.harden_normals=True
    lathe('cubo',[(0,-.66),(.30,-.66),(.315,-.655),(.325,-.60),(.40,-.585),(.62,-.60),(.70,-.585),(.735,-.54),(.72,-.2),(.60,.1)],M['grafite'],seg=160,ang=35)
    lathe('tampa',[(0,-.715),(.20,-.712),(.262,-.70),(.285,-.675),(.29,-.64)],M['escuro'],seg=128);lathe('aneltampa',[(.262,-.703),(.27,-.722),(.292,-.722),(.300,-.70),(.300,-.63)],M['cromo'],seg=128)
    # símbolo de play no centro
    a=[(.115*cos(k*2*pi/3),-.722,.115*sin(k*2*pi/3)) for k in range(3)];rx=M['roxo']=mat('roxo',(.2,.04,.95),.0,.25,Emission_Color=(.2,.04,.95,1),Emission_Strength=.6);o=mesh('play',a+[(x,-.70,z) for x,_,z in a],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],rx,sm=False);bv=o.modifiers.new('b','BEVEL');bv.width=.018;bv.segments=3
    for i in range(5):
        a=i*2*pi/5+pi/2;c=V((cos(a)*.49,0,sin(a)*.49))
        o=lathe('paraf',[(0,-.63),(.045,-.63),(.052,-.62),(.052,-.55)],M['cromo'],seg=6,sm=False,ang=None);o.location=c;o=lathe('assento',[(.056,-.575),(.085,-.592),(.10,-.592),(.105,-.57)],M['escuro'],seg=40);o.location=c+V((0,-.016,0))
    # ---- freio
    lathe('disco',[(.75,-.06),(1.02,-.06),(1.03,-.02),(1.06,-.02),(1.06,-.06),(1.92,-.06),(1.94,-.04),(1.94,.18),(1.0,.18)],M['disco'],seg=256,ang=35)
    hv=[];hf=[]
    for i in range(24):
        for k in range(4):
            a=(i+k*.27)*2*pi/24;r=1.2+k*.19;c0=len(hv)
            for q in range(14):b=q*2*pi/14;hv.append((r*cos(a)+.035*cos(b),-.0615,r*sin(a)+.035*sin(b)))
            hf.append(tuple(range(c0,c0+14)))
    mesh('furos',hv,hf,M['furo'])
    S=[]
    for q in range(15):
        a=radians(lerp(12,68,q/14));e=1-.0*q;ap=.06*(1-smooth(min(q,14-q)/2.5));r0,r1=1.33+ap,2.0-ap;y0,y1=-.40+ap*1.6,.0
        S.append([(r*cos(a),y,r*sin(a)) for r,y in((r0,y1),(r0,y0+.08),(r0+.08,y0),(r1-.12,y0),(r1,y0+.10),(r1,y1))])
    v,f=loft(S);o=mesh('pinca',v,f,M['pinca'],ang=35);bv=o.modifiers.new('b','BEVEL');bv.width=.03;bv.segments=4;bv.limit_method='ANGLE'
    lathe('fundo',[(0,.5),(2.2,.55),(2.3,.9)],M['escuro'],seg=64)
    return M
FONTE='/tmp/claude-0/s/699197924864/scratchpad/pf/3d/mont.ttf'
# ---- lataria: superfície em volta do arco
def corpo(M,seg=900,ane=280):
    m=mat('pintura',(.105,.012,.42),.35,.26,Coat_Weight=1.,Coat_Roughness=.015,Coat_IOR=1.6);t,N,L,b=nos(m)
    vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=420;g=N.new('ShaderNodeNewGeometry');L.new(g.outputs['Position'],vo.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.05;bp.inputs['Distance'].default_value=.004;L.new(vo.outputs['Color'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    M['pintura']=sujar(m,.72);M['plastico']=sujar(mat('plastico',(.010,.010,.012),0,.55),.85)
    def fy(x,z,r):
        y=-1.02-.24*math.exp(-((r-3.9)/1.55)**2)            # alargamento do para-lama
        y+=.055*max(0,z-1.5)**1.75                          # curva para dentro em cima
        y+=.05*max(0,-x-5)**1.3*0
        y-=.075*math.exp(-((z-3.15-.035*x)/.45)**2)*smooth((r-3.9)/2.6) # vinco
        y+=.10*smooth((-z+.4)/1.6)*smooth((r-4.4)/1.5);return y
    v=[];f=[];a0,a1=radians(-31),radians(211)
    for i in range(seg+1):
        a=lerp(a0,a1,i/seg)
        for j in range(ane+4):
            if j<4:r=3.80+(.0,.0,-.0,.015)[j];y=fy(r*cos(a),r*sin(a),r)+(.55,.12,.03,.004)[j]
            else:
                q=(j-3)/ane;r=3.82+16*q**1.9;y=fy(r*cos(a),r*sin(a),r)
            v.append((r*cos(a),y,r*sin(a)))
    k=ane+4
    for i in range(seg):
        for j in range(k-1):
            q=(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1)
            if min(v[x][2] for x in q)>-2.05:f.append(q)
    o=mesh('lataria',v,f,M['pintura'],ang=50);so=o.modifiers.new('e','SOLIDIFY');so.thickness=.03;so.offset=1
    # caixa de roda
    w=[];wf=[]
    for i in range(65):
        a=lerp(a0,a1,i/64)
        for y in(-.5,1.6):w.append((3.95*cos(a),y,3.95*sin(a)))
    for i in range(64):wf.append((2*i,2*i+2,2*i+3,2*i+1))
    mesh('caixa',w,wf,M['plastico']);mesh('tampafundo',[(-9,1.6,-3),(9,1.6,-3),(9,1.6,6),(-9,1.6,6)],[(0,1,2,3)],M['plastico'])
    return fy
def luz(n,loc,alvo,tam,cor,w,tipo='RECTANGLE'):
    d=bpy.data.lights.new(n,'AREA');d.shape=tipo;d.size,d.size_y=tam;d.color=cor;d.energy=w;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def garagem(M):
    m=mat('piso',(.022,.021,.026),0,.4,Specular_IOR_Level=.6);t,N,L,b=nos(m);g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.28;n.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],n.inputs['Vector']);r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.44;r.inputs[2].default_value=.58;r.inputs[3].default_value=.08;r.inputs[4].default_value=.42;L.new(n.outputs['Fac'],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness'])
    n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=9;n2.inputs['Detail'].default_value=9;L.new(g.outputs['Position'],n2.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.03;mm=N.new('ShaderNodeMath');mm.operation='MULTIPLY';L.new(r.outputs[0],mm.inputs[0]);mm.inputs[1].default_value=1.0;L.new(mm.outputs[0],bp.inputs['Strength']);L.new(n2.outputs['Fac'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    mesh('piso',[(-60,-40,-3.365),(60,-40,-3.365),(60,60,-3.365),(-60,60,-3.365)],[(0,1,2,3)],m)
    p=mat('parede',(.02,.018,.028),0,.7);mesh('parede',[(-60,26,-4),(60,26,-4),(60,26,40),(-60,26,40)],[(0,1,2,3)],p)
    for i,(x,c,s) in enumerate(((-13,(.36,.12,1),26),(-7.5,(.95,.93,1),16),(9.5,(.36,.12,1),30),(15,(.95,.93,1),16),(21,(.36,.12,1),26))):
        e=mat('tubo%d'%i,(0,0,0),0,.5,Emission_Color=(*c,1),Emission_Strength=s);o=lathe('tubo',[(.16,0),(.16,15)],e,seg=16);o.rotation_euler=(pi/2,0,0);o.location=(x,24,11.5)
def render(arq,w,h,am,cam,alvo,lente=70,f=2.2,foco=None):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=am;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=7;c.glossy_bounces=5;c.diffuse_bounces=2;c.transmission_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.use_persistent_data=True
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.012,.010,.022,1);W.node_tree.nodes['Background'].inputs[1].default_value=1
    d=bpy.data.cameras.new('c');d.lens=lente;d.sensor_fit='HORIZONTAL';d.dof.use_dof=True;d.dof.aperture_fstop=f*.1;o=bpy.data.objects.new('c',d);bpy.context.collection.objects.link(o);s.camera=o;o.location=cam;o.rotation_euler=(V(alvo)-V(cam)).to_track_quat('-Z','Y').to_euler();d.dof.focus_distance=(V(foco or alvo)-V(cam)).length
    s.render.filepath=arq;bpy.ops.render.render(write_still=True)
def jato(x):
    for m in bpy.data.materials:
        if m.use_nodes and 'JATO' in m.node_tree.nodes:m.node_tree.nodes['JATO'].outputs[0].default_value=x
