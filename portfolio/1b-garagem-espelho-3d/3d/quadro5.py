import sys,time;import numpy as np;sys.path.insert(0,sys.path[0]);import roda;from roda import *
MT='/tmp/claude-0/s/699197924864/scratchpad/pf/mat/'
IM={}
def img(n,cor=False):
    if n not in IM:
        i=bpy.data.images.load(MT+n)
        if not cor:i.colorspace_settings.name='Non-Color'
        IM[n]=i
    return IM[n]
MASC=dict(x0=-7.,x1=7.,z0=-3.6,z1=6.4,n=448)
def masc_img():
    if 'MASC' not in bpy.data.images:i=bpy.data.images.new('MASC',MASC['n'],MASC['n'],float_buffer=True,is_data=True);i.pixels.foreach_set(np.zeros(MASC['n']**2*4,np.float32));i.update()
    return bpy.data.images['MASC']
def masc_no(N,L,X,H):# R = sujeira removida, G = espuma fina, B = seco
    c=N.new('ShaderNodeCombineXYZ')
    for k,(s_,a,b) in enumerate(((X,MASC['x0'],MASC['x1']),(H,MASC['z0'],MASC['z1']))):q=N.new('ShaderNodeMath');q.operation='MULTIPLY_ADD';L.new(s_,q.inputs[0]);q.inputs[1].default_value=1/(b-a);q.inputs[2].default_value=-a/(b-a);L.new(q.outputs[0],c.inputs[k])
    t=N.new('ShaderNodeTexImage');t.image=masc_img();t.extension='EXTEND';L.new(c.outputs[0],t.inputs[0]);sp=N.new('ShaderNodeSeparateColor');L.new(t.outputs[0],sp.inputs[0]);return sp.outputs
def espuminha(N,L,P,G,src,fina=False):# película de espuma com bolhas
    d=N.new('ShaderNodeBsdfPrincipled');d.inputs['Base Color'].default_value=(.86,.85,.93,1);d.inputs['Roughness'].default_value=.35;d.inputs['Subsurface Weight'].default_value=.3;d.inputs['Subsurface Scale'].default_value=.1;d.inputs['Coat Weight'].default_value=.4
    v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=17;L.new(P,v.inputs['Vector']);z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=5;z.inputs['Detail'].default_value=7;L.new(P,z.inputs[0])
    a=N.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';L.new(v.outputs['Distance'],a.inputs[0]);a.inputs[1].default_value=-.8;L.new(z.outputs[0],a.inputs[2]);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.7;b.inputs['Distance'].default_value=.08;L.new(a.outputs[0],b.inputs['Height']);L.new(b.outputs[0],d.inputs['Normal'])
    e=N.new('ShaderNodeMath');e.operation='MULTIPLY_ADD';L.new(z.outputs[0],e.inputs[0]);e.inputs[1].default_value=.7;e.inputs[2].default_value=-.18;v2=N.new('ShaderNodeTexVoronoi');v2.inputs['Scale'].default_value=9;L.new(P,v2.inputs['Vector']);mm=N.new('ShaderNodeMath');mm.operation='MULTIPLY_ADD';L.new(v2.outputs['Distance'],mm.inputs[0]);mm.inputs[1].default_value=-.62;L.new(e.outputs[0],mm.inputs[2]);f=N.new('ShaderNodeMath');f.operation='ADD';L.new(G,f.inputs[0]);L.new(mm.outputs[0],f.inputs[1]);r_=N.new('ShaderNodeMapRange');r_.interpolation_type='SMOOTHSTEP';L.new(f.outputs[0],r_.inputs[0]);r_.inputs[1].default_value=.40;r_.inputs[2].default_value=.56
    if fina:# na pintura: bolhas miúdas de tamanhos diferentes, película meio transparente e riscos da luva
        v.inputs['Scale'].default_value=30;v2.inputs['Scale'].default_value=24;v2.inputs['Randomness'].default_value=1;mm.inputs[1].default_value=-.50;b.inputs['Distance'].default_value=.06;b.inputs['Strength'].default_value=.9
        r_.inputs[1].default_value=.30;r_.inputs[2].default_value=.86;d.inputs['Roughness'].default_value=.22
    m=N.new('ShaderNodeMath');m.operation='MULTIPLY';g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';L.new(G,g.inputs[0]);g.inputs[1].default_value=.02;L.new(r_.outputs[0],m.inputs[0]);L.new(g.outputs[0],m.inputs[1]);x=N.new('ShaderNodeMixShader');L.new(m.outputs[0],x.inputs[0]);L.new(src,x.inputs[1]);L.new(d.outputs[0],x.inputs[2]);return x.outputs[0]
def sujar(m,forca=1.,escala=1.):
    corpo_=m.name=='pintura';chao=m.name=='piso'
    t,N,L,b=nos(m);out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];g=N.new('ShaderNodeNewGeometry');dzv=N.new('ShaderNodeValue');dzv.name='DZ';dzv.outputs[0].default_value=0;dzc=N.new('ShaderNodeCombineXYZ');L.new(dzv.outputs[0],dzc.inputs[2]);dzs=N.new('ShaderNodeVectorMath');dzs.operation='SUBTRACT';L.new(g.outputs['Position'],dzs.inputs[0]);L.new(dzc.outputs[0],dzs.inputs[1]);P=dzs.outputs[0]
    def M(op,a,bb=None,c=None,cl=False):
        q=N.new('ShaderNodeMath');q.operation=op;q.use_clamp=cl
        for i,x in enumerate((a,bb,c)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:L.new(x,q.inputs[i])
        return q.outputs[0]
    def R(x,a,bb,c=0,d=1):
        q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';L.new(x,q.inputs[0])
        for i,v in enumerate((a,bb,c,d)):q.inputs[i+1].default_value=v
        return q.outputs[0]
    def T(n,esc,cor=False):
        mp=N.new('ShaderNodeVectorMath');mp.operation='SCALE';mp.inputs['Scale'].default_value=esc;L.new(P,mp.inputs[0]);q=N.new('ShaderNodeTexImage');q.image=img(n,cor);q.projection='BOX';q.projection_blend=.3;L.new(mp.outputs[0],q.inputs[0]);return q.outputs[0]
    def Z(esc,det=8,ro=.6,vec=P):
        q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=esc;q.inputs['Detail'].default_value=det;q.inputs['Roughness'].default_value=ro;L.new(vec,q.inputs['Vector']);return q.outputs['Fac']
    s=N.new('ShaderNodeSeparateXYZ');L.new(P,s.inputs[0]);X,Y,H=s.outputs
    r=M('SQRT',M('ADD',M('MULTIPLY',X,X),M('MULTIPLY',H,H)));an=M('ARCTAN2',H,X)
    n1,n2=Z(.6),Z(6,10,.68)
    # respingos: jogados para fora a partir da roda (coordenada polar esticada)
    cb=N.new('ShaderNodeCombineXYZ');L.new(M('MULTIPLY',an,9),cb.inputs[0]);L.new(M('MULTIPLY',r,1.7),cb.inputs[1]);dz=N.new('ShaderNodeTexNoise');dz.inputs['Scale'].default_value=1.5;dz.inputs['Detail'].default_value=4;L.new(P,dz.inputs['Vector']);dv=N.new('ShaderNodeVectorMath');dv.operation='MULTIPLY_ADD';L.new(dz.outputs['Color'],dv.inputs[0]);dv.inputs[1].default_value=(2.6,2.6,2.6);L.new(cb.outputs[0],dv.inputs[2]);jr=M('ADD',M('MULTIPLY',Z(1.1,7,.66,dv.outputs[0]),.72),M('MULTIPLY',Z(2.6,6,.6),.28))
    def gotas(esc,rm,seed,cai):
        c2=N.new('ShaderNodeCombineXYZ');L.new(M('MULTIPLY',an,4.6),c2.inputs[0]);L.new(M('MULTIPLY',r,.62),c2.inputs[1]);c2.inputs[2].default_value=seed
        ad=N.new('ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';L.new(dz.outputs['Color'],ad.inputs[0]);ad.inputs[1].default_value=(.5,.5,0);L.new(c2.outputs[0],ad.inputs[2]);q=N.new('ShaderNodeTexVoronoi');q.inputs['Scale'].default_value=esc;L.new(ad.outputs[0],q.inputs['Vector']);sc=N.new('ShaderNodeSeparateColor');L.new(q.outputs['Color'],sc.inputs[0]);rr=M('MULTIPLY',M('MULTIPLY',M('POWER',sc.outputs[0],3.),rm),cai);return R(M('SUBTRACT',rr,q.outputs['Distance']),.0,.025)
    vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=4.2;L.new(P,vo.inputs['Vector']);gota=M('SUBTRACT',M('MULTIPLY',Z(2.1,2),.42),vo.outputs['Distance'])
    if corpo_:
        perto=M('ADD',R(r,3.7,6.3,1,0),R(H,-2.2,1.2,.75,0))
        x=M('ADD',M('ADD',M('MULTIPLY',jr,.95),M('MULTIPLY',n2,.40)),M('MULTIPLY',perto,.52));gr=R(x,1.07,1.13);cai=R(M('ADD',r,M('MULTIPLY',n1,2.5)),4.9,7.6,1,0);pg=M('MAXIMUM',M('MAXIMUM',gotas(1.6,.34,1.,cai),gotas(3.3,.44,5.,cai)),gotas(6.5,.5,9.,cai));gr=M('MAXIMUM',gr,pg);po=R(M('ADD',perto,M('MULTIPLY',n1,.6)),.35,1.5,0,.55)
    elif chao:
        dx=M('MULTIPLY',X,.30);dy=M('MULTIPLY',M('ADD',Y,1.6),.55);q=M('SQRT',M('ADD',M('MULTIPLY',dx,dx),M('MULTIPLY',dy,dy)))
        x=M('ADD',M('ADD',M('MULTIPLY',n1,.55),M('MULTIPLY',n2,.75)),R(q,.1,1.7,.55,0));gr=R(x,.98,1.10);po=R(x,.72,1.05,0,.5)
    else:
        x=M('ADD',M('ADD',M('MULTIPLY',n1,1.2),M('MULTIPLY',n2,.6)),M('MULTIPLY',H,-.05));gr=R(x,.98-.2*forca,1.12-.2*forca);mt=m.name in('disco','usinado');po=R(n1,.2,.6,.68 if mt else .45*min(1,forca),.93 if mt else .8*min(1,forca))
    seco=T('brown_mud_dry_Diffuse.jpg',.30,True);umido=T('brown_mud_03_Diffuse.jpg',.30,True);al=T('brown_mud_03_Displacement.jpg',.30)
    mxc=N.new('ShaderNodeMix');mxc.data_type='RGBA';L.new(R(n1,.42,.60),mxc.inputs[0]);L.new(seco,mxc.inputs[6]);L.new(umido,mxc.inputs[7])
    hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.82;hs.inputs['Value'].default_value=.62;L.new(mxc.outputs[2],hs.inputs['Color'])
    d=N.new('ShaderNodeBsdfPrincipled');L.new(hs.outputs[0],d.inputs['Base Color']);L.new(R(n1,.42,.60,.85,.38),d.inputs['Roughness']);d.inputs['Specular IOR Level'].default_value=.4
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=1;bp.inputs['Distance'].default_value=.06 if corpo_ else .09;L.new(M('ADD',M('MULTIPLY',gr,.55),M('ADD',M('MULTIPLY',al,.7),M('MULTIPLY',n2,.45))),bp.inputs['Height']);L.new(bp.outputs[0],d.inputs['Normal'])
    pd=N.new('ShaderNodeBsdfPrincipled');pd.inputs['Base Color'].default_value=(.20,.145,.10,1);pd.inputs['Roughness'].default_value=.9
    jv=N.new('ShaderNodeValue');jv.name=jv.label='JATO';jv.outputs[0].default_value=-50
    fr=M('ADD',M('ADD',X,M('MULTIPLY',M('SUBTRACT',n1,.5),2.2)),M('MULTIPLY',M('SUBTRACT',n2,.5),.8));mR,mG,mB=masc_no(N,L,X,H);w0=R(M('SUBTRACT',fr,jv.outputs[0]),-.05,.12);w=M('MULTIPLY',w0,M('SUBTRACT',1,mR))
    if corpo_:
        c=M('ADD',M('ADD',X,4.75),M('MULTIPLY',M('POWER',M('ABSOLUTE',M('SUBTRACT',H,2.2)),2.0),-.035));ac=M('ABSOLUTE',c)
        b2=N.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.9;b2.inputs['Distance'].default_value=.05;L.new(R(ac,.018,.075),b2.inputs['Height']);L.new(b.inputs['Normal'].links[0].from_socket,b2.inputs['Normal']);L.new(b2.outputs[0],b.inputs['Normal']);L.new(b2.outputs[0],b.inputs['Coat Normal'])
        dk=N.new('ShaderNodeBsdfDiffuse');dk.inputs[0].default_value=(.002,.002,.003,1);ms=N.new('ShaderNodeMixShader');L.new(R(ac,.016,.024,1,0),ms.inputs[0]);L.new(out.inputs[0].links[0].from_socket,ms.inputs[1]);L.new(dk.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],out.inputs[0])
        ds=N.new('ShaderNodeDisplacement');ds.inputs['Midlevel'].default_value=0;ds.inputs['Scale'].default_value=.06;L.new(M('MULTIPLY',M('MULTIPLY',R(x,1.11,1.55),w),M('ADD',.45,M('MULTIPLY',Z(3.0,2,.4),1.0))),ds.inputs['Height']);L.new(ds.outputs[0],out.inputs['Displacement']);m.displacement_method='BOTH'
    es=None
    if corpo_:# gotas de água paradas na pintura, só onde o jato já passou
        mv=N.new('ShaderNodeValue');mv.name='MOLH';mv.outputs[0].default_value=0;pv=b.inputs['Coat Normal'].links[0].from_socket if b.inputs['Coat Normal'].links else b.inputs['Normal'].links[0].from_socket
        hs_=[]
        for ec,rm in((5.5,.40),(11,.42)):
            q=N.new('ShaderNodeTexVoronoi');q.inputs['Scale'].default_value=ec;L.new(P,q.inputs['Vector']);c3=N.new('ShaderNodeSeparateColor');L.new(q.outputs['Color'],c3.inputs[0]);rr=M('MULTIPLY',M('POWER',c3.outputs[1],2.2),rm);k=M('DIVIDE',q.outputs['Distance'],M('MAXIMUM',rr,.02));hs_.append(M('MULTIPLY',M('SQRT',M('SUBTRACT',1,M('MULTIPLY',k,k),cl=True)),M('DIVIDE',rr,ec)))
        bg_=N.new('ShaderNodeBump');bg_.inputs['Strength'].default_value=1;bg_.inputs['Distance'].default_value=1.1;L.new(M('MULTIPLY',M('MULTIPLY',M('MAXIMUM',*hs_),mv.outputs[0]),M('MULTIPLY',M('SUBTRACT',1,w0),M('SUBTRACT',1,mB))),bg_.inputs['Height']);L.new(pv,bg_.inputs['Normal']);L.new(bg_.outputs[0],b.inputs['Coat Normal']);L.new(bg_.outputs[0],b.inputs['Normal'])
    src=out.inputs[0].links[0].from_socket
    for fac,sh in((po,pd),(gr,d)):
        mx=N.new('ShaderNodeMixShader');L.new(M('MULTIPLY',fac,w),mx.inputs[0]);L.new(src,mx.inputs[1]);L.new(sh.outputs[0],mx.inputs[2]);src=mx.outputs[0]
    if es is not None:
        mx=N.new('ShaderNodeMixShader');L.new(es,mx.inputs[0]);L.new(src,mx.inputs[1]);L.new(ed.outputs[0],mx.inputs[2]);src=mx.outputs[0]
    if not chao:src=espuminha(N,L,P,mG,src,corpo_)
    L.new(src,out.inputs[0]);return m
roda.sujar=sujar
def painel(n,loc,alvo,tam,cor,forca,pot=1.6):# softbox com degradê nas bordas
    m=bpy.data.materials.new(n);m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*cor,1);L.new(e.outputs[0],o.inputs[0])
    c=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(c.outputs['Generated'],s.inputs[0]);prev=None
    for k in(0,1):
        a=N.new('ShaderNodeMath');a.operation='PINGPONG';L.new(s.outputs[k],a.inputs[0]);a.inputs[1].default_value=.5;q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHERSTEP';L.new(a.outputs[0],q.inputs[0]);q.inputs[2].default_value=.5 if k else (.5 if n=='chave' else .28);v=q.outputs[0]
        if prev:z=N.new('ShaderNodeMath');z.operation='MULTIPLY';L.new(prev,z.inputs[0]);L.new(v,z.inputs[1]);v=z.outputs[0]
        prev=v
    z=N.new('ShaderNodeMath');z.operation='MULTIPLY';L.new(prev,z.inputs[0]);z.inputs[1].default_value=forca;L.new(z.outputs[0],e.inputs[1])
    a,b=tam[0]/2,tam[1]/2;ob=mesh(n,[(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[(0,1,2,3)],m,sm=False);ob.location=loc;ob.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();ob.visible_camera=False;return ob
def mundo(h,f,rot=0):
    W=bpy.context.scene.world;N,L=W.node_tree.nodes,W.node_tree.links;e=N.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(MT+h);c=N.new('ShaderNodeTexCoord');m=N.new('ShaderNodeMapping');m.inputs['Rotation'].default_value[2]=rot;L.new(c.outputs['Generated'],m.inputs[0]);L.new(m.outputs[0],e.inputs[0]);bg=N['Background'];L.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=f
def acaba(M):
    import bmesh
    o=bpy.data.objects['lataria'];b=bmesh.new();b.from_mesh(o.data);g=b.verts[:]+b.edges[:]+b.faces[:]
    bmesh.ops.bisect_plane(b,geom=g,plane_co=(0,0,-1.95),plane_no=(0,0,1),clear_inner=True);b.to_mesh(o.data);b.free()
    # saia lateral e lábio do para-lama
    for x0,x1 in((-20,-3.42),(3.42,20)):
        v=[];f=[];pr=[(-.9,-1.85),(-1.33,-1.87),(-1.37,-1.94),(-1.35,-2.14),(-1.2,-2.30),(-.6,-2.34)]
        for x in(x0,x1):
            for y,z in pr:v.append((x,y,z))
        k=len(pr)
        for j in range(k-1):f.append((j,j+1,k+j+1,k+j))
        f.append(tuple(range(k,2*k)));f.append(tuple(range(k))[::-1]);q=mesh('saia',v,f,M['plastico'],ang=30);bv=q.modifiers.new('b','BEVEL');bv.width=.03;bv.segments=3
    # piso: concreto real, meio molhado
    m=bpy.data.materials['piso'];N,L=m.node_tree.nodes,m.node_tree.links;p=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs['Scale'].default_value=.11;L.new(g.outputs['Position'],v.inputs[0])
    t=N.new('ShaderNodeTexImage');t.image=img('concrete_floor_worn_001_Diffuse.jpg',True);L.new(v.outputs[0],t.inputs[0]);h=N.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.42;h.inputs['Saturation'].default_value=.5;L.new(t.outputs[0],h.inputs['Color']);L.new(h.outputs[0],p.inputs['Base Color']);sujar(m)
    rod=bpy.data.collections.new('so_roda');[rod.objects.link(o) for o in bpy.data.objects if o.type in('MESH','FONT') and o.name.split('.')[0] in('pneu','barra','l','labio','tambor','raio','cubo','tampa','aneltampa','play','paraf','assento','disco','furos','pinca')]
    M['so_roda']=rod
    mb=mat('torrao',(.075,.047,.030),0,.85);T_,N_,L_,b_=nos(mb);g_=N_.new('ShaderNodeNewGeometry');im=N_.new('ShaderNodeTexImage');im.image=img('brown_mud_dry_Diffuse.jpg',True);im.projection='BOX';L_.new(g_.outputs['Position'],im.inputs[0]);hh=N_.new('ShaderNodeHueSaturation');hh.inputs['Value'].default_value=.55;L_.new(im.outputs[0],hh.inputs['Color']);L_.new(hh.outputs[0],b_.inputs['Base Color'])
    fm=[]
    for q in range(7):
        rd=random.Random(50+q);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);o=bpy.context.object;c=[V((rd.gauss(0,1),rd.gauss(0,1),rd.gauss(0,1))).normalized() for _ in range(9)];h=[rd.uniform(.55,.95) for _ in c]
        for v in o.data.vertices:
            n=v.co.normalized();k=1.
            for a,b in zip(c,h):
                d=n.dot(a)
                if d>.2:k=min(k,b/d)   # facetas: lasca de barro seco
            v.co=n*k*(1+.05*sin(9*n.x+q)*cos(11*n.y))
        o.data.materials.append(mb);o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons));fm.append(o.data);bpy.data.objects.remove(o)
    M['torroes']=[]
    for i in range(420):
        rd=random.Random(900+i);x=rd.gauss(0,2.4);y=-1.5+rd.gauss(-.2,1.1);t=.014+.11*rd.random()**5;rt=(rd.uniform(-.4,.4),rd.uniform(-.4,.4),rd.uniform(0,6.3));e=(t*rd.uniform(.8,1.5),t*rd.uniform(.8,1.3),t*rd.uniform(.45,.8))
        if abs(y)<1.3 and abs(x)<.8:continue
        o=bpy.data.objects.new('torrao',fm[i%7]);bpy.context.collection.objects.link(o);o.location=(x,y,-3.365+t*.3);o.rotation_euler=rt;o.scale=e;M['torroes'].append((o,x,V(o.location),V(e),rd.uniform(.5,1.4),rd.uniform(1,3)))
    luz('piso',(-5,-8,7),(-1,-5,-3.4),(5,5),(.85,.72,1),420).visible_glossy=False
if __name__=='__main__':
    import os;FZ=float(os.environ.get('FZ',9));FF=float(os.environ.get('FF',7))
    x,arq,w,h,am=float(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
    M=cena();corpo(M);garagem(M);acaba(M);so=lambda o:setattr(o.light_linking,'receiver_collection',M['so_roda']);b=M['pintura'].node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.225,.003,.53,1);b.inputs['Metallic'].default_value=.55;b.inputs['Roughness'].default_value=.30
    painel('faixa',(2,-8.5,FZ),(0,-1,1.5),(44,1.5),(.97,.96,1),FF);so(painel('chave',(-9,-11,3),(0,-1,.2),(3,9),(1,.95,.88),11));pf=luz('pneu',(1,-9,-2.2),(0,-1,-2.0),(9,2.2),(.86,.80,1),400);so(pf);painel('baixo',(3,-13,-1.2),(0,-1,-1),(14,1.6),(.8,.75,1),2.2)
    luz('roxo',(10,-3,2.5),(0,-1,0),(1.2,8),(.62,.20,1),900);luz('contra',(-9,7,6),(0,0,1),(2,8),(.68,.38,1),1300);luz('dentro',(-3.4,-2.6,3.9),(0,.2,.3),(.8,.8),(1,.93,.85),70).visible_glossy=False
    jato(x);R0=bpy.ops.render.render;W0=bpy.data.worlds
    s=bpy.context.scene;o_new=roda.render
    # render() cria o mundo; aplica o HDRI logo antes de disparar
    import types;src=__import__('inspect').getsource(o_new).replace("bpy.ops.render.render(write_still=True)","mundo('studio_small_09.hdr',.10,HR);bpy.ops.render.render(write_still=True)");ns=dict(roda.__dict__,mundo=mundo,HR=float(os.environ.get('HR',2.2)));exec(src,ns)
    t=time.time();ns['render'](arq,w,h,am,*((( -5.0,-16.5,.9),(.0,-1,.62),60,1.6,(-.3,-1.1,.2)) if not os.environ.get('MACRO') else ((-4.6,-7.2,1.5),(.15,-.9,.55),62,1.1,(.0,-.72,.1))));print('TEMPO',time.time()-t)
