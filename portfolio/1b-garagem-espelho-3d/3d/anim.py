import sys,os,time,math,random;import numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import quadro5 as Q;from quadro5 import *;from quadro5 import painel,mundo
from mathutils.bvhtree import BVHTree
def cl(x):return max(0.,min(1.,x))
def io(x):x=cl(x);return x*x*x*(x*(6*x-15)+10)
def out(x):return 1-(1-cl(x))**4
def mix(a,b,t):return tuple(lerp(p,q,t) for p,q in zip(a,b))
FUNDO=-.30
FPS=30;T2,T3,T4,T5,T6,T7,FIM=2.0,3.2,5.0,6.6,8.0,10.0,13.0
J0,J1=3.30,4.45                                   # jato
def Jx(t):return -50. if t<J0 else lerp(-7.6,8.2,((t-J0)/(J1-J0))*.85+.15*io((t-J0)/(J1-J0))) if t<J1 else 50.
def queda(t):                                      # altura da roda e da carroceria
    q=.30
    if t<q:h=1.15*(1-(t/q)**2);return h,h+.10*(t/q)
    u=t-q;return .10*math.exp(-9*u)*abs(sin(17*u)),-.34*math.exp(-4.6*u)*sin(15*u)*1.0+.10*math.exp(-9*u)
def congela():# aplica os modificadores uma vez só (senão recalcula tudo a cada quadro)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();novo=[(o,bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)) for o in bpy.data.objects if o.type=='MESH' and len(o.modifiers)]
    for o,me in novo:o.modifiers.clear();o.data=me
    for o in list(bpy.data.objects):
        if o.name.split('.')[0]=='raio' and o.hide_render:bpy.data.objects.remove(o)
def montar():
    M=cena();corpo(M);garagem(M);Q.acaba(M)
    b=M['pintura'].node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.225,.003,.53,1);b.inputs['Metallic'].default_value=.55;b.inputs['Roughness'].default_value=.30
    so=lambda o:(setattr(o.light_linking,'receiver_collection',M['so_roda']),o)[1]
    L=M['L']={};L['faixa']=painel('faixa',(2,-8.5,9),(0,-1,1.5),(44,1.5),(.97,.96,1),7);L['chave']=so(painel('chave',(-9,-11,3),(0,-1,.2),(3,9),(1,.95,.88),11));L['pneu']=so(luz('pneu',(1,-9,-2.2),(0,-1,-2.0),(9,2.2),(.86,.80,1),400));L['baixo']=painel('baixo',(3,-13,-1.2),(0,-1,-1),(14,1.6),(.8,.75,1),2.2)
    L['roxo']=luz('roxo',(10,-3,2.5),(0,-1,0),(1.2,8),(.62,.20,1),900);L['contra']=luz('contra',(-9,7,6),(0,0,1),(2,8),(.68,.38,1),1300);L['dentro']=so(luz('dentro',(-3.4,-2.6,3.9),(0,.2,.3),(.8,.8),(1,.93,.85),70));L['dentro'].visible_glossy=False
    L['varre']=so(painel('varre',(-14,-8,2),(0,-1,.3),(1.1,9),(1,.97,.93),26));L['varre'].hide_render=True
    L['corre']=painel('corre',(-20,-9,5),(-10,-1,1),(5,2.2),(1,.98,1),16);L['corre'].hide_render=True
    rn=('pneu','barra','l','labio','tambor','raio','cubo','tampa','aneltampa','play','paraf','assento','disco','furos')
    E=lambda n:(lambda o:(bpy.context.collection.objects.link(o),o)[1])(bpy.data.objects.new(n,None))
    R,G,C=E('RODA'),E('GIRO'),E('CORPO');G.parent=R
    for o in list(bpy.data.objects):
        n=o.name.split('.')[0]
        if n in rn:o.parent=G
        elif n in('pinca','fundo'):o.parent=R
        elif n in('lataria','caixa','tampafundo','saia'):o.parent=C
    M['R'],M['G'],M['C']=R,G,C
    congela()
    espuma(M);agua(M);return M
def mat_espuma(k=1.):
    m=mat('espuma',(.95,.94,.98),0,.32,Subsurface_Weight=.55,Subsurface_Scale=.14,Emission_Color=(.90,.88,1,1),Emission_Strength=.075);T,N,L,b=nos(m);b.inputs['Subsurface Radius'].default_value=(.3,.28,.34)
    g=N.new('ShaderNodeNewGeometry');ant=None
    for esc,fo,di in((5*k,.40,.10),(15*k,.38,.040),(36*k,.42,.020)):
        vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=esc;L.new(g.outputs['Position'],vo.inputs[0]);bp=N.new('ShaderNodeBump');bp.invert=True;bp.inputs['Strength'].default_value=fo;bp.inputs['Distance'].default_value=di;L.new(vo.outputs['Distance'],bp.inputs['Height'])
        if ant:L.new(ant.outputs[0],bp.inputs['Normal'])
        ant=bp
    L.new(ant.outputs[0],b.inputs['Normal'])
    at=N.new('ShaderNodeAttribute');at.attribute_name='cobre';vb=N.new('ShaderNodeTexVoronoi');vb.inputs['Scale'].default_value=8.5*k;L.new(g.outputs['Position'],vb.inputs[0]);bu=N.new('ShaderNodeMath');bu.operation='SUBTRACT';bu.use_clamp=True;bu.inputs[0].default_value=.50;L.new(vb.outputs['Distance'],bu.inputs[1]);ga=N.new('ShaderNodeMath');ga.operation='MULTIPLY_ADD';L.new(at.outputs['Fac'],ga.inputs[0]);ga.inputs[1].default_value=2.6;ga.inputs[2].default_value=-.03
    gt=N.new('ShaderNodeMath');gt.operation='GREATER_THAN';L.new(ga.outputs[0],gt.inputs[0]);L.new(bu.outputs[0],gt.inputs[1]);tr=N.new('ShaderNodeBsdfTransparent');ms=N.new('ShaderNodeMixShader');L.new(gt.outputs[0],ms.inputs[0]);L.new(tr.outputs[0],ms.inputs[1]);L.new(b.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],[n for n in N if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    return m
def espuma(M):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();vs=[];fs=[]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.split('.')[0] in('pneu','labio','tambor','raio','cubo','tampa','disco','pinca','lataria','saia','caixa'):
            e=o.evaluated_get(dg).to_mesh();k=len(vs);mw=o.matrix_world;vs+=[mw@v.co for v in e.vertices];fs+=[tuple(i+k for i in p.vertices) for p in e.polygons]
    bv=BVHTree.FromPolygons(vs,fs);m=mat_espuma()
    from scipy.ndimage import minimum_filter,gaussian_filter,zoom
    P=.034;xs=np.arange(-6.6,6.6,P);zs=np.arange(-3.34,6.4,P);nx,nz=len(xs),len(zs);y=np.full((nz,nx),np.nan)
    for a,z in enumerate(zs):
        for c,x in enumerate(xs):
            h=bv.ray_cast(V((float(x),-6,float(z))),V((0,1,0)))
            if h[0] is not None:y[a,c]=h[0].y
    cru=np.where(np.isnan(y),9.,y);y=np.where(np.isnan(y)|(y>.2),.2,y);yy,xx=np.mgrid[-3:4,-3:4];env=gaussian_filter(minimum_filter(y,footprint=xx**2+yy**2<=10),1.7)
    X,Z=np.meshgrid(xs,zs);rg=np.random.default_rng(4)
    def ruido(e,o=3):
        a=0;w=1;tw=0
        for k in range(o):n=rg.random((int(nz*P/e*2**k)+14,int(nx*P/e*2**k)+6));q=zoom(n,(int(nz*1.4)/n.shape[0],nx/n.shape[1]),order=3)[:int(nz*1.4)-2,:nx];a=a+w*q;tw+=w;w*=.5
        a=a/tw;return (a-a.min())/(a.max()-a.min())
    def bolas(n,r0,r1):# almofadas arredondadas que se fundem
        H=np.zeros((int(nz*1.4),nx));
        for _ in range(n):
            cz,cx=rg.random()*H.shape[0],rg.random()*nx;q=rg.uniform(r0,r1)/P;a,b,c,d=int(max(0,cz-q)),int(cz+q)+1,int(max(0,cx-q)),int(cx+q)+1;zz,xx=np.ogrid[a:min(b,H.shape[0]),c:min(d,nx)];h=np.sqrt(np.clip(1-((zz-cz)**2+(xx-cx)**2)/q**2,0,1))*q*P;S=H[a:b,c:d];S[:]=np.maximum(S,h)
        return gaussian_filter(H,1.1)
    def ruido2():# sulcos verticais de quem escorre
        n=gaussian_filter(rg.random((int(nz*1.4),nx)),(26,3.2));n=(n-n.mean())/n.std();return np.clip(.5+.28*n,0,1)
    fundo=gaussian_filter(np.where(cru>FUNDO,1.,0.),1.3);F=M['F']=dict(fundo=fundo,esc=ruido2(),P=P,X=X,Z=Z,env=env,n1=ruido(1.5),n2=ruido(.45),n3=ruido(.95,2),st=np.tile(gaussian_filter(rg.random((1,nx)),(0,5)),(nz,1)),b1=bolas(520,.30,.62),b2=bolas(4200,.09,.20),nx=nx,nz=nz,m=m)
    st=F['st'];F['st']=(st-st.min())/(st.max()-st.min());F['d']=np.hypot(X,Z-.2)
    v=np.stack([X,env,Z],-1).reshape(-1,3);ii=np.arange(nx*nz).reshape(nz,nx);F['q']=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4);F['o']=None
def cobre(M,t,J):
    F=M['F'];o=F['o']
    if o:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);F['o']=None
    if t<2.03 or t>J1+.1:return
    nz,nx,P=F['nz'],F['nx'],F['P'];sl=max(0,t-2.35)*.34;k=sl/P;a=int(k);f=k-a
    S=lambda n:n[a:a+nz]*(1-f)+n[a+1:a+1+nz]*f       # escorre para baixo
    ond=.78+.22*out((t-2.05)/.8)
    per=F['d']/5.6;pat=.34*S(F['n1'])+.30*S(F['n2'])+.50*S(F['n3'])-.18+.9*np.clip(per-.60,0,2)+.62*np.clip(F['Z']-3.75,0,3)**1.2+.18*per+.34*(S(F['esc'])-.5)
    # onda entra pela direita (de onde vem o canhão de espuma)
    v_=np.clip((t-2.03)/.62,0,1.3);che=np.clip(v_*14.5-(5.2-F['X'])-1.1*S(F['n1'])-1.3*S(F['n2']),0,3.2)/3.2
    g=(ond*1.22-pat)*1.5;g=np.minimum(g,che*1.4)
    baixo=np.clip(F['st']-.45,0,1)*np.clip((t-2.5)*.5,0,.6)*(F['d']>3.3);g=np.minimum(g+baixo*.35,che*1.4)
    fr=J+ .5*(S(F['n2'])-.5)*2;g=np.minimum(g,(F['X']-fr)*1.1)
    g=np.minimum(g,1.1-2.4*F['fundo'])
    cr=np.sqrt(np.clip((g-.10)/.9,0,1));th=.022*np.clip(g*12,0,1)+cr*(.05+.44*S(F['b1'])+.40*S(F['b2'])+.16*S(F['esc']))*(.45+.65*ond)
    y=F['env']-th*(1-.55*np.clip((F['Z']-3.4)/1.8,0,1))+.02
    v=np.stack([F['X'],y,F['Z']],-1).reshape(-1,3);q=F['q'];q=q[(g.reshape(-1)[q]>0).any(1)]
    if not len(q):return
    me=bpy.data.meshes.new('esp');me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.astype(np.int32).ravel());me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(q),bool));me.update(calc_edges=True);at=me.attributes.new('cobre','FLOAT','POINT');at.data.foreach_set('value',g.astype(np.float32).ravel());me.materials.append(F['m']);o=bpy.data.objects.new('esp',me);bpy.context.collection.objects.link(o);F['o']=o
def agua(M):
    def mt(n,cor,em,al,emf=0):
        m=bpy.data.materials.new(n);m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');g=N.new('ShaderNodeBsdfPrincipled');g.inputs['Base Color'].default_value=(*cor,1);g.inputs['Roughness'].default_value=.08;g.inputs['Emission Color'].default_value=(*cor,1);g.inputs['Emission Strength'].default_value=em;t=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=al;L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return m,N,L,x
    M['mj']=mt('jato',(.80,.84,1),.60,.25)[0];M['me']=mt('espvoa',(.90,.90,.97),.25,.85)[0];M['mg']=mt('gota',(.80,.84,1),.45,.75)[0];M['ml']=mt('gotalama',(.12,.075,.045),.02,.9)[0]
    m,N,L,x=mt('nevoa',(.80,.80,1),.42,.0);c=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeVectorMath');s.operation='SUBTRACT';s.inputs[1].default_value=(.5,.5,0);L.new(c.outputs['UV'],s.inputs[0]);l=N.new('ShaderNodeVectorMath');l.operation='LENGTH';L.new(s.outputs[0],l.inputs[0]);a=N.new('ShaderNodeMapRange');a.interpolation_type='SMOOTHERSTEP';a.inputs[1].default_value=.5;a.inputs[2].default_value=.0;a.inputs[4].default_value=1;L.new(l.outputs['Value'],a.inputs[0])
    g=N.new('ShaderNodeNewGeometry');z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=.9;z.inputs['Detail'].default_value=5;L.new(g.outputs['Position'],z.inputs[0]);a2=N.new('ShaderNodeMapRange');a2.inputs[1].default_value=.36;a2.inputs[2].default_value=.75;a2.inputs[4].default_value=.17;L.new(z.outputs[0],a2.inputs[0]);q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(a.outputs[0],q.inputs[0]);L.new(a2.outputs[0],q.inputs[1]);L.new(q.outputs[0],x.inputs[0]);M['mn']=m
    M['agua']=[]
def fita(v,f,p,d,w,comp):# gota/risco: losango alongado 3D
    d=d.normalized();u=d.cross(V((0,1,.2))).normalized();n=d.cross(u);k=len(v);v+=[tuple(p-d*comp),tuple(p+u*w),tuple(p+n*w),tuple(p-u*w),tuple(p-n*w),tuple(p+d*comp*.6)]
    for i in range(4):a,b=1+i,1+(i+1)%4;f+=[(k,k+b,k+a),(k+5,k+a,k+b)]
def jorra(M,t,cam):
    for o in M['agua']:
        me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    M['agua']=[]
    if 1.98<t<3.0:# canhão de espuma, vindo da direita
        v,f=[],[];rd=random.Random(int(t*999));B=V((9.5,-10.5,2.8));fx=4.6-(t-2.0)*17
        for i in range(1500):
            u=rd.random();ax=rd.uniform(max(-4,fx),4.6) if fx<4.6 else 4.6;h=V((ax,-1.4,rd.gauss(.3,1.7)));p=B.lerp(h,u);d=h-B;w=.010+.045*rd.random()**3;fita(v,f,p+V((rd.gauss(0,.12),rd.gauss(0,.12),rd.gauss(0,.12)))*u*2,d,w,w*2+.18*rd.random())
        k=cl((3.0-t)/.15);n=int(len(f)//8*k);f=f[:n*8]
        if f:o=mesh('canhao',v,f,M['me']);o.visible_glossy=False;M['agua'].append(o)
    if not(J0-.12<t<J1+.9):return
    vj,fj,vg,fg,vl,fl=[],[],[],[],[],[]
    B=V((-10.5,-9.5,1.6));rd=random.Random(int(t*1000))
    if t<J1+.02:
        jx=max(-7.6,Jx(t)) if t>=J0 else -7.6;vis=cl((t-J0+.12)/.12)
        for i in range(3900):
            z=lerp(-3.3,4.6,rd.random());h=V((jx+.25*sin(z*1.3+t*9)+rd.gauss(0,.10),-1.3,z));u=rd.random()**.8*vis;p=B.lerp(h,u);d=h-B;fita(vj,fj,p+V((rd.gauss(0,.03),rd.gauss(0,.03),rd.gauss(0,.03)))*(.4+3*u),d,.0035+.006*rd.random()**2,.35+.9*rd.random())
    for i in range(6500):
        r2=random.Random(5000+i);ts=lerp(J0,J1,r2.random());a=t-ts;vida=.35+.5*r2.random()
        if a<0 or a>vida:continue
        z=lerp(-3.2,4.5,r2.random());p0=V((Jx(ts)+r2.gauss(0,.12),-1.35,z));v0=V((r2.gauss(3.0,3.2),-abs(r2.gauss(0,4.2))-.6,r2.gauss(1.6,3.2)));p=p0+v0*a+V((0,0,-4.9*1.7*a*a));ve=v0+V((0,0,-9.8*1.7*a));e=(.006+.026*r2.random()**4)*(1-(a/vida)**3)
        if p.z<-3.35:continue
        la=r2.random()<.30 and d_(p0)<5.2;fita(*((vl,fl) if la else (vg,fg)),p,ve,e,e+ve.length*.013)
    for n,v,f,m in(('jato',vj,fj,M['mj']),('gota',vg,fg,M['mg']),('lama',vl,fl,M['ml'])):
        if f:o=mesh(n,v,f,m);o.visible_shadow=False;o.visible_glossy=False;M['agua'].append(o)
    v,f,uv=[],[],[];q=cam.rotation_euler.to_matrix();ux,uy=q@V((1,0,0)),q@V((0,1,0))
    for i in range(46):
        r2=random.Random(77+i);ts=lerp(J0,J1,i/45);a=t-ts;vida=.55+.35*r2.random()
        if a<0 or a>vida:continue
        c=V((Jx(ts)+1.4*a+r2.gauss(0,.3),-2.0-1.6*a-r2.random(),lerp(-2.8,3.6,r2.random())+.5*a));s=(1.1+3.4*a)*(1.0+.5*r2.random())*cl((vida-a)/.3);k=len(v);v+=[tuple(c+ux*s*i1+uy*s*j1) for i1,j1 in((-1,-1),(1,-1),(1,1),(-1,1))];f.append((k,k+1,k+2,k+3));uv+=[(0,0),(1,0),(1,1),(0,1)]
    if f:
        o=mesh('nevoa',v,f,M['mn'],sm=False);l=o.data.uv_layers.new(name='UVMap');[setattr(l.data[i],'uv',w) for i,w in enumerate(uv)];o.visible_shadow=False;o.visible_glossy=False;M['agua'].append(o)
def d_(p):return sqrt(p.x**2+p.z**2)
HERO=((-5.0,-16.5,.9),(.0,-1,.62),60,1.6,(-.3,-1.1,.2));PERTO=((-4.6,-7.2,1.5),(.15,-.9,.55),62,1.1,(.0,-.72,.1))
def camera(t):
    if t<1.2:
        u=t/1.2;s=.16*math.exp(-9*max(0,t-.30))*(t>=.30);k=io(u)*.35+.65*u;c=mix((-5.3,-17.3,.7),(-5.0,-15.6,.9),k);return tuple(a+s*b for a,b in zip(c,(sin(71*t),0,cos(83*t)))),(.0,-1,.62),60,1.6,(-.3,-1.1,.2)
    if t<T2:u=(t-1.2)/.8;return mix((-5.6,-6.4,.2),(-4.6,-6.0,.9),u),mix((-.9,-.9,1.5),(-.5,-.9,1.35),u),62,1.2,(-.9,-1.1,1.6)
    if t<T3:u=(t-T2)/(T3-T2);return mix((3.7,-13.4,2.5),(3.2,-12.2,2.1),out(u)*.6+.4*u),(.1,-1,.45),58,1.7,(0,-1.2,.3)
    if t<T4:u=io((t-T3)/(T4-T3));return mix(HERO[0],(-4.9,-15.7,.9),u),HERO[1],60,1.6,HERO[4]
    if t<T5:u=(t-T4)/(T5-T4);return mix((-4.9,-7.7,1.7),(-4.1,-6.9,1.3),out(u)*.4+.6*u),(.15,-.9,.50),62,1.1,(0,-.72,.1)
    if t<T6:u=(t-T5)/(T6-T5);return mix((2.6,-4.9,-.4),(1.5,-5.2,.7),io(u)*.5+.5*u),mix((.75,-.55,.75),(.35,-.55,.45),u),58,1.0,(.55,-.75,.55)
    if t<T7:u=(t-T6)/(T7-T6);v=io(u)*.6+.4*u;return mix((-10.6,-7.2,1.0),(-7.4,-8.6,1.2),v),mix((-1.6,-1,1.55),(-.6,-1,1.25),v),42,1.5,(-.6,-1.2,1)
    u=(t-T7)/(FIM-T7);return mix((-4.9,-15.9,.55),(-5.1,-17.2,.8),out(u)*.5+.5*u),(.0,-1,1.05),60,1.6,(-.3,-1.1,.2)
def estado(M,t,cam):
    J=Jx(t);hr,hc=queda(t);M['R'].location.z=hr;M['C'].location.z=hc
    cobre(M,t,J)
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        n=m.node_tree.nodes
        if 'JATO' in n:n['JATO'].outputs[0].default_value=J
        if 'MOLH' in n:n['MOLH'].outputs[0].default_value=1. if T3<=t<T4 else 0.
        if 'DZ' in n:n['DZ'].outputs[0].default_value=0 if m.name=='piso' else hc if m.name in('pintura','plastico') else hr
    for o,x,p,e,a,b in M['torroes']:
        u=(J-x)/3.2;pul=0
        if t<1.2:q=t-.30;pul=max(0,(.9*b*.5)*q-4.9*q*q)*(1 if q>0 else 0)*(e.x<.06)
        o.hide_render=u>=1
        if u<1:u=cl(u);o.scale=e*(1-u**2);o.location=p+V((a*3*u,-a*u,b*.35*sin(pi*u)+pul))
    M['G'].rotation_euler=(0,radians(34)*io((t-T4)/(T6-T4))+radians(10)*cl((t-T7)/(FIM-T7))**1,0)
    L=M['L'];v=L['varre'];v.hide_render=not(T4<=t<T6);
    if t<T5:u=io((t-T4-.15)/1.15);x=lerp(-15,13,u)
    else:u=io((t-T5-.05)/1.15);x=lerp(12,-12,u)
    v.location=(x,-9,2.2);v.rotation_euler=(V((0,-1,.3))-v.location).to_track_quat('-Z','Y').to_euler()
    c=L['corre'];c.hide_render=not(T6<=t<T7);u=(t-T6)/(T7-T6);c.location=(lerp(-26,16,io(u*.9+.05)),-9,6.2);c.rotation_euler=(V((c.location.x+1,-1,1.6))-c.location).to_track_quat('-Z','Y').to_euler()
    k=lerp(1,.62,io((t-T7)/.6)) if t>=T7 else .75 if T6<=t<T7 else 1
    L['roxo'].data.energy=900*k;L['contra'].data.energy=1300*k
    jorra(M,t,cam)
if __name__=='__main__':
    pasta,w,h,am=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);qs=[]
    for a in sys.argv[5:]:
        if '-' in a:i,j=a.split('-');qs+=range(int(i),int(j))
        else:qs.append(int(a))
    os.makedirs(pasta,exist_ok=True);t0=time.time();M=montar();print('MONTOU %.0f'%(time.time()-t0),flush=True)
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=am;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.max_bounces=6;c.glossy_bounces=4;c.diffuse_bounces=2;c.transmission_bounces=3;c.transparent_max_bounces=24;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.render.resolution_x,s.render.resolution_y=w,h;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;mundo('studio_small_09.hdr',.10,3.8)
    d=bpy.data.cameras.new('c');d.sensor_fit='HORIZONTAL';d.dof.use_dof=True;cam=bpy.data.objects.new('c',d);bpy.context.collection.objects.link(cam);s.camera=cam
    for q in qs:
        arq='%s/%04d.png'%(pasta,q)
        if os.path.exists(arq):continue
        t=q/FPS;p,al,le,f,fo=camera(t);cam.location=p;cam.rotation_euler=(V(al)-V(p)).to_track_quat('-Z','Y').to_euler();d.lens=le;d.dof.aperture_fstop=f*.1;d.dof.focus_distance=(V(fo)-V(p)).length
        estado(M,t,cam);c.seed=q;t1=time.time();s.render.filepath=pasta+'/_tmp%d.png'%os.getpid();bpy.ops.render.render(write_still=True);os.replace(s.render.filepath,arq);print('Q %d %.1f'%(q,time.time()-t1),flush=True)
