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
        i=b.inputs['Base Color'];h=T.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.42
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
F,LD,AR=fone((.038,.036,.042),(.018,.016,.019))
def bs(n):return bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs
b_=bs('corpo');b_['Metallic'].default_value=.9;b_['Roughness'].default_value=.36;b_['Coat Weight'].default_value=0
for n in('aluminio','escovado'):b_=bs(n);b_['Base Color'].default_value=(.80,.66,.50,1);b_['Metallic'].default_value=1;b_['Roughness'].default_value=.17 if n=='aluminio' else .30
b_=bs('couro');b_['Roughness'].default_value=.46;b_['Coat Weight'].default_value=.10;b_['Sheen Weight'].default_value=.05
for n in bpy.data.materials['couro'].node_tree.nodes:
    if n.type=='TEX_VORONOI':n.inputs['Scale'].default_value=150
    if n.type=='BUMP':n.inputs['Strength'].default_value=.16
bs('cone')['Base Color'].default_value=(.014,.012,.014,1);bs('placa')['Base Color'].default_value=(.010,.009,.011,1)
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
pm=mat('parede',(.5,.5,.5),.85);PA.data.materials.append(pm);T=pm.node_tree;ge=T.nodes.new('ShaderNodeNewGeometry');T.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.030,.027,.027,1);n_=tex(pm,'ShaderNodeTexNoise',4,Detail=10,Roughness=.72);rel(pm,n_.outputs[0],.30,.05)
ALN=[((-3.6,.6,.6),(0,-.5,.1),.5,620,(1,.86,.70),5.),((3.6,.8,.4),(0,-.5,.0),.4,520,(1,.92,.84),5.),((0,.2,4.4),(0,-.6,0),2.4,420,(1,.94,.88),1.1),((-2.8,-6.4,2.2),(0,-1.5,0),1.0,170,(1,.97,.94),4.),((3.4,-5.2,-1.2),(0,-1.5,-.3),.6,90,(1,.86,.70),3.5)]
KS=[(area(a,b,c,e,q,t),e) for a,b,c,e,q,t in ALN]
_nc=bpy.data.collections.new('lk');[_nc.objects.link(o) for o in s.objects if o.type=='MESH' and o is not PA]
for _o,_ in KS:_o.light_linking.receiver_collection=_nc;_o.visible_camera=False
_d=bpy.data.lights.new('h','SPOT');_d.energy=3800;_d.color=(1,.90,.80);_d.spot_size=math.radians(70);_d.spot_blend=1.;_d.shadow_soft_size=.6;HA=bpy.data.objects.new('h',_d);s.collection.objects.link(HA);HA.location=(0,-6,2.5);HA.rotation_euler=(V((0,5,.0))-V((0,-6,2.5))).to_track_quat('-Z','Y').to_euler();_pc=bpy.data.collections.new('lp');_pc.objects.link(PA);HA.light_linking.receiver_collection=_pc
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.62,.68,1);w.node_tree.nodes['Background'].inputs[1].default_value=.015
# ---------- letras: cada letra e uma peca
FO=bpy.data.fonts.load('/tmp/claude-0/s/699197924864/scratchpad/bm/fo/inter-tight-500-normal.ttf')
lm=bpy.data.materials.new('txt');lm.use_nodes=True;_q=lm.node_tree.nodes['Principled BSDF'].inputs;_q['Base Color'].default_value=(0,0,0,1);_q['Emission Color'].default_value=(.93,.88,.80,1);_q['Emission Strength'].default_value=1.75;_q['Specular IOR Level'].default_value=0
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
        d=bpy.data.curves.new(ch,'FONT');d.body=ch;d.font=FO;d.size=tam;d.resolution_u=24;d.materials.append(m);q=bpy.data.objects.new('L_'+ch,d);q.visible_shadow=False;s.collection.objects.link(q);bpy.context.view_layer.update();cx=(q.bound_box[0][0]+q.bound_box[6][0])/2;cy=(q.bound_box[0][1]+q.bound_box[6][1])/2
        e=bpy.data.objects.new('E_'+ch,None);s.collection.objects.link(e);q.parent=e;q.location=(-cx,-cy,0);e.rotation_euler=(math.pi/2,0,0);r.append((e,V((x+a0+cx,y,z+cy)),q))
    bpy.data.objects.remove(o);return r
W1=letras('O mundo é',.42,0,.70,1.0,lm);W2=letras('barulho',1.16,0,-.22,1.0,lm)
W5=letras('Coloca',1.16,0,-.22,1.0,lm)
rg=random.Random(5);VO={id(e):(V((rg.uniform(-1,1),rg.uniform(-1.6,-.2),rg.uniform(-.7,1))),V((rg.uniform(-4,4),rg.uniform(-4,4),rg.uniform(-4,4)))) for e,_,_ in W1+W2}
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
for so_,a_,b_ in COR:so_.default_value=a_
def monta(f):
    cenaA(f)
    if f<41:F.scale=(.0001,)*3;F.keyframe_insert('scale',frame=f)
    lz=mx(1.,.55,ease(L(f,T0-3,T0+5)))*mx(.75,1.,ease(L(f,0,6)))
    for o,e in KS:o.data.energy=e*lz;o.data.keyframe_insert('energy',frame=f)
    HA.data.energy=3800*mx(1.,.6,ease(L(f,T0-3,T0+5)));HA.data.keyframe_insert('energy',frame=f)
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
