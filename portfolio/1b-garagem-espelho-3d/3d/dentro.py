import sys,os,time,math,random;import numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import quadro5 as Q;from quadro5 import *;from quadro5 import painel,mundo,img,masc_no,espuminha,MASC
def cl(x):return max(0.,min(1.,x))
def io(x):x=cl(x);return x*x*x*(x*(6*x-15)+10)
def mix(a,b,t):return tuple(lerp(p,q,t) for p,q in zip(a,b))
def limpa():bpy.ops.wm.read_factory_settings(use_empty=True);Q.IM.clear()
def fios(n,pos,raio,m,pai=None):# pos: (n,k,3)
    k=pos.shape[1];c=bpy.data.hair_curves.new(n);c.add_curves([k]*len(pos));c.position_data.foreach_set('vector',pos.astype(np.float32).ravel());c.points.foreach_set('radius',np.broadcast_to(np.asarray(raio,np.float32),pos.shape[:2]).astype(np.float32).ravel());c.materials.append(m);o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.parent=pai;return o
def refaz(o,pos):o.data.position_data.foreach_set('vector',pos.astype(np.float32).ravel());o.data.update_tag()
def vazio(n):o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);return o
def couro(n,cor,esc=.55,ro=.42):
    m=mat(n,cor,0,ro,Specular_IOR_Level=.5,Coat_Weight=.12,Coat_Roughness=.25);t,N,L,b=nos(m);c=N.new('ShaderNodeTexCoord');v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs['Scale'].default_value=esc;L.new(c.outputs['Object'],v.inputs[0])
    def T(a):q=N.new('ShaderNodeTexImage');q.image=img(a);q.projection='BOX';q.projection_blend=.3;L.new(v.outputs[0],q.inputs[0]);return q.outputs[0]
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.02;L.new(T('brown_leather_Displacement.jpg'),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    r=N.new('ShaderNodeMapRange');L.new(T('brown_leather_Rough.jpg'),r.inputs[0]);r.inputs[1].default_value=.2;r.inputs[2].default_value=.8;r.inputs[3].default_value=ro-.14;r.inputs[4].default_value=ro+.12;L.new(r.outputs[0],b.inputs['Roughness']);return m
def poeira(m,cor=(.30,.25,.19),dens=.75,eixo='X',esc=1.,nome='PASSOU'):# camada que some por onde a ferramenta passa
    t,N,L,b=nos(m);out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0])
    def M(op,a,bb=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,bb)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:L.new(x,q.inputs[i])
        return q.outputs[0]
    def Z(e,d=8,r=.65):q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=e*esc;q.inputs['Detail'].default_value=d;q.inputs['Roughness'].default_value=r;L.new(g.outputs['Position'],q.inputs[0]);return q.outputs['Fac']
    def R(x,a,bb,c=0,d=1):
        q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';L.new(x,q.inputs[0])
        for i,v in enumerate((a,bb,c,d)):q.inputs[i+1].default_value=v
        return q.outputs[0]
    n1,n2=Z(.9),Z(9);f=R(M('ADD',n1,M('MULTIPLY',n2,.35)),.42,.95,.25*dens,dens);mR,mG,mB=masc_no(N,L,s.outputs['X'],s.outputs['Z']);w=M('SUBTRACT',1,mR)
    d=N.new('ShaderNodeBsdfPrincipled');d.inputs['Base Color'].default_value=(*cor,1);d.inputs['Roughness'].default_value=.95;bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.02;L.new(n2,bp.inputs['Height']);L.new(bp.outputs[0],d.inputs['Normal'])
    mx=N.new('ShaderNodeMixShader');L.new(M('MULTIPLY',f,w),mx.inputs[0]);L.new(out.inputs[0].links[0].from_socket,mx.inputs[1]);L.new(d.outputs[0],mx.inputs[2]);L.new(espuminha(N,L,g.outputs['Position'],mG,mx.outputs[0]),out.inputs[0]);return m
def passou(x,nome='PASSOU'):
    for m in bpy.data.materials:
        if m.use_nodes and nome in m.node_tree.nodes:m.node_tree.nodes[nome].outputs[0].default_value=x
ROXO=(.20,.02,.72)
# ---- pincel de detalhamento: cabo torneado + cerdas. ponta em z=0, cabo para +z
def pincel(esc=1.,cor=(.86,.82,.74),n=5200):
    P=vazio('PINCEL');rd=np.random.default_rng(1);pt=mat('cabo',(.012,.012,.015),0,.22,Coat_Weight=1.,Coat_Roughness=.05);rx=mat('anelp',ROXO,.3,.25,Coat_Weight=1.);me=mat('virola',(.72,.72,.76),1,.20)
    def T(n,pf,m,seg=96):
        o=lathe(n,[(r,z) for r,z in pf],m,seg=seg,ang=40);o.rotation_euler=(pi/2,0,0);o.parent=P;return o
    T('virola',[(.0,1.12),(.255,1.12),(.265,1.14),(.265,1.30),(.275,1.31),(.275,1.35),(.265,1.36),(.265,1.60),(.25,1.63)],me);T('anelp',[(.25,1.63),(.268,1.64),(.268,1.72),(.25,1.73)],rx)
    T('cabo',[(.24,1.73),(.25,1.78),(.27,2.0),(.25,2.5),(.19,3.1),(.17,3.5),(.21,4.1),(.23,4.5),(.19,4.75),(.09,4.86),(0,4.88)],pt)
    a=rd.random(n)*2*pi;r=np.sqrt(rd.random(n))*.235;x0,y0=r*np.cos(a),r*np.sin(a);sp=1.35+.25*rd.random(n);k=7;u=np.linspace(0,1,k)[None,:];L_=1.18+.10*rd.random(n)-.10*(r/.235)**2
    base=np.stack([x0[:,None]*(1+(sp[:,None]-1)*u**1.6)+rd.normal(0,.02,(n,1))*u,y0[:,None]*(1+(sp[:,None]-1)*u**1.6)+rd.normal(0,.02,(n,1))*u,1.18-L_[:,None]*u],-1)
    ce=mat('cerda',cor,0,.45,Specular_IOR_Level=.4);o=fios('cerdas',base,(np.linspace(.0062,.003,k)),ce,P);P['k']=k;P.scale=(esc,)*3
    def dobra(dx,dy=0.,amassa=0.):# pontas ficam para trás e abrem quando encosta
        q=base.copy();w=u[0]**2.2;q[...,0]+=dx*w;q[...,1]+=dy*w;q[...,2]+=(np.hypot(dx,dy)*.45+amassa)*w;q[...,:2]*=(1+amassa*1.6*w)[None,:,None];refaz(o,q)
    return P,dobra
# ---- banco
def banco():
    M={};M['c1']=poeira(couro('couro',(.022,.020,.027)),(.26,.22,.17),.62);M['c2']=poeira(couro('couro2',(.022,.020,.027)),(.26,.22,.17),.5);M['li']=mat('linha',(.40,.10,1.0),0,.5)
    def almofada(n,W,H,prof,gomos,m,NX=360,NY=440):
        # superfície estofada: aba lateral alta, centro em gomos costurados
        xs=np.linspace(-1,1,NX);ys=np.linspace(-1,1,NY);X,Y=np.meshgrid(xs,ys);ce=.60
        # encosta na borda arredondada os pontos que sobram (senão a borda fica serrilhada)
        fo=lambda k:np.abs(X*k)**6+np.abs(Y*k)**(6*H/W);k0,k1=np.zeros_like(X),np.ones_like(X)
        for _ in range(26):km=(k0+k1)/2;c_=fo(km)<.9985;k0,k1=np.where(c_,km,k0),np.where(c_,k1,km)
        k_=np.where(fo(1.)<.9985,1.,k0);fora=fo(1.)>=.9985;X,Y=X*k_,Y*k_
        borda=np.clip(1-(np.abs(X)**6+np.abs(Y)**(6*H/W))**1.0,0,1)**.45
        aba=.46*np.exp(-((np.abs(X)-.80)/.15)**2)*(1-.35*np.clip(Y,0,1)**3);D=prof*borda+aba*borda
        dentro=np.abs(X)<ce;ax=X/ce;fx=np.abs(np.sin(ax*gomos*pi/2+pi/2*(gomos%2==0)))
        di=1-np.minimum(np.abs(((ax*3.0+Y*H/W/ce*3.0)/1.0)%1-.5),np.abs(((ax*3.0-Y*H/W/ce*3.0)/1.0)%1-.5))*2 # losangos
        costura=np.exp(-((1-di)/.10)**2);puf=.085*(1-costura)*(np.clip(1-di,0,1)**.35)
        faixa=np.exp(-((np.abs(X)-ce)/.012)**2);lim=smoothA((ce-np.abs(X))/.05)
        D=D+np.where(dentro,puf*lim,0)-.075*faixa-.02*np.exp(-((np.abs(X)-.965)/.010)**2)
        v=np.stack([X*W,-D,Y*H],-1).reshape(-1,3);ii=np.arange(NX*NY).reshape(NY,NX);q=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4)
        fx_=(np.abs(X)**6+np.abs(Y)**(6*H/W)).reshape(-1);o=mesh(n,v.tolist(),q[~fora.reshape(-1)[q].all(1)].tolist(),m);sd=o.modifiers.new('e','SOLIDIFY');sd.thickness=.05;sd.offset=-1
        def prof_(x,y):i,j=int((x+1)/2*(NX-1)),int((y+1)/2*(NY-1));return D[min(max(j,0),NY-1),min(max(i,0),NX-1)]
        # pontos de linha: cápsulas roxas ao lado das costuras retas e nos losangos
        pts=[]
        for sx in(-1,1):
            for de in(-.022,.022):
                y=-.93
                while y<.93:pts.append(((sx*(ce+de)*W,y*H),(0,1)));y+=.085/H
        per=ce*W/3.0   # passo do losango em unidades
        for s in(1,-1):
            for k in range(-14,15):
                # ax*3 + s*Y*H/W/ce*3 = k+.5  ->  x + s*z = (k+.5)*per
                c=(k+.5)*per;l=-H*.95
                while l<H*.95:
                    x=c-s*l
                    if abs(x)<ce*W*.955:pts.append(((x,l),(-s,1)))
                    l+=.085*.707
        va,fa=[],[]
        for (x,z),(dx,dz) in pts:
            n_=sqrt(dx*dx+dz*dz);dx/=n_;dz/=n_;y=-prof_(x/W,z/H)-.004;y1=-prof_((x+dx*.024)/W,(z+dz*.024)/H)-.004;y0=-prof_((x-dx*.024)/W,(z-dz*.024)/H)-.004;k=len(va);w=.0085
            for q_ in range(5):
                u=q_/4;yy=lerp(y0,y1,u)-.006*sin(pi*u);cx,cz=x+dx*.026*(2*u-1),z+dz*.026*(2*u-1);rr=w*(.35+.65*sin(pi*(.12+.76*u)))
                for a in range(6):b=a*pi/3;va.append((cx-dz*rr*cos(b),yy-rr*sin(b),cz+dx*rr*cos(b)))
            for q_ in range(4):
                for a in range(6):fa.append((k+q_*6+a,k+q_*6+(a+1)%6,k+q_*6+6+(a+1)%6,k+q_*6+6+a))
        l=mesh(n+'_linha',va,fa,M['li']);l.parent=o;return o
    M['enc']=almofada('encosto',2.3,3.1,.42,0,M['c1']);M['enc'].rotation_euler=(radians(-14),0,0);M['enc'].location=(0,.75,3.2)
    M['ass']=almofada('assento_',2.35,2.0,.44,0,M['c1']);M['ass'].rotation_euler=(radians(-84),0,0);M['ass'].location=(0,-1.6,-.05)
    M['cab']=almofada('cabeca',1.15,.66,.40,0,M['c2'],220,140);M['cab'].rotation_euler=(radians(-12),0,0);M['cab'].location=(0,1.55,7.35)
    cr=mat('haste',(.8,.8,.84),1,.12)
    for x in(-.42,.42):o=lathe('haste',[(.055,0),(.055,1.3)],cr,seg=32);o.rotation_euler=(pi/2-radians(12),0,0);o.location=(x,1.55,5.95)
    return M
def smoothA(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def fundo_dark():
    p=mat('fundo',(.012,.010,.018),0,.6);mesh('fundo',[(-30,9,-6),(30,9,-6),(30,9,25),(-30,9,25)],[(0,1,2,3)],p)
def pronto(w,h,am,hd=.6):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=am;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.max_bounces=6;c.glossy_bounces=4;c.diffuse_bounces=2;c.transmission_bounces=4;c.transparent_max_bounces=24;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.render.resolution_x,s.render.resolution_y=w,h;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;mundo('studio_small_09.hdr',hd,3.8);d=bpy.data.cameras.new('c');d.sensor_fit='HORIZONTAL';d.dof.use_dof=True;cam=bpy.data.objects.new('c',d);bpy.context.collection.objects.link(cam);s.camera=cam;return cam
def filma(cam,p,al,le,f,fo,arq):
    cam.location=p;cam.rotation_euler=(V(al)-V(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=le;cam.data.dof.aperture_fstop=f*.1;cam.data.dof.focus_distance=(V(fo)-V(p)).length;bpy.context.scene.render.filepath=arq;bpy.ops.render.render(write_still=True)
# ---- saídas de ar
def saidas():
    M={};M['pa']=poeira(couro('painelc',(.018,.017,.021),.5,.5),dens=.42);M['al']=poeira(mat('aleta',(.016,.016,.018),0,.38),dens=.95,esc=1.4);M['cr']=poeira(mat('moldura',(.62,.62,.66),1,.16),dens=.55);M['li']=mat('linha',(.40,.10,1.0),0,.5);bl=mat('buraco',(.002,.002,.002),0,.9);M['led']=mat('led',(0,0,0),0,.5,Emission_Color=(.36,.08,1,1),Emission_Strength=9)
    cx=(-2.55,2.55);W,H=2.05,1.05
    def ret(w,h,r,n=10):
        p=[]
        for q,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(n+1):a=(q+i/n)*pi/2;p.append((sx*(w-r)+r*cos(a),sz*(h-r)+r*sin(a)))
        return p
    for c in cx:
        S=[]
        for w,h,r,y in((W+.02,H+.02,.34,.10),(W+.13,H+.13,.40,-.02),(W+.10,H+.10,.39,-.10),(W+.02,H+.02,.35,-.10),(W-.03,H-.03,.32,-.03),(W-.03,H-.03,.32,.9)):S.append([(c+x,y,z) for x,z in ret(w,h,r)])
        k=len(S[0]);v=[p for s in S for p in s];f=[(i*k+j,i*k+(j+1)%k,i*k+k+(j+1)%k,i*k+k+j) for i in range(5) for j in range(k)];mesh('moldura',v,f,M['cr'],ang=35)
        mesh('buraco',[(c-W,.95,-H),(c+W,.95,-H),(c+W,.95,H),(c-W,.95,H)],[(0,1,2,3)],bl)
        for i in range(6):# aletas horizontais inclinadas
            z=lerp(-H+.20,H-.20,i/5);pr=[(-.0,.050),(.05,.062),(.55,.05),(.57,0),(.55,-.03),(.05,-.045),(0,-.03),(-.015,.01)];S=[[(c+x,.03+a*cos(.30)-b*sin(.30),z+a*sin(.30)+b*cos(.30)) for a,b in pr] for x in np.linspace(-W+.03,W-.03,40)];v,f=loft(S);o=mesh('aleta',v,f,M['al'],ang=40)
        for i in range(7):x=lerp(-W+.3,W-.3,i/6);S=[[(c+x+a,.62+b,z) for a,b in((-.02,0),(.02,0),(.02,.3),(-.02,.3))] for z in(-H,H)];v,f=loft(S);mesh('aletav',v,f,M['al'],sm=False)
        o=lathe('pega',[(0,-.12),(.09,-.12),(.11,-.10),(.11,.08)],M['cr'],seg=48);o.location=(c,0,.0)
    # painel com vãos: grade com furo
    NX,NZ=420,300;xs=np.linspace(-8,8,NX);zs=np.linspace(-7,5,NZ);X,Z=np.meshgrid(xs,zs);Y=.06+.16*smoothA((Z-1.75)/.5)*0+np.where(Z>1.9,.5*(1-np.sqrt(np.clip(1-((Z-1.9)/3.2)**2,0,1)))*4.,0)-.10*np.exp(-((Z-1.75)/.18)**2)*0+.35*smoothA((-Z-1.5)/.4)
    v=np.stack([X,Y,Z],-1).reshape(-1,3);ii=np.arange(NX*NZ).reshape(NZ,NX);q=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4);cen=v[q].mean(1);fora=np.ones(len(q),bool)
    for c in cx:fora&=~((np.abs(cen[:,0]-c)<W)&(np.abs(cen[:,2])<H))
    mesh('painelc',v.tolist(),q[fora].tolist(),M['pa']);va=[];fa=[]
    x=-7.9
    while x<7.9:
        k=len(va)
        for u in range(5):
            for a in range(6):b=a*pi/3;rr=.013*(.4+.6*sin(pi*(.12+.76*u/4)));va.append((x+.10*u/4,.045-.012*sin(pi*u/4)-rr*sin(b),1.62+rr*cos(b)))
        for u in range(4):
            for a in range(6):fa.append((k+u*6+a,k+u*6+(a+1)%6,k+u*6+6+(a+1)%6,k+u*6+6+a))
        x+=.15
    mesh('linhap',va,fa,M['li']);S=[[(x,.02+.03*cos(b),-1.42+.03*sin(b)) for b in np.linspace(0,2*pi,9)[:-1]] for x in(-8,8)];v,f=loft(S);mesh('led',v,f,M['led']);return M
# ---- carpete
def carpete(n=440000):
    rd=np.random.default_rng(5);A=np.stack([rd.uniform(-4.2,4.2,n),rd.uniform(-6,6.5,n)],-1);m=mat('fibra',(.20,.185,.25),0,.60);t,N,L,b=nos(m)
    base=mat('base',(.085,.078,.105),0,.9);mesh('base',[(-9,-9,0),(9,-9,0),(9,12,0),(-9,12,0)],[(0,1,2,3)],base);h=.15*(.8+.4*rd.random(n));j=rd.normal(0,.035,(n,2));k=4;u=np.linspace(0,1,k)
    lado=np.where((np.floor((A[:,0]+4.2)/1.05)%2)==0,1,-1).astype(float)
    def pos(limpo):# limpo 0..1 por fio: penteado em listras
        dx=j[:,0]*(1-.5*limpo);dy=j[:,1]*(1-.5*limpo)+lado*.10*limpo;hh=h*(.62+.38*limpo);P=np.empty((n,k,3))
        for i,w in enumerate(u):P[:,i,0]=A[:,0]+dx*w**1.5;P[:,i,1]=A[:,1]+dy*w**1.5;P[:,i,2]=hh*w
        return P
    o=fios('carpete',pos(np.zeros(n)),np.array([.0085,.008,.007,.004]),m);return dict(o=o,A=A,pos=pos,n=n)
def aspirador():
    P=vazio('ASP');m=mat('bocal',(.014,.014,.017),0,.25,Coat_Weight=1.,Coat_Roughness=.06);cr=mat('tuboc',(.75,.75,.79),1,.14);rx=mat('anelr',ROXO,.3,.25,Coat_Weight=1.)
    def an(wx,wy,z,y0=0,n=40,e=3.2):return [(math.copysign(abs(cos(a))**(2/e),cos(a))*wx,y0+math.copysign(abs(sin(a))**(2/e),sin(a))*wy,z) for a in np.linspace(0,2*pi,n+1)[:-1]]
    S=[an(1.0,.24,.0),an(1.04,.28,.03),an(1.04,.28,.20),an(.98,.27,.30),an(.72,.26,.75,.10),an(.40,.27,1.25,.28,e=2.4),an(.30,.29,1.6,.42,e=2),an(.30,.30,1.75,.48,e=2)];v,f=loft(S);o=mesh('bocal',v,f,m,ang=45);o.parent=P
    S=[an(.33,.33,1.72+.0*i+.10*i,.47+.04*i,e=2) for i in(0,1,2)];v,f=loft(S);o=mesh('anelr',v,f,rx,ang=40);o.parent=P;S=[an(.26,.26,1.9+8*i,.55+3.53*i,e=2) for i in np.linspace(0,1,6)];v,f=loft(S);o=mesh('tuboc',v,f,cr,ang=40);o.parent=P;return P

# ---- máscara pintada pelo caminho da ferramenta
_Z=None
def grade():
    global _Z
    n=MASC['n']
    if _Z is None:
        from scipy.ndimage import zoom
        rg=np.random.default_rng(2);a=sum(zoom(rg.random((k,k)),n/k,order=3)[:n,:n]*w for k,w in((14,.5),(40,.3),(110,.2)));_Z=(a-a.min())/(a.max()-a.min())-.5
    return [*np.meshgrid(np.linspace(MASC['x0'],MASC['x1'],n),np.linspace(MASC['z0'],MASC['z1'],n)),_Z]
def traco(pts,raio,suave=.12,irr=.25):
    X,H,Z=grade();d=np.full(X.shape,99.)
    for x,z in pts:d=np.minimum(d,(X-x)**2+(H-z)**2)
    return smoothA((raio-(np.sqrt(d)+Z*irr))/suave+.5) if len(pts) else np.zeros(X.shape)
def grava(R=0,G=0,B=0):
    n=MASC['n'];a=np.zeros((n,n,4),np.float32);a[...,0]=R;a[...,1]=G;a[...,2]=B;a[...,3]=1;i=bpy.data.images['MASC'];i.pixels.foreach_set(a.ravel());i.update();i.update_tag()
# ---- luva de chenille e toalha de microfibra (almofada com fios de verdade). face de trabalho em -y local
def felpudo(nome,W,H,D,n,comp,raio,cor,ondas=.05,e=4.,seed=3):
    P=vazio(nome);rd=np.random.default_rng(seed);m=mat(nome+'_f',cor,0,.78,Sheen_Weight=.6);NX,NZ=60,60
    def sup(u,v,lado):# u,v em -1..1
        b=np.clip(1-(np.abs(u)**e+np.abs(v)**e),0,1)**.5;return np.stack([u*W,lado*D*b+ondas*np.sin(3.1*u+1.7*v)*np.cos(2.3*v)-.10*(u**2+v**2)*ondas*8*0,v*H],-1)
    for lado in(-1,1):
        u,v=np.meshgrid(np.linspace(-1,1,NX),np.linspace(-1,1,NZ));k=np.maximum((np.abs(u)**e+np.abs(v)**e)**(1/e),1e-6);q=np.minimum(1,1/k);p=sup(u*q*.999,v*q*.999,lado).reshape(-1,3);ii=np.arange(NX*NZ).reshape(NZ,NX);f=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4);o=mesh(nome,p.tolist(),f.tolist(),m);o.parent=P
    u,v=rd.uniform(-1,1,(2,n*2));ok=np.abs(u)**e+np.abs(v)**e<.995;u,v=u[ok][:n],v[ok][:n];ld=np.where(rd.random(len(u))<.55,-1.,1.);p=np.where(ld[:,None]<0,sup(u,v,-1),sup(u,v,1));d=np.stack([u**5*1.4,ld*1.0,v**5*1.4],-1)+rd.normal(0,.38,(len(u),3));d/=np.linalg.norm(d,axis=1)[:,None];k=5;w=np.linspace(0,1,k);c=comp*(.7+.6*rd.random(len(u)));q=p[:,None]+d[:,None]*(c[:,None]*w)[...,None];q[...,2]-=(w**2)[None]*c[:,None]*.45
    o=fios(nome+'_fio',q,raio*np.array([.9,1,1.05,1,.7]),m,P);return P
def luva():return felpudo('luva',1.05,1.25,.42,7500,.26,.030,(.33,.020,.62),.04)
def toalha():return felpudo('toalha',1.55,1.15,.055,110000,.13,.0075,(.36,.022,.64),.17,9.)
def motas(pts,raio,n,seed,cor=(.62,.52,.40)):# partículas de pó
    v,f=[],[];
    for (p,e) in pts:
        k=len(v);h=(p[0]*7919.3+e*104729)%1;a,b_,c_=e*(.7+.7*h),e*(.6+.8*((h*13.7)%1)),e*(.5+.6*((h*29.3)%1));v+=[(p[0]+a,p[1]+b_*.4,p[2]),(p[0]-a,p[1],p[2]+c_*.5),(p[0]+a*.3,p[1]+b_,p[2]),(p[0],p[1]-b_,p[2]-c_*.3),(p[0]-a*.4,p[1],p[2]+c_),(p[0],p[1]+b_*.3,p[2]-c_)];0 and [(p[0]+e,p[1],p[2]),(p[0]-e,p[1],p[2]),(p[0],p[1]+e,p[2]),(p[0],p[1]-e,p[2]),(p[0],p[1],p[2]+e),(p[0],p[1],p[2]-e)];f+=[(k,k+2,k+4),(k+2,k+1,k+4),(k+1,k+3,k+4),(k+3,k,k+4),(k+2,k,k+5),(k+1,k+2,k+5),(k+3,k+1,k+5),(k,k+3,k+5)]
    if 'MOTAS' in bpy.data.objects:o=bpy.data.objects['MOTAS'];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    if f:
        m=bpy.data.materials.get('mota') or mat('mota',cor,0,.8,Emission_Color=(*cor,1),Emission_Strength=.10);o=mesh('MOTAS',v,f,m,sm=False);o.name='MOTAS';o.visible_shadow=False
