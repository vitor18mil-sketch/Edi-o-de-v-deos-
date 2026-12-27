# fone de ouvido desenhado do zero (sem marca). x = lado, y = fundo, z = cima
import bpy,math,mathutils as M
V=M.Vector
def mat(n,cor,rug=.4,metal=0,coat=0,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(*cor,1);b['Roughness'].default_value=rug;b['Metallic'].default_value=metal;b['Coat Weight'].default_value=coat;b['Coat Roughness'].default_value=.08
    for q,v in k.items():b[q.replace('_',' ')].default_value=v
    return m
def rel(m,no,forca,dist):
    T=m.node_tree;b=T.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=forca;b.inputs['Distance'].default_value=dist;T.links.new(no,b.inputs['Height']);p=T.nodes['Principled BSDF'].inputs['Normal'];
    if p.is_linked:T.links.new(p.links[0].from_socket,b.inputs['Normal'])
    T.links.new(b.outputs[0],p)
def tex(m,tipo,esc,**k):
    T=m.node_tree;c=T.nodes.new('ShaderNodeTexCoord');n=T.nodes.new(tipo);n.inputs['Scale'].default_value=esc
    for q,v in k.items():
        if q in n.inputs:n.inputs[q].default_value=v
        else:setattr(n,q,v)
    T.links.new(c.outputs['Object'],n.inputs['Vector']);return n
def torno(nome,perf,mt,n=128,ey=1.,ez=1.2,fecha=False,sub=2):
    """gira o perfil (x,r) em volta do eixo x; ez alonga a concha"""
    v=[];f=[];k=len(perf)
    for i in range(n):
        a=2*math.pi*i/n
        for x,r in perf:v.append((x,r*math.cos(a)*ey,r*math.sin(a)*(1+(ez-1))))
    lim=k if fecha else k-1
    for i in range(n):
        for j in range(lim):f.append((i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j))
    me=bpy.data.meshes.new(nome);me.from_pydata(v,[],f);me.validate()
    import bmesh
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    for p in me.polygons:p.use_smooth=True
    me.materials.append(mt);o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o)
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=0;q.render_levels=sub
    return o
def fita(nome,pts,larg,esp,mt,canto=.45,res=10,escala=None,sub=1):
    """varre um retangulo arredondado (larg em y, esp no plano) ao longo de pontos no plano xz"""
    S=[];nc=8
    e=min(larg,esp)*canto
    for cx,cy,a0 in((larg/2-e,esp/2-e,0),(-larg/2+e,esp/2-e,90),(-larg/2+e,-esp/2+e,180),(larg/2-e,-esp/2+e,270)):
        for i in range(nc+1):a=math.radians(a0+90*i/nc);S.append((cx+e*math.cos(a),cy+e*math.sin(a)))
    v=[];f=[];k=len(S);n=len(pts)
    for i,p in enumerate(pts):
        t=(V(pts[min(n-1,i+1)])-V(pts[max(0,i-1)])).normalized();nr=V((0,1,0)).cross(t).normalized();sc=escala(i/(n-1)) if escala else (1,1)
        for a,b in S:v.append(V(p)+V((0,1,0))*a*sc[0]+nr*b*sc[1])
    for i in range(n-1):
        for j in range(k):f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    f.append(tuple(range(k)));f.append(tuple((n-1)*k+j for j in reversed(range(k))))
    me=bpy.data.meshes.new(nome);me.from_pydata(v,[],f)
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    me.materials.append(mt);o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o);return o
def cil(nome,r,h,mt,loc,eixo='X',bev=.006,seg=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=seg,location=loc,rotation={'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0),'Z':(0,0,0)}[eixo]);o=bpy.context.object;o.name=nome;b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE'
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.append(mt);b.harden_normals=True;return o
def fone(corpo=(.80,.74,.64),cor=(.86,.13,.045)):
    C=mat('corpo',corpo,.42,0,.15);n=tex(C,'ShaderNodeTexNoise',160,Detail=3);rel(C,n.outputs[0],.10,.002)
    A=mat('aluminio',(.86,.84,.80),.20,1);E=mat('escovado',(.90,.82,.71),.36,.72)
    # discos torneados: sulcos concentricos finos
    T=E.node_tree;c=T.nodes.new('ShaderNodeTexCoord');s=T.nodes.new('ShaderNodeVectorMath');s.operation='MULTIPLY';s.inputs[1].default_value=(0,1,1/1.2);l=T.nodes.new('ShaderNodeVectorMath');l.operation='LENGTH';w=T.nodes.new('ShaderNodeMath');w.operation='MULTIPLY';w.inputs[1].default_value=1100;si=T.nodes.new('ShaderNodeMath');si.operation='SINE';T.links.new(c.outputs['Object'],s.inputs[0]);T.links.new(s.outputs[0],l.inputs[0]);T.links.new(l.outputs['Value'],w.inputs[0]);T.links.new(w.outputs[0],si.inputs[0]);rel(E,si.outputs[0],.22,.0012)
    L=mat('couro',cor,.50,0,.06,Sheen_Weight=.15);n=tex(L,'ShaderNodeTexVoronoi',95);rel(L,n.outputs[0],.22,.004);n=tex(L,'ShaderNodeTexNoise',7,Detail=5);rel(L,n.outputs[0],.22,.018)
    P=mat('preto',(.012,.012,.014),.38);TE=mat('tecido',(.02,.019,.02),.9);n=tex(TE,'ShaderNodeTexVoronoi',60);rel(TE,n.outputs[0],.9,.012)
    FU=mat('placa',(.030,.012,.020),.42);n=tex(FU,'ShaderNodeTexVoronoi',42);rel(FU,n.outputs[0],.25,.01)
    CO=mat('cone',(.055,.018,.030),.55,0,.25);n=tex(CO,'ShaderNodeTexNoise',60,Detail=6);rel(CO,n.outputs[0],.18,.004)
    raiz=bpy.data.objects.new('FONE',None);bpy.context.scene.collection.objects.link(raiz);LD=[]
    for sg in(1,-1):
        g=bpy.data.objects.new('concha_%d'%sg,None);bpy.context.scene.collection.objects.link(g);g.parent=raiz;pe={}
        pe['casca']=torno('casca',[(-.012,.30),(-.012,.425),(0,.440),(.030,.462),(.085,.474),(.140,.470),(.178,.452),(.204,.424),(.214,.402),(.206,.392),(.190,.388),(.170,.380),(.150,.300)],C)
        pe['aro']=torno('aro',[(.208,.394),(.219,.391),(.223,.384),(.221,.372),(.214,.364),(.198,.362),(.190,.375),(.196,.392)],A,fecha=True)
        pe['disco']=torno('disco',[(.196,.363),(.200,.355),(.204,.33),(.212,.24),(.218,.15),(.2195,.118),(.214,.110),(.206,.104),(.205,.098)],E,sub=1)
        pe['botao']=torno('botao',[(.200,.098),(.214,.096),(.219,.090),(.221,.078),(.219,.03),(.2185,.0)],L)
        pe['costas']=torno('costas',[(-.020,.436),(-.010,.446),(.004,.446),(.010,.436),(.0,.42),(-.02,.42)],A,fecha=True)
        pf=[]
        for i in range(28):
            a=2*math.pi*i/28;ca,sa=math.cos(a),math.sin(a);q=2.6
            pf.append((-.105+.088*math.copysign(abs(sa)**(2/q),sa),.345+.108*math.copysign(abs(ca)**(2/q),ca)))
        pe['almofada']=torno('almofada',pf,L,fecha=True)
        pe['costura']=torno('costura',[(-.100+.004*math.cos(a),.4545+.004*math.sin(a)) for a in [i*math.pi/4 for i in range(8)]],P,fecha=True,sub=0)
        pe['placa']=torno('placa',[(-.030,.150),(-.036,.225),(-.040,.262),(-.020,.270),(-.018,.150)],FU,sub=1)
        def meia(x0,r0,rr,k=10,s0=1):return [(x0-rr*math.sin(math.pi*i/k),r0+rr*math.cos(math.pi*i/k)) for i in range(k+1)]
        pe['anel']=torno('anel',[(-.040,.222),(-.052,.220),(-.055,.212),(-.052,.205),(-.040,.203)],A,ez=1.,sub=1)
        pe['cone']=torno('cone',meia(-.040,.186,.019)+[(-.034,.160),(-.008,.110),(.016,.066),(.018,.060)],CO,ez=1.)
        pe['borda']=torno('borda',[(x-.0012,r) for x,r in meia(-.040,.186,.0195)],L,ez=1.)
        pe['domo']=torno('domo',[(.012,.074),(-.004,.070),(-.022,.056),(-.034,.036),(-.040,.016),(-.0415,.0)],A,ez=1.)
        pe['ima']=torno('ima',[(.020,.0),(.020,.150),(.026,.156),(.060,.156),(.066,.150),(.066,.100),(.085,.095),(.085,.0)],A,ez=1.,sub=1)
        # garfo de metal, em volta da concha
        F=[];R=.532;n=60
        for i in range(n+1):a=math.pi*i/n;F.append((0,-R*math.cos(a),R*1.17*math.sin(a)))
        import bmesh
        me=bpy.data.meshes.new('garfo');b=bmesh.new();ring=[]
        for i,(x,y,z) in enumerate(F):
            t=(V(F[min(n,i+1)])-V(F[max(0,i-1)])).normalized();no=V((1,0,0)).cross(t).normalized();r=[]
            lg=.040+.018*math.sin(math.pi*i/n)**6
            for j in range(20):
                a=2*math.pi*j/20;ca,sa=math.cos(a),math.sin(a);r.append(b.verts.new(V((x,y,z))+V((1,0,0))*lg*math.copysign(abs(ca)**.55,ca)+no*.0125*math.copysign(abs(sa)**.55,sa)))
            ring.append(r)
        for i in range(n):
            for j in range(20):b.faces.new((ring[i][j],ring[i][(j+1)%20],ring[i+1][(j+1)%20],ring[i+1][j]))
        b.faces.new(ring[0]);b.faces.new(list(reversed(ring[-1])));bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
        for p in me.polygons:p.use_smooth=len(p.vertices)==4
        me.materials.append(A);o=bpy.data.objects.new('garfo',me);bpy.context.scene.collection.objects.link(o);o.location.x=.085;pe['garfo']=o
        for y in(-1,1):
            pe['pino%d'%y]=cil('pino',.040,.075,A,(.085,y*.512,0),'Y',.008);pe['pinop%d'%y]=cil('pinop',.024,.080,L,(.085,y*.513,0),'Y',.004)
        for i in range(3):pe['bt%d'%i]=cil('bt',.020 if i!=1 else .026,.020,A if i!=1 else L,(.090,-.38+.0*i,-.30+.0*i),'Y',.004)
        for i in range(3):
            a=math.radians(-118+15*i);o=pe['bt%d'%i];o.location=(.092,.474*math.cos(a),.474*1.2*math.sin(a));o.rotation_euler=V((0,math.cos(a)*1.2,math.sin(a))).to_track_quat('Z','X').to_euler()
        for o in pe.values():o.parent=g
        g.location=(sg*.735,0,-.52);g.scale=(sg,1,1);g.rotation_euler=(0,math.radians(sg*7),math.radians(sg*-6));g['pecas']=0;LD.append((g,pe))
    # arco
    def arco(rx,rz,z0,a0,a1,n=90,e=2.35):
        r=[]
        for i in range(n+1):
            a=math.radians(a0+(a1-a0)*i/n);ca,sa=math.cos(a),math.sin(a);r.append((rx*math.copysign(abs(ca)**(2/e),ca),0,z0+rz*math.copysign(abs(sa)**(2/e),sa)))
        return r
    AR={}
    AR['arco']=fita('arco',arco(.860,1.0,.16,6,174),.235,.046,C,.48,escala=lambda t:(.72+.36*math.sin(math.pi*t),1))
    AR['fio']=fita('fio',arco(.8865,1.0265,.16,10,170),.030,.010,A,.45)
    AR['pad']=fita('pad',arco(.806,.944,.16,30,150),.225,.092,L,.5,escala=lambda t:(min(1,.35+4.5*min(t,1-t))**.5*(.80+.25*math.sin(math.pi*t)),min(1,.25+6*min(t,1-t))**.5))
    for sg in(1,-1):
        p=[(sg*(.858-.028*(i/14)**2),0,.36-.30*i/14-.0) for i in range(15)]
        AR['haste%d'%sg]=fita('haste',[(sg*(.858-.04*(i/14)),0,.42-.36*i/14) for i in range(15)],.070,.020,A,.48)
        AR['luva%d'%sg]=fita('luva',[(sg*.862,0,.36),(sg*.861,0,.32),(sg*.858,0,.25),(sg*.856,0,.21)],.175,.064,A,.48)
        AR['liga%d'%sg]=fita('liga',[(sg*(.835-.02*(i/8)),0,.10-.06*i/8) for i in range(9)],.115,.034,A,.48)
    for o in AR.values():o.parent=raiz
    return raiz,LD,AR
