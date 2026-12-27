import bpy,math,sys,os,time,random,mathutils as M
A_='/tmp/claude-0/s/699197924864/scratchpad/bm/';sys.path.insert(0,A_);from fone2 import *
out,esc,am=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);FR=[int(x) for x in sys.argv[4:]]
s=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
N=180;T0,T1=60,84;FIM=660                                   # fecha no ouvido / entra a musica
L=lambda f,a,b:min(1,max(0,(f-a)/(b-a)));ease=lambda t:t*t*(3-2*t);eo=lambda t:1-(1-t)**3;ei=lambda t:t**3;mx=lambda a,b,k:a+(b-a)*k
def back(t,k=1.6):t-=1;return t*t*((k+1)*t+k)+1
# ---------- cor do mundo: 0 cinza, 1 colorido
COR=[]                                              # (soquete, quando=0, quando=1)
TINTA=[]
def cinza(m,sat=1.12,cor=None,f=1.,lim=(.25,.45)):
    T=m.node_tree;p=[n for n in T.nodes if n.type=='BSDF_PRINCIPLED']
    for b in p:
        i=b.inputs['Base Color'];h=T.nodes.new('ShaderNodeHueSaturation')
        if i.is_linked:src=i.links[0].from_socket;T.links.new(src,h.inputs['Color'])
        else:h.inputs['Color'].default_value=i.default_value;src=None
        COR.append((h.inputs['Saturation'],0.03,sat));o_=h.outputs[0]
        if cor and src:
            sp=T.nodes.new('ShaderNodeSeparateColor');sp.mode='HSV';T.links.new(src,sp.inputs[0]);mr=T.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs['From Min'].default_value=lim[0];mr.inputs['From Max'].default_value=lim[1];T.links.new(sp.outputs[1],mr.inputs['Value'])
            ml=T.nodes.new('ShaderNodeMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=0;T.links.new(mr.outputs[0],ml.inputs[0]);COR.append((ml.inputs[1],0.,f))
            vm=T.nodes.new('ShaderNodeMath');vm.operation='MULTIPLY_ADD';vm.inputs[1].default_value=.9;vm.inputs[2].default_value=.35;T.links.new(sp.outputs[2],vm.inputs[0])
            c2=T.nodes.new('ShaderNodeVectorMath');c2.operation='SCALE';c2.inputs[0].default_value=cor;T.links.new(vm.outputs[0],c2.inputs['Scale'])
            mi=T.nodes.new('ShaderNodeMix');mi.data_type='RGBA';T.links.new(ml.outputs[0],mi.inputs['Factor']);T.links.new(o_,mi.inputs[6]);T.links.new(c2.outputs[0],mi.inputs[7]);o_=mi.outputs[2]
        T.links.new(o_,i)
VERM,VINHO,CORAL,VIOL,NOITE,CREME=(.60,.036,.009),(.085,.0035,.016),(.78,.085,.13),(.17,.022,.52),(.034,.004,.092),(.86,.79,.66)
PINT={'alarm_clock_01':(CORAL,1.,(.22,.38)),'Megaphone_01':((.20,.055,.80),1.,(.35,.6)),'brass_pan_01':((1.0,.36,.24),.7,(.1,.4)),'cross_pein_hammer':((.36,.02,.06),.8,(.2,.4)),'Drill_01':((.20,.055,.80),1.,(.35,.6))}
def obj(n,alto,rot=(0,0,0)):
    a0=set(s.objects);bpy.ops.import_scene.gltf(filepath=A_+f'a/{n}_2k/{n}.gltf');NO=[o for o in s.objects if o not in a0];rz=bpy.data.objects.new(n+'_i',None);ex=bpy.data.objects.new(n,None);s.collection.objects.link(rz);s.collection.objects.link(ex);rz.parent=ex
    for o in NO:
        if o.parent is None:o.parent=rz
    rz.rotation_euler=[math.radians(x) for x in rot];bpy.context.view_layer.update();ME=[o for o in NO if o.type=='MESH'];q=[o.matrix_world@V(c) for o in ME for c in o.bound_box]
    mi=V([min(p[i] for p in q) for i in range(3)]);ma=V([max(p[i] for p in q) for i in range(3)]);k=alto/max(ma-mi);rz.scale=(k,)*3;rz.location=-(mi+ma)/2*k
    for m in {m for o in ME for m in o.data.materials if m}:
        if m.name.endswith('_Glass'):
            T_=m.node_tree;t0=T_.nodes.new('ShaderNodeBsdfTransparent');g0=T_.nodes.new('ShaderNodeBsdfGlossy');g0.inputs['Roughness'].default_value=.05;x0=T_.nodes.new('ShaderNodeMixShader');x0.inputs[0].default_value=.05;T_.links.new(t0.outputs[0],x0.inputs[1]);T_.links.new(g0.outputs[0],x0.inputs[2]);T_.links.new(x0.outputs[0],[q for q in T_.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
        else:cinza(m,1.0,*PINT[n])
    return ex
O={'alarme':obj('alarm_clock_01',1.0),'mega':obj('Megaphone_01',1.15),'panela':obj('brass_pan_01',1.45),'martelo':obj('cross_pein_hammer',1.15),'furadeira':obj('Drill_01',1.25)}
if os.environ.get('PROVA'):
    pass
F,LD,AR=fone()
for o_ in s.objects:
    q_=o_
    while q_.parent:q_=q_.parent
    if q_ is O['alarme']:o_.visible_shadow=False
# ---------- luz e parede
def area(loc,alvo,tam,e,cor=(1,1,1),ty=None):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.color=cor;d.size=tam
    if ty:d.shape='RECTANGLE';d.size_y=ty
    o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
bpy.ops.mesh.primitive_plane_add(size=1);PA=bpy.context.object;PA.scale=(26,26,1);PA.location=(0,5.0,0);PA.rotation_euler=(math.pi/2,0,0)
pm=mat('parede',(.5,.5,.5),.85);PA.data.materials.append(pm);T=pm.node_tree;ge=T.nodes.new('ShaderNodeNewGeometry');vs=T.nodes.new('ShaderNodeVectorMath');vs.operation='DISTANCE';vs.inputs[1].default_value=(0,5.0,-.2);T.links.new(ge.outputs['Position'],vs.inputs[0])
ma=T.nodes.new('ShaderNodeMapRange');ma.interpolation_type='SMOOTHSTEP';T.links.new(vs.outputs['Value'],ma.inputs['Value']);ma.inputs['To Min'].default_value=1;ma.inputs['To Max'].default_value=0
def no(t,**k):
    n=T.nodes.new(t)
    for q,v in k.items():setattr(n,q,v)
    return n
def mix(f,a,b):
    n=no('ShaderNodeMix',data_type='RGBA')
    for i,v in((0,f),(6,a),(7,b)):
        if isinstance(v,(tuple,float,int)):n.inputs[i].default_value=v if i==0 else (*v[:3],1)
        else:T.links.new(v,n.inputs[i])
    return n.outputs[2],n
def mt(op,a,b=None,c=None):
    n=no('ShaderNodeMath',operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None:continue
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        else:T.links.new(v,n.inputs[i])
    return n.outputs[0],n
sx=no('ShaderNodeSeparateXYZ');T.links.new(ge.outputs['Position'],sx.inputs[0])
ms=no('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');T.links.new(sx.outputs[0],ms.inputs['Value']);ms.inputs['From Min'].default_value=-.5;ms.inputs['From Max'].default_value=.5
DIV,_=mix(ms.outputs[0],VINHO,CORAL)                 # metade vinho, metade coral
da=no('ShaderNodeVectorMath',operation='DISTANCE');da.inputs[1].default_value=(0,5.,-.35);T.links.new(ge.outputs['Position'],da.inputs[0])
qf,FASE=mt('SUBTRACT',da.outputs['Value'],0.);q2,_=mt('DIVIDE',qf,4*.95);q3,_=mt('FRACT',q2);cr=no('ShaderNodeValToRGB');T.links.new(q3,cr.inputs[0]);cr.color_ramp.interpolation='CONSTANT';EL=cr.color_ramp.elements
while len(EL)>1:EL.remove(EL[-1])
EL[0].position=0;EL[0].color=(*VERM,1)
for i,c in enumerate((VINHO,CORAL,VIOL)):e=EL.new((i+1)/4);e.color=(*c,1)
LADO=[]
for _i in range(2):
    m1,n1=mix(0.,(.072,.077,.087),DIV);m2,n2=mix(0.,m1,cr.outputs[0]);LADO.append((m2,n1,n2))
MF,_=mix(ma.outputs[0],LADO[0][0],LADO[1][0]);T.links.new(MF,T.nodes['Principled BSDF'].inputs['Base Color'])
n_=tex(pm,'ShaderNodeTexNoise',14,Detail=8,Roughness=.65);rel(pm,n_.outputs[0],.35,.05)
OND=[]                                              # onda de som em relevo: uma por lado
for _x in(-1,1):
    d_=no('ShaderNodeVectorMath',operation='DISTANCE');d_.inputs[1].default_value=(_x*1.55,5.,-1.35);T.links.new(ge.outputs['Position'],d_.inputs[0]);a1,_=mt('MULTIPLY',d_.outputs['Value'],11.);a2,NF_=mt('SUBTRACT',a1,0.);a3,_=mt('SINE',a2);a4,_=mt('MULTIPLY',d_.outputs['Value'],-.42);a5,_=mt('EXPONENT',a4);a6,_=mt('MULTIPLY',a3,a5);a7,NA_=mt('MULTIPLY',a6,0.);rel(pm,a7,1.,.16);OND.append((NF_,NA_))
K1=area((-3.6,-3.4,4.2),(0,-.2,.1),1.5,520);K2=area((3.9,-.2,.9),(0,-.3,-.1),.7,330,(1,.93,.84),4.);K3=area((0,2.9,4.4),(0,0,.4),2.2,300);K4=area((-3.2,1.6,-2.4),(0,-.4,-.4),1.6,190,(.86,.92,1));K6=area((-1.3,-7.6,1.6),(0,-2,.2),1.6,75);K5=area((0,2.2,-.5),(0,5.,-.1),1.2,170)
K7=area((-1.4,-10.5,1.3),(0,0,-.3),4.5,0);w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.62,.68,1);w.node_tree.nodes['Background'].inputs[1].default_value=.10
# ---------- letras: cada letra e uma peca
FO=bpy.data.fonts.load('/tmp/claude-0/s/699197924864/scratchpad/us/fo/montserrat-800-normal.ttf')
lm=mat('letra1',(.86,.85,.83),.36,0,.3);l2=mat('letra2',(.90,.85,.76),.36,0,.3)
def letras(t,tam,x0,z,y,m,cen=True):
    c=bpy.data.curves.new('m','FONT');c.body=t;c.font=FO;c.size=tam;o=bpy.data.objects.new('m',c);s.collection.objects.link(o);bpy.context.view_layer.update();lt=o.dimensions.x
    r=[];x=x0-lt/2 if cen else x0
    for i,ch in enumerate(t):
        c.body=t[:i] or ' ';bpy.context.view_layer.update()
        # avanco real ate a letra i: mede com um ponto de apoio
        def av(tx):
            c.body=tx+'|';bpy.context.view_layer.update();b=max(v[0] for v in o.bound_box);c.body='|';bpy.context.view_layer.update();return b-max(v[0] for v in o.bound_box)
        a0=av(t[:i]) if i else 0.
        if ch==' ':continue
        d=bpy.data.curves.new(ch,'FONT');d.body=ch;d.font=FO;d.size=tam;d.extrude=tam*.10;d.bevel_depth=tam*.012;d.bevel_resolution=3;d.resolution_u=24;d.materials.append(m);q=bpy.data.objects.new('L_'+ch,d);s.collection.objects.link(q);bpy.context.view_layer.update();cx=(q.bound_box[0][0]+q.bound_box[6][0])/2;cy=(q.bound_box[0][1]+q.bound_box[6][1])/2
        e=bpy.data.objects.new('E_'+ch,None);s.collection.objects.link(e);q.parent=e;q.location=(-cx,-cy,0);e.rotation_euler=(math.pi/2,0,0);r.append((e,V((x+a0+cx,y,z+cy)),q))
    bpy.data.objects.remove(o);return r
W1=letras('O mundo é',.44,-1.62,.56,1.0,lm,False);W2=letras('barulho.',.86,-1.66,-.22,1.0,lm,False)
W3=letras('Agora é',.44,-1.66,2.38,1.3,l2,False);W4=letras('música.',.97,-1.72,1.52,1.3,l2,False);W5=letras('Coloca.',.86,0,-.22,1.0,lm)
rg=random.Random(5);VO={id(e):(V((rg.uniform(-1,1),rg.uniform(-1.6,-.2),rg.uniform(-.7,1))),V((rg.uniform(-4,4),rg.uniform(-4,4),rg.uniform(-4,4)))) for e,_,_ in W1+W2}
cl=mat('letra3',(.88,.82,.72),.36,0,.3)
W6=letras('Rock.',.52,-.78,-2.02,-.55,cl);W7=letras('Samba.',.46,.78,-2.00,-.55,cl);W8=letras('Eletrônica.',.62,0,2.66,1.3,cl);W9=letras('Remix.',1.12,0,1.72,1.3,cl)
WA=letras('Esse fone',.50,-1.66,2.42,1.3,cl,False);WB=letras('não existe.',.50,-1.66,1.86,1.3,cl,False);WC=letras('O comercial, sim.',.46,-1.66,1.24,1.3,cl,False);WD=letras('@vitorantonio.edita',.225,0,-2.30,1.3,cl);WE=letras('Orçamento na DM',.30,0,-2.76,1.3,cl)
PAL=[(WX,a,b) for WX,a,b in((W3,85,166),(W4,95,166),(W6,182,226),(W7,230,274),(W8,326,418),(W9,468,560),(WA,566,999),(WB,572,999),(WC,590,999),(WD,618,999),(WE,626,999))]
LWG=2.15;bpy.ops.mesh.primitive_plane_add(size=1);LG=bpy.context.object;LG.scale=(LWG,LWG*210/1731,1);LG.rotation_euler=(math.pi/2,0,0);LG.location=(0,1.3,-1.80)
gm=bpy.data.materials.new('logo');gm.use_nodes=True;gn=gm.node_tree.nodes;gk=gm.node_tree.links;[gn.remove(n) for n in list(gn) if n.type!='OUTPUT_MATERIAL'];g0=gn[0]
gi_=gn.new('ShaderNodeTexImage');gi_.image=bpy.data.images.load(A_+'a/logo.png');gi_.interpolation='Cubic';gi_.extension='CLIP';ge_=gn.new('ShaderNodeEmission');gt=gn.new('ShaderNodeBsdfTransparent');gx_=gn.new('ShaderNodeMixShader');gf=gn.new('ShaderNodeMath');gf.operation='MULTIPLY'
gk.new(gi_.outputs['Color'],ge_.inputs[0]);gk.new(gi_.outputs['Alpha'],gf.inputs[0]);gk.new(gf.outputs[0],gx_.inputs[0]);gk.new(gt.outputs[0],gx_.inputs[1]);gk.new(ge_.outputs[0],gx_.inputs[2]);gk.new(gx_.outputs[0],g0.inputs[0]);LG.data.materials.append(gm)
# ---------- caminhos: (quadro, posicao, rotacao em graus)
KY={
'alarme':[(-6,(.9,-5.2,.2),(10,30,-50)),(1,(.12,-3.7,.55),(4,-8,-8)),(10,(-.55,-1.6,1.25),(0,10,14)),(18,(-1.0,-.2,1.75),(0,-6,10)),(46,(-1.06,-.4,1.68),(4,8,18)),(60,(-1.0,-1.6,1.45),(10,-14,30))],
'mega':[(4,(2.6,-5.0,-1.6),(0,40,60)),(13,(.62,-3.0,-.95),(4,-6,8)),(17,(.72,-2.5,-1.05),(8,-10,14)),(26,(1.02,-.5,-1.55),(0,6,24)),(46,(1.0,-.7,-1.5),(-4,-6,16)),(60,(.95,-1.9,-1.25),(-12,12,0))],
'panela':[(16,(-2.8,-4.2,-2.2),(60,0,-60)),(25,(-.55,-2.6,-1.05),(82,0,20)),(29,(-.70,-2.2,-1.22),(98,8,34)),(38,(-1.0,-.6,-1.75),(84,-6,46)),(47,(-.98,-.8,-1.7),(90,4,60)),(60,(-.92,-1.9,-1.35),(110,16,80))],
'martelo':[(17,(1.4,-4.6,.6),(0,-150,0)),(23,(.35,-2.8,-.35),(0,-95,0)),(26,(-.02,-2.65,-.92),(0,-28,0)),(31,(.25,-2.2,-.55),(0,-70,20)),(40,(.15,-.5,-2.15),(0,-60,50)),(60,(.10,-1.7,-1.75),(20,-20,90))],
'furadeira':[(27,(2.4,-4.4,2.6),(-30,30,-60)),(35,(.62,-2.7,.98),(0,-8,-10)),(40,(.80,-1.8,1.25),(0,7,-14)),(48,(1.02,-.5,1.72),(4,-5,-16)),(60,(.95,-1.7,1.42),(12,10,-34))]}
FI={'alarme':((-1.14,-.9,.40),(6,10,22)),'furadeira':((1.42,.15,.46),(0,36,-6)),'panela':((-.92,-1.7,-1.62),(74,-16,20)),'mega':((1.02,-1.2,-1.72),(8,-12,34)),'martelo':((.16,-2.1,-1.72),(0,-58,14))}
# batidas da musica: quem toca onde (quadro relativo a T1, 12 por tempo)
TOCA={'martelo':(0,24,30,48,72,78),'panela':(12,36,60,84),'alarme':(6,18,30,42,54,66,78),'mega':(24,48,72),'furadeira':(33,36,39,57)}
def cam_t(f):                                      # tempo do mundo: congela depois que o fone entra
    if f<=T0-2:return f
    u=f-(T0-2);return T0-2+3.2*(1-math.exp(-u/2.6))+.05*u
def herm(K,t):
    if t<=K[0][0]:return V(K[0][1]),V(K[0][2])
    if t>=K[-1][0]:
        a,b=K[-2],K[-1];d=(t-b[0])/(b[0]-a[0]);return V(b[1])+(V(b[1])-V(a[1]))*d*.8,V(b[2])+(V(b[2])-V(a[2]))*d*.8
    for i in range(len(K)-1):
        if K[i][0]<=t<K[i+1][0]:break
    a,b=K[i],K[i+1];h=b[0]-a[0];u=(t-a[0])/h;r=[]
    for j in(1,2):
        p0,p1=V(a[j]),V(b[j]);m0=(p1-V(K[i-1][j]))/(b[0]-K[i-1][0])*h if i else (p1-p0);m1=(V(K[i+2][j])-p0)/(K[i+2][0]-a[0])*h if i+2<len(K) else (p1-p0)*.4
        r.append((2*u**3-3*u*u+1)*p0+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*p1+(u**3-u*u)*m1)
    return r
puls=lambda x,q=4.:0 if x<0 else math.exp(-x/q)
cd=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',cd);s.collection.objects.link(C);s.camera=C;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=28;cd.clip_start=.02
GOL=(1,14,26,36)                                   # golpes dos barulhos
def cenaA(f):
    t=cam_t(f);m=f>=T1;g=f-T1
    # camera
    tr=V((0,0,0))
    for q,a in[(b,.05) for b in GOL]+[(T0,.07),(T1,.06)]:
        if f>=q:d=a*math.exp(-(f-q)/3.2);tr+=V((d*math.sin(f*2.6+q),0,d*math.cos(f*3.1+q)))
    yc=mx(-7.15,-6.7,ease(L(f,0,58)));yc=mx(yc,-6.15,ease(L(f,T0,T1-1))) if f<T1 else mx(-6.15,-7.35,eo(L(f,T1,T1+14)))+.25*L(f,T1+14,N)
    C.location=V((0,yc,0))+tr*.5;C.rotation_euler=((V((0,2,0))+tr)-C.location).to_track_quat('-Z','Y').to_euler();C.rotation_euler.rotate_axis('Z',math.radians(1.6*math.sin(f*.09)) if f<T1 else 0)
    # fone
    if f<T1:
        a=herm([(40,(0,1.6,5.2),(-30,0,40)),(47,(0,-.4,1.3),(-12,0,10)),(52,(0,-2.7,.44),(-4,0,-2)),(56,(0,-4.35,.50),(0,0,0)),(60,(0,-4.55,.50),(0,0,0))],f) if f<T0 else (V((0,mx(-4.55,yc+.9,ei(L(f,T0+1,T0+4))),.50)),V((0,0,0)));p,r=a
    else:
        k=eo(L(g,0,9));k+=.05*math.sin(math.pi*L(g,6,16));bt=sum(puls(g-b,3.5) for b in(0,24,48));p=V((0,mx(-6.0,-.55,k),mx(.50,-.30,k)-.03*bt));r=V((4,0,mx(0,-42,back(L(g,1,15)))+24*ease(L(g,8,66))))
    F.location=p;F.rotation_euler=[math.radians(x) for x in r];F.scale=(1,)*3 if f<T1 else (1.04+.05*bt,)*3
    ab=(9*math.exp(-abs(f-55)/5.) if f<T1 else 7*math.exp(-g/4.)*math.cos(g*.9))
    if f<T1:
        ap=mx(0,.045,ease(L(f,48,55)));ap=mx(ap,-.14,ei(L(f,56,60))) if f<=T0 else -.14+.035*math.sin((f-T0)*1.5)*math.exp(-(f-T0)/2.)
        gx=.735+ap
    else:gx=.735+.012*ab
    for (gr,_),sg in zip(LD,(1,-1)):gr.rotation_euler=(0,math.radians(sg*(7+0)),math.radians(sg*-6));gr.location=(sg*gx,0,-.52)
    # objetos
    for i,(n,o) in enumerate(O.items()):
        if not m:
            p,r=herm(KY[n],t);viv=1 if f<T0-1 else 0;fr={'alarme':1.,'furadeira':.8}.get(n,.0);j=.022*fr*viv*(1 if f>=KY[n][1][0]-4 else 0)
            p=p+V((j*math.sin(f*2.9+i),0,j*math.cos(f*3.7+i)));r=r+V((0,0,0))+V((0,j*180*math.sin(f*3.3+i),0));e=1.
            for q,k in((14,'mega'),(26,'panela')):
                if n==k and f>=q:e*=1+.16*math.exp(-(f-q)/2.6)*math.cos((f-q)*1.1)
        else:
            q0,r0=herm(KY[n],cam_t(T1));p1,r1=FI[n];k=back(L(g,0,11),1.2);p=q0.lerp(V(p1),k);r=V(r0).lerp(V(r1),k);b=[g-x for x in TOCA[n] if g>=x];x=min(b) if b else 99;d=math.exp(-x/3.6)*math.cos(x*.85) if b else 0;e=1+.20*d
            p=p+V((0,-.34*d,.14*d if n!='martelo' else 0));r=r+V((0,(34 if n=='martelo' else 13*(-1)**i)*d,0))
            fl=.035*math.sin(g*.10+i*1.7);an=math.radians(mx(-9,7,L(g,0,60)));p=M.Matrix.Rotation(an,3,'Z')@(p-V((0,-.3,0)))+V((0,-.3,fl))
        o.location=p;o.rotation_euler=[math.radians(x) for x in r];o.scale=(e,)*3
    # letras
    for gi,W in enumerate((W1,W2)):
        for i,(e,b,q) in enumerate(W):
            if gi==0:k=back(L(f,-3+i*.6,4+i*.6),2.);v=f>=-2+i*.6 and f<T1+4
            else:k=back(L(f,13+i*.45,18+i*.45),2.6);v=f>=13+i*.45 and f<T1+4
            p=b.copy();r=V((90,0,0))
            for h in GOL:
                if f>=h and f<48:z=math.exp(-(f-h)/2.8);p+=V((.018*z*math.sin(h+i*2.1+f),0,.09*z*math.cos(h*3+i*1.7)));r+=V((0,0,14*z*math.sin(h+i*2.7)))
            tt=t-49-abs(b.x)*1.2
            if tt>0:ve,sp=VO[id(e)];sz=1 if (i+gi)%2 else -1;dr=V((b.x*.55+ve.x*.3,ve.y*.55,sz*(1.05+.5*abs(ve.z)))).normalized();dd=2.6*(1-math.exp(-tt/9.));dd+=.9*max(0,f-T1+1);p+=V((dr.x*dd*.75,dr.y*dd,dr.z*dd));r+=sp*tt*5
            e.location=p;e.rotation_euler=[math.radians(x) for x in r];e.scale=(max(.001,k),)*3;q.hide_render=not v;q.keyframe_insert('hide_render',frame=f)
    for i,(e,b,q) in enumerate(W5):
        a=50+i*.7;k=back(L(f,a,a+6),2.);g_=max(0,f-T1+1);v=f>=a and f<T1+5;e.location=b+V((b.x*.55*g_+(.12*g_ if i%2 else -.12*g_),-.55*g_-.012*max(0,min(f,T1)-56),(.45 if i%2 else -.45)*g_));e.rotation_euler=(math.radians(90-(1-min(1,k))*60),0,0);e.scale=(max(.001,k),)*3;q.hide_render=not v;q.keyframe_insert('hide_render',frame=f)
    for o in[C,F]+[x for x,_ in LD]+list(O.values())+[e for W in(W1,W2,W5) for e,_,_ in W]:
        for q in('location','rotation_euler','scale'):o.keyframe_insert(q,frame=f)
exec(open(A_+'parteB.py').read())
a,b=min(FR)-1,max(FR)+1
for f in range(a,b+1):monta(f)
for ac in bpy.data.actions:
    for la in ac.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR' if 'hide' not in fc.data_path else 'CONSTANT'
                    if 'rotation_euler' not in fc.data_path:pass
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_prefilter='ACCURATE' if esc>60 else 'FAST';s.cycles.max_bounces=4;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03 if esc>60 else .1;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=esc;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';r.image_settings.color_depth='16' if esc>60 else '8'
r.use_motion_blur=True;r.motion_blur_shutter=.3;s.render.fps=24;r.use_persistent_data=True
os.makedirs(A_+out,exist_ok=True)
for f in FR:
    p=f'{A_}{out}/{f:04d}.png'
    if os.path.exists(p):continue
    t=time.time();s.frame_set(f);r.filepath=p;bpy.ops.render.render(write_still=True);print('Q',f,'%.1fs'%(time.time()-t),file=sys.stderr,flush=True)
