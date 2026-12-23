# conjunto roda + freio em peças separadas (eixo Y, frente = -Y), cada grupo num vazio animável
import sys;sys.path.insert(0,'/tmp/claude-0/s/699197924864/scratchpad/pf/3d')
import roda as R
from roda import *
import numpy as np
def nada(m,*a,**k):return m
R.sujar=nada
MT='/tmp/claude-0/s/699197924864/scratchpad/pf/mat/'
LARANJA=(.88,.060,.008)
def vazio(n):o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.rotation_mode='XYZ';return o
def novos(f,*a):
    b=set(bpy.data.objects);f(*a);return [o for o in bpy.data.objects if o not in b]
def grupo(n,obs):
    e=vazio(n)
    for o in obs:o.parent=e
    return e
def chanfro(o,w=.02,s=3,a=30):b=o.modifiers.new('b','BEVEL');b.width=w;b.segments=s;b.limit_method='ANGLE';b.angle_limit=radians(a);b.harden_normals=True;return o
def solda(o):
    import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free()
def corta(o,q):
    solda(o);solda(q);b=o.modifiers.new('c','BOOLEAN');b.operation='DIFFERENCE';b.solver='EXACT';b.object=q;q.hide_render=True;q.hide_viewport=True;return o
def aplica(o):
    dg=bpy.context.evaluated_depsgraph_get();dg.update();m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=m
def plano(o):# faces planas ficam planas (normais por área)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.set_sharp_from_angle(angle=radians(32));w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=100
def cil(n,r,y0,y1,x,z,m,seg=40,sm=True):o=lathe(n,[(0,y0),(r,y0),(r,y1),(0,y1)],m,seg=seg,sm=sm,ang=30);o.location=(x,0,z);return o
def fundido(n,cor,met=.6,ro=.5,esc=26,f=.35,oleo=0):# metal fundido: granulado
    m=mat(n,cor,met,ro);t,N,L,b=nos(m);g=N.new('ShaderNodeTexCoord');v=N.new('ShaderNodeTexNoise');v.inputs['Scale'].default_value=esc;v.inputs['Detail'].default_value=6;L.new(g.outputs['Object'],v.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=f;bp.inputs['Distance'].default_value=.02;L.new(v.outputs['Fac'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    w=N.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=2.2;w.inputs['Detail'].default_value=8;L.new(g.outputs['Object'],w.inputs['Vector']);r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.65;r.inputs[3].default_value=max(.05,ro-.13);r.inputs[4].default_value=ro+.13;L.new(w.outputs['Fac'],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness']);return m
def gasto(n,base,ferr,met,quanto=.5,esc=3.):# ferrugem e sujeira por cima do material
    m=mat(n,base,met,.5);t,N,L,b=nos(m);g=N.new('ShaderNodeTexCoord');a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=esc;a.inputs['Detail'].default_value=12;a.inputs['Roughness'].default_value=.7;L.new(g.outputs['Object'],a.inputs['Vector'])
    k=N.new('ShaderNodeTexNoise');k.inputs['Scale'].default_value=esc*7;k.inputs['Detail'].default_value=10;L.new(g.outputs['Object'],k.inputs['Vector'])
    r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.62-quanto*.3;r.inputs[2].default_value=.72-quanto*.3;L.new(a.outputs['Fac'],r.inputs[0])
    c=N.new('ShaderNodeValToRGB');c.color_ramp.elements[0].position=.32;c.color_ramp.elements[1].position=.7;c.color_ramp.elements[0].color=(*[x*.35 for x in ferr],1);c.color_ramp.elements[1].color=(*ferr,1);L.new(k.outputs['Fac'],c.inputs[0])
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*base,1);L.new(r.outputs[0],x.inputs[0]);L.new(c.outputs[0],x.inputs[7]);L.new(x.outputs[2],b.inputs['Base Color'])
    i=N.new('ShaderNodeMath');i.operation='MULTIPLY_ADD';L.new(r.outputs[0],i.inputs[0]);i.inputs[1].default_value=-met*.95;i.inputs[2].default_value=met;L.new(i.outputs[0],b.inputs['Metallic'])
    j=N.new('ShaderNodeMath');j.operation='MULTIPLY_ADD';L.new(r.outputs[0],j.inputs[0]);j.inputs[1].default_value=.42;j.inputs[2].default_value=.42;L.new(j.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.02;h=N.new('ShaderNodeMath');h.operation='MULTIPLY';L.new(r.outputs[0],h.inputs[0]);L.new(k.outputs['Fac'],h.inputs[1]);L.new(h.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
def atrito(n,cor,velho=False):# massa da pastilha: composto com partículas de metal
    m=mat(n,cor,0,.82);t,N,L,b=nos(m);g=N.new('ShaderNodeTexCoord');v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=34;L.new(g.outputs['Object'],v.inputs['Vector']);s=N.new('ShaderNodeSeparateColor');L.new(v.outputs['Color'],s.inputs[0])
    r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.90;r.inputs[2].default_value=.93;L.new(s.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Metallic'])
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*cor,1);x.inputs[7].default_value=(.62,.61,.60,1) if not velho else (.20,.17,.15,1);L.new(r.outputs[0],x.inputs[0]);k=N.new('ShaderNodeTexNoise');k.inputs['Scale'].default_value=5;k.inputs['Detail'].default_value=9;L.new(g.outputs['Object'],k.inputs['Vector']);y=N.new('ShaderNodeMix');y.data_type='RGBA';y.blend_type='MULTIPLY';y.inputs[0].default_value=.75;L.new(x.outputs[2],y.inputs[6]);L.new(k.outputs['Fac'],y.inputs[7]);L.new(y.outputs[2],b.inputs['Base Color'])
    q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=48;q.inputs['Detail'].default_value=5;L.new(g.outputs['Object'],q.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.75;bp.inputs['Distance'].default_value=.02;L.new(q.outputs['Fac'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
def setor(n,m,a0,a1,sec,k=26,ch=.0):# extrusão ao longo do arco (graus), seção (r,y)
    S=[]
    for q in range(k):
        a=radians(lerp(a0,a1,q/(k-1)));S.append([(r*cos(a),y,r*sin(a)) for r,y in sec])
    v,f=loft(S);return mesh(n,v,f,m,ang=30)
def texto3d(s,h,m,esp=.02,fonte=None):
    cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.font=bpy.data.fonts.load(fonte or R.FONTE);cu.size=h;cu.extrude=esp;cu.bevel_depth=.006;cu.bevel_resolution=2;cu.align_x='CENTER';cu.align_y='CENTER';o=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(o);me=bpy.data.meshes.new_from_object(o);bpy.data.objects.remove(o);o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);me.materials.clear();me.materials.append(m);return o
# ---------- roda inteira do 1B, limpa, sem as peças de freio; letras da marca nova
def roda_(M):
    tira=('disco','furos','pinca','fundo','play');orig=R.sujar
    # troca as letras do pneu
    src=open(R.__file__).read();src=src.replace('GARAGEM ESPELHO','OFICINA PONTO CERTO').replace("pi/2+.60,.20,.082","pi/2+.78,.20,.082");ns=dict(R.__dict__);ns['sujar']=nada
    i=src.index('def cena():');j=src.index("FONTE='/tmp");exec(src[i:j].replace("bpy.ops.wm.read_factory_settings(use_empty=True)","pass").replace("def sujar",'def _s'),ns);b=set(bpy.data.objects);m=ns['cena']();obs=[]
    for o in [o for o in bpy.data.objects if o not in b]:
        if o.name.split('.')[0] in tira or o.name.startswith('paraf') or o.name.startswith('assento'):bpy.data.objects.remove(o)
        else:obs.append(o)
    for n,c,me,ro in(('usinado',(.80,.80,.82),1,.20),('grafite',(.055,.057,.065),.8,.28)):m[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
    pr=mat('prata',(.60,.61,.64),.95,.27,Coat_Weight=.6,Coat_Roughness=.08)
    for o in obs:
        if o.name.startswith('raio'):o.data.materials[0]=pr
    M.update(m);t=texto3d('PC',.30,M['cromo'],.012);t.rotation_euler=(pi/2,0,0);t.location=(0,-.722,0);obs.append(t);return obs
def porca(M,i):
    p=[];o=lathe('porca',[(0,-.30),(.05,-.30),(.075,-.285),(.082,-.26),(.082,-.02),(.0,-.02)],M['cromo'],seg=6,sm=False);chanfro(o,.008,3,20);f=lathe('flange',[(.082,-.05),(.112,-.045),(.120,-.02),(.085,.05),(.0,.05)],M['cromo'],seg=48,ang=30);return [o,f]
def rosca(M,L_=.62):# prisioneiro com fios de rosca
    p=[(0,-L_),(.035,-L_),(.046,-L_+.02)];y=-L_+.03
    while y<-.02:p+=[(.050,y),(.041,y+.0085)];y+=.017
    p+=[(.052,0),(0,0)];return lathe('prisioneiro',p,M['aco'],seg=32,ang=50)
def disco(M):
    o=lathe('pista1',[(1.02,-.13),(1.93,-.13),(1.945,-.115),(1.945,-.005),(1.93,.01),(1.02,.01),(1.02,-.13)],M['disco'],seg=300,ang=30);o2=lathe('pista2',[(1.02,.17),(1.93,.17),(1.945,.185),(1.945,.295),(1.93,.31),(1.02,.31),(1.02,.17)],M['disco'],seg=300,ang=30)
    v=[];f=[];hv=[];hf=[]
    for i in range(72):# furos passantes
        a=i*2*pi/72;r=(1.20,1.40,1.60,1.80)[i%4]
        n=20;c=len(hv)
        for y in(-.3,.5):
            for q in range(n):b=q*2*pi/n;hv.append((r*cos(a)+.036*cos(b),y,r*sin(a)+.036*sin(b)))
        for q in range(n):hf.append((c+q,c+(q+1)%n,c+n+(q+1)%n,c+n+q))
        hf.append(tuple(range(c,c+n))[::-1]);hf.append(tuple(range(c+n,c+2*n)))
    h=mesh('fu',hv,hf,M['disco'],sm=False)
    for x in(o,o2):corta(x,h);b=x.modifiers.new('b','BEVEL');b.width=.008;b.segments=2;b.limit_method='ANGLE';b.angle_limit=radians(40);aplica(x);plano(x)
    bpy.data.objects.remove(h)
    al=[]
    for i in range(44):# palhetas da ventilação
        a=i*2*pi/44;S=[]
        for q in range(7):
            r=lerp(1.06,1.90,q/6);b=a+.22*(q/6)**1.4;e=V((cos(b),0,sin(b)))*r;tg=V((-sin(b),0,cos(b)))*.020;S.append([tuple(e+tg+V((0,.0,0))),tuple(e-tg),tuple(e-tg+V((0,.18,0))),tuple(e+tg+V((0,.18,0)))])
        c=len(v);vv,ff=loft(S);v+=vv;f+=[tuple(c+x for x in q) for q in ff]
    al=mesh('palhetas',v,f,M['fundido'],ang=30)
    ch=lathe('chapeu',[(.40,-.34),(.40,-.42),(.80,-.42),(.86,-.41),(.885,-.37),(.90,-.10),(.92,-.07),(1.03,-.07),(1.03,.01),(.86,.01),(.83,-.02),(.80,-.34),(.40,-.34)],M['chapeu'],seg=200,ang=35);co=[]
    hv=[];hf=[]
    for i in range(5):# cinco furos por onde passam os prisioneiros do cubo
        a=i*2*pi/5+pi/2;n=36;c=len(hv)
        for y in(-.6,.0):
            for q in range(n):b=q*2*pi/n;hv.append((.49*cos(a)+.072*cos(b),y,.49*sin(a)+.072*sin(b)))
        for q in range(n):hf.append((c+q,c+(q+1)%n,c+n+(q+1)%n,c+n+q))
        hf.append(tuple(range(c,c+n))[::-1]);hf.append(tuple(range(c+n,c+2*n)))
    h=mesh('fuc',hv,hf,M['chapeu'],sm=False)
    import bmesh
    for x in(ch,h):
        bm=bmesh.new();bm.from_mesh(x.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);(bmesh.ops.reverse_faces(bm,faces=bm.faces) if bm.calc_volume(signed=True)<0 else None);print(x.name,'volume',round(bm.calc_volume(signed=True),3),'abertas',sum(1 for e in bm.edges if not e.is_manifold));bm.to_mesh(x.data);bm.free()
    corta(ch,h);aplica(ch);plano(ch);bpy.data.objects.remove(h);print('chapeu: y de',round(min(v.co.y for v in ch.data.vertices),2),'a',round(max(v.co.y for v in ch.data.vertices),2));pf=[]
    for i in range(10):# parafusos que unem chapéu e pista
        a=i*2*pi/10+.2;p=lathe('rebite',[(0,-.115),(.034,-.115),(.040,-.105),(.040,-.05)],M['cromo'],seg=6,sm=False);p.location=(.998*cos(a),-.02,.998*sin(a));pf.append(p)
    return [o,o2,al,ch]+pf
A0,A1=6,66
def pinca(M):
    sec=[(1.23,-.36),(1.20,-.42),(1.20,-.80),(1.34,-.93),(2.02,-.93),(2.27,-.74),(2.30,-.62),(2.30,.80),(2.27,.92),(2.02,1.10),(1.34,1.10),(1.20,.98),(1.20,.58),(1.23,.54),(2.06,.54),(2.06,-.36)]
    b=setor('pinca',M['pinca'],A0,A1,sec,40);am=radians((A0+A1)/2);E=V((cos(am),0,sin(am)));obs=[b]
    # janela na ponte
    c=mesh('jan',*(lambda S:loft(S))([[tuple(E*r+V((-sin(am),0,cos(am)))*w+V((0,y,0))) for w,y in((-.40,-.20),(.40,-.20),(.40,.42),(-.40,.42))] for r in(1.9,2.6)]),M['pinca'],sm=False);corta(b,c)
    bv=chanfro(b,.045,4,35);aplica(b);bpy.data.objects.remove(c);b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons));b.data.set_sharp_from_angle(angle=radians(50))
    for da in(-15,15):# tampas dos pistões (frente)
        a=am+radians(da);x,z=1.66*cos(a),1.66*sin(a);o=lathe('tampap',[(0,-1.02),(.23,-1.02),(.255,-1.00),(.27,-.97),(.27,-.90)],M['pinca'],seg=80,ang=40);o.location=(x,0,z);obs.append(o)
        o=lathe('anelp',[(.12,-1.021),(.13,-1.035),(.165,-1.035),(.175,-1.021)],M['pinca'],seg=60);o.location=(x,0,z);obs.append(o)
        o=lathe('pistao',[(0,.62),(.20,.62),(.20,.44),(.15,.44),(.15,.5),(0,.5)],M['cromo'],seg=70,ang=30);o.location=(x,0,z);obs.append(o)
    for a in(A0+4.5,A1-4.5):
        a=radians(a);o=lathe('paraf',[(0,-1.045),(.055,-1.045),(.062,-1.03),(.062,-.95),(.092,-.945),(.095,-.92),(.095,-.88)],M['cromo'],seg=6,sm=False);o.location=(1.92*cos(a),0,1.92*sin(a));obs.append(o)
    t=texto3d('PONTO CERTO',.165,M['branco'],.012);t.rotation_euler=(pi/2,0,0)
    # curva a palavra ao longo do arco da pinça
    me=t.data;t.rotation_euler=(0,0,0)
    for q in me.vertices:
        x,y,z=q.co;r=2.03-.0+y;a=am-x/2.0;q.co=(r*cos(a),-.905-z-.03,r*sin(a))
    me.update();me.polygons.foreach_set('use_smooth',[False]*len(me.polygons));me.flip_normals();obs.append(t)
    return obs
def suporte(M):# ponte de fixação atrás do disco
    o=setor('sup',M['fundido'],A0-9,A1+9,[(1.02,.62),(1.02,.92),(1.30,.98),(1.30,.62)],34);chanfro(o,.03,3);obs=[o]
    for a in(A0-6,A1+6):a=radians(a);p=lathe('ps',[(0,.50),(.07,.50),(.08,.52),(.08,.60),(.12,.605),(.12,.64)],M['cromo'],seg=6,sm=False);p.location=(1.17*cos(a),0,1.17*sin(a));obs.append(p)
    return obs
def pastilha(M,gasta=False):# deitada no lugar: massa virada para +Y (disco)
    a0,a1=A0+7,A1-7;am=(a0+a1)/2;ap=M['aco_velho' if gasta else 'chapa'];ma=M['massa_velha' if gasta else 'massa'];e=.055 if gasta else .235
    p=setor('chapa',ap,a0-1.5,a1+1.5,[(1.27,-.085),(1.27,0),(1.93,0),(1.93,-.085)],30)
    for s,a in((-1,a0-1.5),(1,a1+1.5)):# orelhas
        q=setor('orelha',ap,a-(2.6 if s<0 else .4),a+(2.6 if s>0 else .4),[(1.50,-.085),(1.50,0),(1.74,0),(1.74,-.085)],5);chanfro(q,.02,3);q.name='orelha';
        if s<0:o1=q
        else:o2=q
    chanfro(p,.018,3);obs=[p,o1,o2]
    for b0,b1 in((a0+.5,am-1.1),(am+1.1,a1-.5)):# dois blocos com canal e chanfro nas pontas
        k=22;S=[]
        for i in range(k):
            t=i/(k-1);g=lerp(b0,b1,t);borda=(b1-g if b1>am+2 else g-b0)/3.4;h=e*(1-.72*(1-min(1,borda))) if not gasta else e*(.62+.38*(t if b1>am+2 else 1-t)*.9+.10*sin(t*17))
            a=radians(g);S.append([(r*cos(a),y,r*sin(a)) for r,y in((1.33,-.004),(1.33,h),(1.87,h),(1.87,-.004))])
        v,f=loft(S);q=mesh('massa',v,f,ma,ang=30);chanfro(q,.012 if not gasta else .006,3);obs.append(q)
    r=[]
    for da in(-9,9):a=radians(am+da);o=lathe('rebite',[(0,-.115),(.05,-.115),(.062,-.10),(.062,-.08)],ap,seg=32);o.location=(1.6*cos(a),0,1.6*sin(a));r.append(o)
    obs+=r
    if not gasta:
        m=setor('calco',M['branco'],a0+6,a1-6,[(1.42,-.090),(1.42,-.084),(1.80,-.084),(1.80,-.090)],20);obs.append(m)
    return obs
def cubo(M):
    f=lathe('flange',[(0,-.50),(.20,-.50),(.23,-.48),(.23,-.42),(.36,-.40),(.37,-.30),(.78,-.30),(.80,-.28),(.80,-.16),(.78,-.14),(.42,-.12),(.40,.2),(.44,.35),(.44,.8),(0,.8)],M['aco'],seg=160,ang=30);t=lathe('tampac',[(0,-.60),(.10,-.60),(.17,-.57),(.20,-.50),(.20,-.45)],M['cromo'],seg=80);obs=[f,t]
    for i in range(5):
        a=i*2*pi/5+pi/2;p=rosca(M);p.location=(.49*cos(a),-.28,.49*sin(a));obs.append(p)
    k=lathe('manga',[(.44,.45),(.62,.48),(.70,.6),(.70,1.05),(.60,1.2),(.46,1.3),(.30,2.2),(.24,2.3),(0,2.3)],M['fundido'],seg=100,ang=35);obs.append(k)
    for an in(100,280):# braços da manga
        S=[]
        for q in range(9):
            t=q/8;r=lerp(.5,1.75,t);w=lerp(.42,.20,smooth(t));a=radians(an);e=V((cos(a),0,sin(a)));g=V((-sin(a),0,cos(a)));y=.85+.35*t;S.append([tuple(e*r+g*(w*cos(b))+V((0,y+.17*sin(b),0))) for b in [j*2*pi/16 for j in range(16)]])
        v,ff=loft(S);obs.append(mesh('braco',v,ff,M['fundido'],ang=50))
    return obs
def tudo():
    bpy.ops.wm.read_factory_settings(use_empty=True);M={};G={}
    ro=roda_(M)
    M['aco']=fundido('aco',(.42,.42,.44),1,.30,60,.10);M['fundido']=fundido('fundido',(.16,.165,.175),.75,.52,24,.5);M['chapeu']=fundido('chapeu',(.045,.047,.053),.8,.36,70,.12)
    M['disco']=riscado(mat('disco',(.56,.56,.58),1,.24),.8);M['pinca']=mat('pinca',LARANJA,.0,.30,Coat_Weight=1.,Coat_Roughness=.05);M['branco']=mat('branco',(.86,.85,.82),0,.35)
    M['chapa']=fundido('chapa',(.018,.019,.022),.2,.30,80,.08);M['massa']=atrito('massa',(.27,.265,.26));M['massa_velha']=atrito('massa_velha',(.055,.047,.042),True);M['aco_velho']=gasto('aco_velho',(.20,.19,.19),(.30,.105,.035),.9,.62)
    G['roda']=grupo('roda',ro)
    for i in range(5):
        a=i*2*pi/5+pi/2;g=G['porca%d'%i]=grupo('porca%d'%i,porca(M,i));g.location=(.49*cos(a),-.585,.49*sin(a))
    G['disco']=grupo('disco',disco(M));G['pinca']=grupo('pinca',pinca(M));G['cubo']=grupo('cubo',cubo(M))
    pf=grupo('past_f',pastilha(M));pf.location=(0,-.37,0);G['past_f']=pf       # massa toca o disco em y=-.13
    pt=grupo('past_t',pastilha(M));pt.scale=(1,-1,1);pt.location=(0,.55,0);G['past_t']=pt
    vf=grupo('velha_f',pastilha(M,True));vf.location=(0,-.19,0);G['velha_f']=vf
    vt=grupo('velha_t',pastilha(M,True));vt.scale=(1,-1,1);vt.location=(0,.37,0);G['velha_t']=vt
    return M,G
def estudio(tint=(1,1,1),forca=.9,hdr='studio_small_08.hdr',rot=0):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST';c.denoising_quality='BALANCED';c.max_bounces=4;c.glossy_bounces=3;c.diffuse_bounces=1;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=5;s.render.film_transparent=True;s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.exposure=-.55;s.render.use_persistent_data=True
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;N=W.node_tree.nodes;L=W.node_tree.links;b=N['Background'];e=N.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(MT+hdr);tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,rot);L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],e.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.name='TINT';mx.inputs[7].default_value=(*tint,1);L.new(e.outputs[0],mx.inputs[6]);L.new(mx.outputs[2],b.inputs[0]);b.inputs[1].default_value=forca
    luz('chave',(-6,-9,8),(0,0,0),(5,5),(1,.97,.93),900);luz('contra',(8,5,5),(0,0,0),(3,8),(.85,.92,1),1100);luz('faixa',(7,-6,-1),(0,0,0),(1.2,9),(1,1,1),420);luz('baixo',(-5,3,-7),(0,0,0),(6,3),(1,.55,.35),380)
    d=bpy.data.cameras.new('c');d.sensor_fit='HORIZONTAL';o=bpy.data.objects.new('c',d);bpy.context.collection.objects.link(o);s.camera=o;return o
def mira(c,p,al,le=70,giro=0):
    c.location=p;c.rotation_euler=((V(al)-V(p)).to_track_quat('-Z','Y')@Matrix.Rotation(giro,4,'Y').to_quaternion() if 0 else (V(al)-V(p)).to_track_quat('-Z','Y')).to_euler();c.data.lens=le
