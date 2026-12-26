# cena.py N saida escala amostras   -> 3 quadros do teste da cortina
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Euler
A=os.path.dirname(os.path.abspath(__file__));Q=int(sys.argv[1]);OUT=sys.argv[2];ESC=int(sys.argv[3]);AM=int(sys.argv[4])
bpy.ops.wm.open_mainfile(filepath=f'{A}/p{Q}.blend');S=bpy.context.scene;C=S.collection;D=bpy.data;rng=np.random.default_rng(7)
ID=[0]
def lig(o,i):C.objects.link(o) if o.name not in C.objects else None;o.pass_index=i;return o
def mat(n,cor,rug=.8,trans=0,var=.12,esc=6,bump=0,emis=0,alonga=(1,1,1)):
    m=D.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=rug;b.inputs['Specular IOR Level'].default_value=.25
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=alonga;L.new(tc.outputs['Object'],mp.inputs[0]);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=esc;t.inputs['Detail'].default_value=6;L.new(mp.outputs[0],t.inputs[0])
    r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;c=np.array(cor);r.color_ramp.elements[0].color=(*np.clip(c*(1-var*2)*np.array([.95,.95,1.1]),0,1),1);r.color_ramp.elements[1].color=(*np.clip(c*(1+var*1.6),0,1),1);L.new(t.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
    if bump:bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;L.new(t.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    if trans:
        tr=N.new('ShaderNodeBsdfTranslucent');L.new(r.outputs[0],tr.inputs[0]);mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=trans;L.new(b.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0])
    return m
def poe(o,m):o.data.materials.clear();o.data.materials.append(m)
def caixa(n,a,b,m,i=2):
    a,b=np.minimum(a,b),np.maximum(a,b);v=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]
    me=D.meshes.new(n);me.from_pydata([tuple(map(float,p)) for p in v],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o=D.objects.new(n,me);lig(o,i);poe(o,m);bv=o.modifiers.new('b','BEVEL');bv.width=.006;bv.segments=2;return o
def grade(n,P,m,i,suave=True):
    a,b=P.shape[:2];me=D.meshes.new(n);f=[(r*b+c,r*b+c+1,(r+1)*b+c+1,(r+1)*b+c) for r in range(a-1) for c in range(b-1)];me.from_pydata(P.reshape(-1,3).tolist(),[],f);me.polygons.foreach_set('use_smooth',[suave]*len(f));o=D.objects.new(n,me);lig(o,i);poe(o,m);return o
# ---------- pessoa
for n,c,k in(('camisa',(.20,.075,.50),.5),('calca',(.055,.06,.10),0),('cabelo',(.030,.020,.022),0)):poe(D.objects[n],mat(n,c,.85,trans=.12 if n=='camisa' else 0,var=.10,esc=9))
co=D.objects['corpo'];co.data.materials[0]=mat('pele2',(.62,.34,.21),.6,var=.06);co.data.materials[1]=D.materials['cabelo']
PX,PY={1:(-.12,-.62),2:(-.16,-.62),3:(-.05,1.2)}[Q]
for n,i in(('camisa',10),('calca',11),('cabelo',12),('corpo',13)):o=D.objects[n];o.location=(PX,PY,0);o.pass_index=i
# ---------- cortina: pregas verticais que podem virar campo
linho=mat('linho',(.72,.46,.17),.9,trans=.42,var=.10,esc=14,alonga=(1,1,.15))
def cortina(n,x_top,x_mao,x_base,zmao,lado,pregas=9,derrama=0,sem=0):
    # borda interna segue a mao; borda externa fica no trilho. derrama: metros de tecido que correm pelo chao para a camera
    r=np.random.default_rng(sem);fx=1.16*lado;nu=pregas*22;zt=2.70;nz=110;nd=int(90*(derrama>0));P=np.zeros((nz+nd,nu,3));am=r.uniform(.7,1.25,pregas+2);fs=r.uniform(-.35,.35,pregas+2)
    u=np.linspace(0,1,nu)
    for k in range(nz+nd):
        if k<nz:z=zt*(1-k/(nz-1))**1.0;y=0;s=0
        else:s=(k-nz+1)/nd*derrama;z=0;y=-s
        if derrama:   # curva suave parede -> chao
            R=.45
            if k<nz:
                z0=zt*(1-k/(nz-1));z=z0
                if z0<R:a=(1-z0/R)*np.pi/2*.5;z=R-R*np.sin(2*a)*1.0 if False else R*(1-np.sin((1-z0/R)*np.pi/2))+0.0;y=-R*(1-np.cos((1-z0/R)*np.pi/2))
            else:y=-R-s
        zz=z if k<nz else 0
        if zz>=zmao:t=(zt-zz)/(zt-zmao);xi=x_top+(x_mao-x_top)*t**1.5
        else:t=(zmao-zz)/zmao;xi=x_mao+(x_base-x_mao)*(t*t*(3-2*t))
        ab=0
        if derrama:ab=max(0,-y)
        x=xi+(fx-xi)*u;ph=u*pregas*2*np.pi;iu=u*pregas;am_=np.interp(iu,np.arange(pregas+2),am);f_=np.interp(iu,np.arange(pregas+2),fs)*(1+.6*(zt-zz))
        c=np.sin(ph+f_+.25*np.sin(zz*2.1+iu));A=.052*am_*(.55+.45*min(1,(zt-zz)/.6))*min(1.35,(.75/max(abs(fx-xi),.2))**.5)
        dy=A*np.sign(c)*np.abs(c)**.8;puxa=np.exp(-((zz-zmao)/.22)**2)*np.exp(-u*3.2);
        dy=dy*(1-.6*puxa)-.07*puxa+.012*np.sin(zz*9+iu*2.3)*puxa
        if k<nz and not(derrama and zz<.45 and y<0):P[k]=np.stack([x+.012*np.cos(ph)*lado,y+dy,np.full(nu,z)],1)
        else:
            w=min(1,-y/.45) if derrama else 0;x2=x*(1+ab*.05)
            P[k]=np.stack([x2,y+dy*(1-w),z+np.maximum(0,dy+.05)*1.25*w+.012],1)
    P[...,1]-=.17;P[...,2]+=0.0;o=grade(n,P,linho,3);return P
trigoP=[]  # (pos, dir, escala)
def quarto(aberto):
    par=mat('parede',(.23,.27,.36),.95,var=.10,esc=3,bump=.25);mad=mat('madeira',(.20,.095,.045),.6,var=.35,esc=5,bump=.3,alonga=(9,.6,9));mad2=mat('batente',(.16,.075,.04),.55,var=.3,esc=6,bump=.3,alonga=(9,9,.7))
    L=.93;H=2.58
    caixa('pE',(-4,.0,0),(-L,.16,3.6),par);caixa('pD',(L,.0,0),(4,.16,3.6),par);caixa('pC',(-L,.0,H),(L,.16,3.6),par)
    caixa('bE',(-L-.09,-.03,0),(-L+.03,.2,H),mad2);caixa('bD',(L-.03,-.03,0),(L+.09,.2,H),mad2);caixa('bC',(-L-.12,-.04,H-.02),(L+.12,.2,H+.11),mad2)
    for s in(-1,1):caixa('rod',(s*4,-.025,0),(s*(L+.09),.0,.16),mad2)
    x=-3;k=0
    while x<3:
        w=.135+.03*rng.random();y=-6+rng.random()*1.5
        while y<.18:
            l=1.4+rng.random();o=caixa('tab',(x,y,-.05),(x+w-.006,min(y+l,.2)-.005,rng.uniform(-.002,.002)),mad,1);y+=l
        x+=w
    caixa('fundo',(-4,-6,-.2),(4,.2,-.06),mad2,1);caixa('teto',(-4,-7,3.6),(4,.16,3.7),par);caixa('lE',(-2.6,-7,0),(-2.5,.1,3.6),par);caixa('lD',(2.5,-7,0),(2.6,.1,3.6),par)
    lat=mat('latao',(.45,.27,.09),.35,var=.15);bpy.ops.mesh.primitive_cylinder_add(radius=.018,depth=2.7,location=(0,-.17,2.76),rotation=(0,math.pi/2,0));o=bpy.context.object;o.pass_index=4;poe(o,lat)
    for s in(-1,1):bpy.ops.mesh.primitive_uv_sphere_add(radius=.04,location=(s*1.36,-.17,2.76));o=bpy.context.object;o.pass_index=4;poe(o,lat)
    for i in range(19):
        bpy.ops.mesh.primitive_torus_add(major_radius=.032,minor_radius=.005,location=(-1.15+i*2.3/18,-.17,2.745),rotation=(0,math.pi/2,rng.normal(0,.25)));o=bpy.context.object;o.pass_index=4;poe(o,lat)
# ---------- trigo
def prot_trigo(k):
    r=np.random.default_rng(k);v=[];f=[];mi=[]
    def tubo(P,R,l,m):
        b=len(v);P=np.array(P)
        for i,p in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);a=np.cross(t,(0,1,0.01));a/=np.linalg.norm(a);c=np.cross(t,a)
            for q in range(l):g=2*np.pi*q/l;v.append(p+R[i]*(a*np.cos(g)+c*np.sin(g)))
        for i in range(len(P)-1):
            for q in range(l):f.append((b+i*l+q,b+i*l+(q+1)%l,b+(i+1)*l+(q+1)%l,b+(i+1)*l+q));mi.append(m)
    incl=r.uniform(.05,.17);h=r.uniform(.78,.95);t=np.linspace(0,1,7);H=np.stack([incl*t**2.2,0*t,h*t],1);tubo(H,np.linspace(.0032,.0022,7),3,0)
    top=H[-1];d=H[-1]-H[-2];d/=np.linalg.norm(d);n=9
    for i in range(n):
        s=i/n;d2=d+np.array([.55*s,0,-.35*s]);d2/=np.linalg.norm(d2);c=top+d2*.095*s
        for q in(-1,1):
            a=np.array([0,q*1.0,0]);R=.0075*(1-.45*s);g=c+a*.0055;tubo([g,g+d2*.008+a*.003,g+d2*.017+a*.002],[.002,R,.001],4,1);tubo([g+d2*.015,g+d2*(.05+.03*s)+a*.012],[.0008,.0003],3,1)
    for i in range(2):
        z=h*r.uniform(.25,.6);a=r.uniform(0,6.3);e=np.array([np.cos(a),np.sin(a),0]);b=len(v);p=np.array([incl*(z/h)**2.2,0,z]);l=r.uniform(.18,.28);lat=np.cross(e,(0,0,1))
        for j in range(5):s=j/4;q=p+e*l*s*.7+np.array([0,0,l*(.75*s-.95*s*s)]);w=.0065*(1-s)**.6+.0004;v.extend([q-lat*w,q+lat*w])
        for j in range(4):f.append((b+2*j,b+2*j+1,b+2*j+3,b+2*j+2));mi.append(0)
    me=D.meshes.new(f'tr{k}');me.from_pydata([tuple(map(float,p)) for p in v],[],f);me.materials.append(D.materials['palha']);me.materials.append(D.materials['espiga']);me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[True]*len(f));o=D.objects.new(f'tr{k}',me);return o
def espalha(P,R,E,i=5):
    col=D.collections.new('trigos');[col.objects.link(prot_trigo(k)) for k in range(6)]
    me=D.meshes.new('pts');me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype(np.float32).ravel())
    a=me.attributes.new('r','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',R.astype(np.float32).ravel());a=me.attributes.new('e','FLOAT','POINT');a.data.foreach_set('value',E.astype(np.float32))
    o=D.objects.new('campo',me);lig(o,i);g=D.node_groups.new('g','GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes;K=g.links
    gi=N.new('NodeGroupInput');go=N.new('NodeGroupOutput');mp=N.new('GeometryNodeMeshToPoints');ip=N.new('GeometryNodeInstanceOnPoints');ci=N.new('GeometryNodeCollectionInfo');ci.inputs[0].default_value=col;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True;ip.inputs['Pick Instance'].default_value=True
    def attr(n,t):q=N.new('GeometryNodeInputNamedAttribute');q.data_type=t;q.inputs[0].default_value=n;return q.outputs[0]
    e2=N.new('FunctionNodeEulerToRotation');K.new(attr('r','FLOAT_VECTOR'),e2.inputs[0]);K.new(gi.outputs[0],mp.inputs[0]);K.new(mp.outputs[0],ip.inputs['Points']);K.new(ci.outputs[0],ip.inputs['Instance']);K.new(e2.outputs[0],ip.inputs['Rotation']);K.new(attr('e','FLOAT'),ip.inputs['Scale']);K.new(ip.outputs[0],go.inputs[0]);o.modifiers.new('g','NODES').node_group=g
    print('trigos',len(P),flush=True)
mat('palha',(.66,.42,.10),.7,trans=.6,var=.2,esc=3);mat('espiga',(.92,.58,.15),.7,trans=.6,var=.2,esc=3)
def relevo(x,y):return .9*np.sin(x*.021+1.1)*np.clip((y-15)/90,0,3)+1.5*np.sin(y*.028+x*.012)*np.clip((y-18)/70,0,2.5)-np.clip((y-4)/60,0,1)*.5
def campo(cam,y0,tx):
    # mais denso perto; so dentro do que a camera ve; fileiras alinhadas com as pregas
    P=[];E=[]
    for a,b,den,es in((y0,5,150,1),(5,12,85,1.05),(12,28,26,1.3),(28,70,6,1.9),(70,170,1.3,3.2)):
        w=lambda y:(y-cam[1])*tx+.8
        n=int(den*(b-a)*(w(a)+w(b)));y=rng.uniform(a,b,n);x=rng.uniform(-1,1,n)*w(b);k=np.abs(x)<w(y);x,y=x[k],y[k]
        fil=.25;lin=np.round(x/fil)*fil;x=np.where(y<28,lin+(x-lin)*.62,x);P.append(np.stack([x,y,relevo(x,y)-.02],1));E.append(rng.normal(es,.09*es,len(x)))
    P=np.concatenate(P);E=np.concatenate(E);v=.5+.5*np.sin(P[:,0]*.55+P[:,1]*.38)*np.sin(P[:,1]*.21+1);R=np.stack([rng.normal(0,.07,len(P)),.06+.20*v+rng.normal(0,.06,len(P)),rng.normal(0,.55,len(P))],1);return P,R,E
def chao():
    x=np.linspace(-1,1,90);y=np.concatenate([np.linspace(.19 if Q<3 else -8,20,60),np.linspace(21,420,120)]);P=np.array([[(a*(abs(b)*.8+12),b,0) for a in x] for b in y]);P[...,2]=relevo(P[...,0],P[...,1])-.03+np.clip((P[...,1]-170)/250,0,1)*3;return grade('chao',P,mat('terra',(.42,.25,.07),.95,var=.25,esc=.6),6)
def arvore(x,y,h):
    r=np.random.default_rng(int(abs(x*7+y)));z=relevo(np.array(x),np.array(y));m=D.materials.get('folha') or mat('folha',(.075,.10,.045),.9,trans=.25,var=.35,esc=1.2);t=D.materials.get('tronco') or mat('tronco',(.07,.04,.025),.9)
    bpy.ops.mesh.primitive_cone_add(radius1=h*.045,radius2=h*.02,depth=h*.55,location=(x,y,z+h*.25));o=bpy.context.object;poe(o,t);o.pass_index=7
    bola([(x+r.normal(0,h*.17),y+r.normal(0,h*.13),z+h*(.68+r.normal(0,.12)),h*r.uniform(.10,.20)) for _ in range(26)],m,7,h*.09,h*.06)
def bola(L,m,i,esc,forca,sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);b=bpy.context.object;V=np.array([v.co for v in b.data.vertices]);F=np.array([p.vertices[:] for p in b.data.polygons]);D.objects.remove(b)
    me=D.meshes.new('n');me.from_pydata(np.concatenate([V*(q[3])+np.array(q[:3]) for q in L]).tolist(),[],np.concatenate([F+k*len(V) for k in range(len(L))]).tolist());o=D.objects.new('n',me);lig(o,i);poe(o,m);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    t=D.textures.new('c','CLOUDS');t.noise_scale=esc;t.noise_depth=4;d=o.modifiers.new('d','DISPLACE');d.texture=t;d.texture_coords='GLOBAL';d.strength=forca*2;d.mid_level=.45;return o
def nuvens():
    # cumulos em cachos: bola grande coberta de bolas menores, base reta
    r=np.random.default_rng(5);m=D.materials.new('nuvem');m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;g=N.new('ShaderNodeNewGeometry');dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';dt.inputs[1].default_value=Vector((.25 if Q<3 else .1,-.12,.95)).normalized();K.new(g.outputs['Normal'],dt.inputs[0])
    sx=N.new('ShaderNodeSeparateXYZ');K.new(g.outputs['Position'],sx.inputs[0]);rp=N.new('ShaderNodeValToRGB');el=rp.color_ramp.elements;el[0].position=.10;el[0].color=(.30,.20,.40,1);el[1].position=.93;el[1].color=(1.5,1.12,.66,1)
    for p,k in((.38,(.52,.28,.42)),(.60,(1.0,.50,.34)),(.76,(1.25,.80,.44))):q=el.new(p);q.color=(*k,1)
    mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;K.new(dt.outputs['Value'],mr.inputs[0]);at=N.new('ShaderNodeAttribute');at.attribute_name='alt';mi=N.new('ShaderNodeMix');mi.inputs[0].default_value=.38;K.new(mr.outputs[0],mi.inputs[2]);K.new(at.outputs['Fac'],mi.inputs[3]);K.new(mi.outputs[0],rp.inputs[0]);em=N.new('ShaderNodeEmission');em.inputs[1].default_value=.62;K.new(rp.outputs[0],em.inputs[0]);K.new(em.outputs[0],N['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);b=bpy.context.object;V=np.array([v.co for v in b.data.vertices]);F=np.array([p.vertices[:] for p in b.data.polygons]);D.objects.remove(b)
    for cx,cy,cz,L,H in NUV:
        q=[]
        for _ in range(int(26+L/3.2+H*.9)):
            a=r.uniform(-1,1);pico=max(.12,(1-a*a)**1.3)*(.75+.35*np.sin(a*5+cx));q.append((cx+a*L/2,cy+r.normal(0,4),cz+pico*H*r.uniform(.05,.8),min(H,34)*r.uniform(.16,.30)*(.5+.6*pico)))
        T=list(q)
        for nivel,(k,f) in enumerate(((9,.50),(3,.5))):
            novo=[]
            for x,y,z,R in q:
                for _ in range(k):
                    d=r.normal(0,1,3);d[1]=-abs(d[1])*.8;d[2]=d[2]*.8+.45;d/=np.linalg.norm(d);novo.append((x+d[0]*R*.9,y+d[1]*R*.9,z+d[2]*R*.9,R*f*r.uniform(.6,1.15)))
            T+=novo;q=novo
        T=np.array(T);T=T[T[:,2]+T[:,3]*.3>cz];fz=T[:,None,:2].sum(2)*1.7;dz=1+.13*np.sin(V[None,:,0]*5.1+fz)*np.sin(V[None,:,2]*4.7+fz*1.3)+.07*np.sin(V[None,:,0]*11+V[None,:,1]*9+fz)*np.sin(V[None,:,2]*12+fz);X=(V[None]*(T[:,3][:,None]*dz)[...,None]+T[:,None,:3]);X[...,2]=np.where(X[...,2]<cz,cz+(X[...,2]-cz)*.12,X[...,2])
        me=D.meshes.new('n');nv=len(T)*len(V);me.vertices.add(nv);me.vertices.foreach_set('co',X.astype(np.float32).ravel());FF=(F[None]+np.arange(len(T))[:,None,None]*len(V)).reshape(-1,3);me.loops.add(FF.size);me.loops.foreach_set('vertex_index',FF.ravel().astype(np.int32));me.polygons.add(len(FF));me.polygons.foreach_set('loop_start',np.arange(0,FF.size,3,dtype=np.int32));me.update();me.attributes.new('alt','FLOAT','POINT').data.foreach_set('value',(np.clip((X[...,2]-cz)/(H*1.05),0,1)).astype(np.float32).ravel());me.polygons.foreach_set('use_smooth',[True]*len(FF));o=D.objects.new('nuvem',me);lig(o,8);poe(o,m);o.visible_shadow=False;o.visible_diffuse=False
def ceu(sol_el,topo,meio,base,forca,brilho):
    W=D.worlds.new('w');S.world=W;W.use_nodes=True;N=W.node_tree.nodes;L=W.node_tree.links;b=N['Background'];tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sp.inputs[0]);r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=0;e[0].color=(*base,1);e[1].position=.42;e[1].color=(*topo,1);q=e.new(.13);q.color=(*meio,1);L.new(sp.outputs[2],r.inputs[0])
    d=Vector((math.sin(AZ)*math.cos(sol_el),math.cos(AZ)*math.cos(sol_el),math.sin(sol_el)));v=N.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';v.inputs[1].default_value=d;L.new(tc.outputs['Generated'],v.inputs[0])
    p=N.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=60;p.use_clamp=False;mx0=N.new('ShaderNodeMath');mx0.operation='MAXIMUM';mx0.inputs[1].default_value=0;L.new(v.outputs['Value'],mx0.inputs[0]);L.new(mx0.outputs[0],p.inputs[0]);mm=N.new('ShaderNodeMix');mm.data_type='RGBA';mm.blend_type='ADD';mm.inputs[7].default_value=(1*brilho,.52*brilho,.16*brilho,1);L.new(p.outputs[0],mm.inputs[0]);L.new(r.outputs[0],mm.inputs[6])
    p2=N.new('ShaderNodeMath');p2.operation='GREATER_THAN';p2.inputs[1].default_value=math.cos(math.radians(1.25));L.new(v.outputs['Value'],p2.inputs[0]);m2=N.new('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='ADD';m2.inputs[7].default_value=(9,5.6,2.0,1);L.new(p2.outputs[0],m2.inputs[0]);L.new(mm.outputs[2],m2.inputs[6]);L.new(m2.outputs[2],b.inputs[0]);b.inputs[1].default_value=forca;return d
def sol(d,e,cor,ang=1.5):l=D.lights.new('sol','SUN');l.energy=e;l.color=cor;l.angle=math.radians(ang);o=D.objects.new('sol',l);C.objects.link(o);o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
def area(p,alvo,t,e,cor):l=D.lights.new('a','AREA');l.size=t;l.energy=e;l.color=cor;o=D.objects.new('a',l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(alvo)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
# ---------- montagem
AZ=math.radians({1:3,2:1.6,3:4}[Q])
cam={1:((.0,-5.3,1.45),(0,0,1.42),50),2:((.0,-5.3,1.45),(0,0,1.42),50),3:((.0,-4.6,2.05),(0,8,1.98),36)}[Q]
cd=D.cameras.new('c');cd.lens=cam[2];cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_end=2000;c=D.objects.new('c',cd);C.objects.link(c);c.location=cam[0];c.rotation_euler=(Vector(cam[1])-Vector(cam[0])).to_track_quat('-Z','Y').to_euler();S.camera=c;tx=18/cam[2]*9/16*1.06
NUV={1:[(10,420,30,120,20)],2:[(-22,420,20,60,26),(34,440,28,70,30),(0,460,16,200,9),(-8,430,92,90,20)],3:[(-88,400,16,120,74),(104,410,14,110,96),(10,470,6,260,16),(-60,430,152,120,26),(74,440,196,120,24)]}[Q]
chao();nuvens()
if Q==1:
    d=ceu(math.radians(9),(.10,.18,.42),(.85,.36,.26),(1.0,.46,.13),1.2,1.6);sol(d,10,(1,.60,.26),1.0);quarto(0);area((-1.6,-4.5,3.2),(0,-.3,1),2.2,26,(.42,.56,1));cortina('cE',-.03,-.03,-.05,1.3,-1,9,sem=1);cortina('cD',.0,.15,.035,1.70,1,9,sem=2);P,R,E=campo(cam[0],.4,.2);espalha(P,R,E)
if Q==2:
    d=ceu(math.radians(8.5),(.12,.24,.52),(.85,.38,.27),(1.0,.46,.13),.85,2.0);sol(d,11,(1,.62,.28),1.0);quarto(1);area((-1.6,-4.5,3.2),(0,-.3,1),2.2,34,(.42,.56,1));cortina('cE',-.34,-.42,-.50,1.3,-1,8,sem=1)
    G=cortina('cD',.30,.52,.18,1.62,1,8,derrama=3.4,sem=2);P,R,E=campo(cam[0],.4,tx)
    # o tecido do chao vira trigo: nasce nas cristas, cresce para a camera
    a,b=G.shape[:2];n=5200;i=rng.uniform(66,a-1,n);j=rng.uniform(0,b-1,n);p=G[i.astype(int),j.astype(int)]+rng.normal(0,.012,(n,3))*np.array([1,1,0]);t=np.clip((i-66)/(a-66),0,1);g=np.clip(t*1.5,0,1);k=(rng.random(n)<.05+.95*g**.8)&(p[:,0]>PX+.42+.12*np.sin(p[:,1]*3))
    P=np.concatenate([P,p[k]]);E=np.concatenate([E,(.30+.60*g[k])*rng.uniform(.75,1.15,k.sum())]);R=np.concatenate([R,np.stack([rng.normal(0,.12,k.sum()),rng.normal(-.12,.12,k.sum()),rng.normal(0,.8,k.sum())],1)]);espalha(P,R,E)
if Q==3:
    d=ceu(math.radians(11),(.07,.19,.50),(.80,.36,.30),(1.0,.46,.12),.80,2.0);sol(d,13,(1,.66,.30),1.0);area((-3,-6,5),(0,2,1),5,260,(.55,.66,1));P,R,E=campo(cam[0],-2.6,tx)
    q=np.hypot(P[:,0]-PX,(P[:,1]-PY))>.26;tr=(np.abs(P[:,0]-PX-.05*np.sin(P[:,1]*2))<.17)&(P[:,1]<PY);k=q&~(tr&(rng.random(len(P))<.8));espalha(P[k],R[k],E[k]);arvore(-15.5,66,8.5)
if Q==2:arvore(-9.5,80,8)
if Q<3:   # poeira na luz
    m=D.materials.new('po');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.62,.25,1);b.inputs['Emission Strength'].default_value=2.2
    for _ in range(70 if Q==2 else 45):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rng.uniform(.0018,.0045),location=(rng.normal(.1,.45),rng.uniform(-2.6,-.4),rng.uniform(.2,2.5)));poe(bpy.context.object,m);bpy.context.object.pass_index=9
S.render.engine='CYCLES';y=S.cycles;y.samples=AM;y.use_adaptive_sampling=True;y.adaptive_threshold=.03;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.max_bounces=6;y.diffuse_bounces=3;y.transmission_bounces=4;y.caustics_reflective=y.caustics_refractive=False;y.sample_clamp_indirect=4
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=ESC;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure={1:.15,2:.0,3:.0}[Q]
vl=S.view_layers[0];vl.use_pass_normal=vl.use_pass_z=vl.use_pass_object_index=True
i=S.render.image_settings
i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';S.render.filepath=OUT+'.exr';S.render.use_file_extension=False
bpy.ops.render.render(write_still=True)
im=D.images['Render Result'];i.media_type='IMAGE';i.file_format='PNG';i.color_depth='8';im.save_render(OUT+'.png',scene=S);print('ok',Q)
