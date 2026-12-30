# cena.py saida escala amostras modo(A|B|C)
import bpy,sys,math,numpy as np,cv2,random
from mathutils import Vector as V
OUT,ESC,AM,MD=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
AQ='/tmp/claude-0/s/699197924864/scratchpad/borralho/'
CF=dict(A=dict(gelo=.16,calor=20,vista=1.15,neve=1500,nev=.35),B=dict(gelo=1.0,calor=34,vista=1.5,neve=6000,nev=1.),C=dict(gelo=0.,calor=70,vista=2.1,neve=1500,nev=.7),D=dict(gelo=.16,calor=20,vista=1.15,neve=900,nev=.5))[MD]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=AM;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=8;s.cycles.transmission_bounces=8;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.cycles.sample_clamp_indirect=6
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1080,1920,ESC;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='PNG';s.render.filepath=OUT
AZ=(.30,.62,1.);BR=(1.,.22,.030)
def mat(n,cor,ru,me=0.,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(*cor,1);q['Roughness'].default_value=ru;q['Metallic'].default_value=me
    for a,b in k.items():q[a.replace('_',' ')].default_value=b
    return m
def no(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,b in k.items():n.inputs[a].default_value=b
    return n
def rel(m,alt,f,d,base=None):
    b=no(m,'ShaderNodeBump',Strength=f,Distance=d);m.node_tree.links.new(alt,b.inputs['Height'])
    if base:m.node_tree.links.new(base.outputs[0],b.inputs['Normal'])
    m.node_tree.links.new(b.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Normal']);return b
def malha(n,v,f,m,liso=True):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f) if not isinstance(v,np.ndarray) else None
    if isinstance(v,np.ndarray):
        me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype('f4').ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype('i4').ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i4')*4);me.update(calc_edges=True);me.validate()
    me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),liso));me.materials.append(m);o=bpy.data.objects.new(n,me);s.collection.objects.link(o);return o
def grade(nx,ny,fecha=True):
    i=np.arange(nx-(0 if fecha else 1));j=np.arange(ny-1);I,J=np.meshgrid(i,j);a=J*nx+I;b=J*nx+(I+1)%nx;return np.stack([a,b,b+nx,a+nx],-1).reshape(-1,4)
R=.42;HT=2.30
def perfil(z):   # raio da garrafa por altura
    z=np.asarray(z,float);r=np.full_like(z,R);p=np.clip(z/.05,0,1);r=np.where(z<.05,R-.05+.05*np.sqrt(1-(1-p)**2),r);t=np.clip((z-1.80)/.36,0,1);r=np.where(z>1.80,R-(R-.27)*(t*t*(3-2*t)),r);return r
def revolve(n,zs,rs,m,nx=256,uv=False):
    a=(np.arange(nx)/nx)*2*np.pi;A,Z=np.meshgrid(a,zs);Rr=np.repeat(np.asarray(rs)[:,None],nx,1);v=np.stack([Rr*np.sin(A),-Rr*np.cos(A),Z],-1).reshape(-1,3);f=grade(nx,len(zs));o=malha(n,v,f,m)
    if uv:
        me=o.data;u=me.uv_layers.new(name='uv');k=f.ravel();U=((k%nx)/nx+.5);cb=np.tile([0,1,1,0],len(f));U=np.where((k%nx==0)&(cb==1),1.5,U);VV=np.asarray(zs)[k//nx]/HT;u.data.foreach_set('uv',np.stack([U,VV],-1).astype('f4').ravel())
    return o
# ---------- garrafa
corpo=mat('corpo',(.012,.0125,.014),.42,0.,Coat_Weight=.25,Coat_Roughness=.28)
nt=corpo.node_tree;L=nt.links;bs=nt.nodes['Principled BSDF'].inputs
def img(m,f,cor=False):
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(AQ+f);t.image.colorspace_settings.name='Non-Color';t.interpolation='Cubic';return t
te=img(corpo,'emi.png');ts=img(corpo,'sulco.png');ti=no(corpo,'ShaderNodeTexNoise',Scale=260.,Detail=3.);co=nt.nodes.new('ShaderNodeTexCoord');L.new(co.outputs['Object'],ti.inputs['Vector'])
b=rel(corpo,ti.outputs[0],.12,.004);rel(corpo,ts.outputs[0],1.,.012,b)
rp=nt.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=0;e[0].color=(0,0,0,1);e[1].position=1;e[1].color=(1.,.235,.022,1);x=rp.color_ramp.elements.new(.35);x.color=(.30,.035,.003,1);x=rp.color_ramp.elements.new(.7);x.color=(1.,.13,.008,1)
L.new(te.outputs[0],rp.inputs[0]);L.new(rp.outputs[0],bs['Emission Color']);lp=nt.nodes.new('ShaderNodeLightPath');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=CF['calor'];mr.inputs[4].default_value=CF['vista'];L.new(lp.outputs['Is Camera Ray'],mr.inputs[0]);L.new(mr.outputs[0],bs['Emission Strength'])
if MD!='D':zs=np.concatenate([np.linspace(0,.05,24),np.linspace(.055,1.79,240),np.linspace(1.80,2.16,90)]);revolve('g',np.r_[0,zs],np.r_[0.0,perfil(zs)],corpo,512,True)
aco=mat('aco',(.62,.64,.68),.24,1.);tn=no(aco,'ShaderNodeTexNoise',Scale=30.,Detail=2.);mp=no(aco,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,40);tc=aco.node_tree.nodes.new('ShaderNodeTexCoord');aco.node_tree.links.new(tc.outputs['Object'],mp.inputs[0]);aco.node_tree.links.new(mp.outputs[0],tn.inputs[0]);rel(aco,tn.outputs[0],.08,.003)
if MD=='D':
    A0,A1=math.radians(-62),math.radians(30);NX=512          # fatia aberta (0 = frente)
    def parcial(n,zs,rs,m,uv=False,a0=None,a1=None):
        a=np.linspace(A1 if a0 is None else a0,(A0+2*np.pi) if a1 is None else a1,NX);A_,Z_=np.meshgrid(a,zs);Rr=np.repeat(np.asarray(rs)[:,None],NX,1);v=np.stack([Rr*np.sin(A_),-Rr*np.cos(A_),Z_],-1).reshape(-1,3);f=grade(NX,len(zs),False);o=malha(n,v,f,m)
        if uv:
            u=o.data.uv_layers.new(name='uv');k_=f.ravel();u.data.foreach_set('uv',np.stack([(a[k_%NX]/(2*np.pi)+.5),np.asarray(zs)[k_//NX]/HT],-1).astype('f4').ravel())
        return o
    def tampa_corte(n,zo,ro,zi,ri,m,ang):
        q=np.linspace(0,1,300);zo2=np.interp(q,np.linspace(0,1,len(zo)),zo);ro2=np.interp(q,np.linspace(0,1,len(zo)),ro);zi2=np.interp(q,np.linspace(0,1,len(zi)),zi);ri2=np.interp(q,np.linspace(0,1,len(zi)),ri);v=[];f=[]
        for a_,b_,c_,d_ in zip(ro2,zo2,ri2,zi2):v+=[(a_*math.sin(ang),-a_*math.cos(ang),b_),(c_*math.sin(ang),-c_*math.cos(ang),d_)]
        for k_ in range(299):f.append((2*k_,2*k_+1,2*k_+3,2*k_+2))
        return malha(n,v,f,m,False)
    zs=np.r_[np.linspace(0,.05,24),np.linspace(.055,1.79,240),np.linspace(1.80,2.16,90)]
    def desl(d,z0):   # parede interna: mesma forma, d para dentro, fundo em z0
        z=np.r_[np.linspace(z0,z0+.06,24),np.linspace(z0+.065,1.79,240),np.linspace(1.80,2.16,90)];r=perfil(z)-d;p=np.clip((z-z0)/.06,0,1);r=np.where(z<z0+.06,r-.06+.06*np.sqrt(1-(1-p)**2),r);fe=np.clip((z-1.98)/.16,0,1);r=r+(d-.022)*fe*fe*(3-2*fe)*(d>.05);return np.r_[z0,z],np.r_[0.,r]
    corte=mat('corte',(.80,.84,.88),.30,.35,Emission_Color=(.55,.75,.95,1),Emission_Strength=.09);cobre=mat('cobre',(.95,.50,.30),.20,1.)
    parcial('g',np.r_[0,zs],np.r_[0.,perfil(zs)],corpo,True)
    z1,r1_=desl(.034,.034);parcial('p1',z1,r1_,aco);z2,r2_=desl(.092,.095);parcial('p2',z2,r2_,cobre);z3,r3_=desl(.122,.125);parcial('p3',z3,r3_,aco)
    for an in(A1,A0):tampa_corte('c1',np.r_[0,zs],np.r_[0.,perfil(zs)],z1,r1_,corte,an);tampa_corte('c2',z2,r2_,z3,r3_,corte,an)
    # cafe: cilindro inteiro ate o nivel, com a superficie
    cf=mat('cafe',(.10,.030,.010),.07,0.,Emission_Color=(1.,.16,.012,1),Emission_Strength=.0);ne=cf.node_tree;tg_=ne.nodes.new('ShaderNodeTexCoord');sz=ne.nodes.new('ShaderNodeSeparateXYZ');nc=no(cf,'ShaderNodeTexNoise',Scale=2.3,Detail=9.,Roughness=.62,Distortion=1.1);mu=ne.nodes.new('ShaderNodeMapRange');mu.inputs[1].default_value=.44;mu.inputs[2].default_value=.78;mu.inputs[3].default_value=.035;mu.inputs[4].default_value=1.5;mu.interpolation_type='SMOOTHSTEP';ne.links.new(tg_.outputs['Object'],nc.inputs[0]);ne.links.new(nc.outputs[0],mu.inputs[0]);ne.links.new(mu.outputs[0],ne.nodes['Principled BSDF'].inputs['Emission Strength'])
    NV=1.62;m3=z3<NV;zc_=np.r_[z3[m3],NV,NV+.004,NV+.0041];rc_=np.r_[r3_[m3]-.004,np.interp(NV,z3,r3_)-.004,np.interp(NV,z3,r3_)-.010,0.];revolve('cafe',zc_,rc_,cf,256)
def anel(z0,z1,r,m,bi=.012,n='a'):
    q=np.linspace(0,np.pi/2,10);zz=np.r_[z0,z0+bi*(1-np.cos(q)),z1-bi*np.cos(q)[::1]*1.0,z1];rr=np.r_[0,r-bi+bi*np.sin(q),r-bi+bi*np.cos(q),0];zz[11:21]=z1-bi+bi*np.sin(q);return revolve(n,zz,rr,m,256)
anel(2.155,2.235,.285,aco)
TP=0. if MD!='C' else 0.
anel(2.25+TP,2.66+TP,.300,corpo.copy() if False else mat('tampa',(.012,.0125,.014),.38,0.,Coat_Weight=.3),.03);anel(2.655+TP,2.675+TP,.235,aco,.006)
# alca da tampa: arco
al=mat('alca',(.015,.0155,.017),.4);cu=bpy.data.curves.new('al','CURVE');cu.dimensions='3D';cu.bevel_depth=.032;cu.bevel_resolution=8;sp=cu.splines.new('NURBS');pt=[(-.30,0,2.40),(-.335,0,2.62),(-.27,0,2.86),(0,0,2.93),(.27,0,2.86),(.335,0,2.62),(.30,0,2.40)];sp.points.add(len(pt)-1)
for p,q in zip(sp.points,pt):p.co=(*q,1)
sp.use_endpoint_u=True;sp.order_u=4;cu.resolution_u=24;oa=bpy.data.objects.new('al',cu);s.collection.objects.link(oa);cu.materials.append(al)
# ---------- crosta de gelo: casca com relevo de verdade; o calor das linhas abre caminho
def ruido2(w,h,Lx,Ly,fs,s_,ex):
    r=np.random.RandomState(s_);f=np.fft.fft2(r.normal(0,1,(2*h,w)));k=np.hypot(np.fft.fftfreq(2*h)[:,None]*h/Ly,np.fft.fftfreq(w)[None]*w/Lx);n=np.real(np.fft.ifft2(f/(1+(k/fs)**2)**ex))[:h];return (n-n.mean())/n.std()
gelo=mat('gelo',(.66,.83,.96),.16,0.,Subsurface_Weight=.5,Subsurface_Scale=.05,Specular_IOR_Level=.6);gelo.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.5,.8,1.)
tg=no(gelo,'ShaderNodeTexNoise',Scale=70.,Detail=6.,Roughness=.7);tk=gelo.node_tree.nodes.new('ShaderNodeTexCoord');gelo.node_tree.links.new(tk.outputs['Object'],tg.inputs[0]);rel(gelo,tg.outputs[0],.32,.010)
if CF['gelo']>0:
    w,h=1536,1100;zc=np.linspace(.0,2.68,h);C=2*np.pi*R;n1=ruido2(w,h,C,2.68,1.2,1,1.5);n2=ruido2(w,h,C,2.68,7,2,1.4);n3=ruido2(w,h,C,2.68,26,3,1.3)
    q=np.load(AQ+'quente.npy')[::-1];hq=int(round(h*HT/2.68));qq=np.full((h,w),9.,'f4');qq[:hq]=cv2.resize(q,(w,hq));qq=np.roll(qq,w//2,1)
    # nasce embaixo e em cima, avanca para o meio
    Zc=zc[:,None];lim=np.minimum(Zc/1.0,(2.68-Zc)/1.0);g=CF['gelo'];m=g*2.1-lim*1.55-.12+n1*.17+n2*.09-(.25 if g<.5 else 0)
    cen=np.exp(-((np.minimum(np.arange(w),w-np.arange(w))[None]*C/w/.30)**2+((Zc-.98)/.40)**2));m=m-(2. if MD=='D' else 0.)*(1/(1+np.exp(-((np.abs(((np.arange(w)/w*2*np.pi+math.radians(16)+np.pi)%(2*np.pi))-np.pi)<math.radians(52))[None]-.5)*20)));ab=np.clip((qq-.026-.012*n2-.17*cen)/.045,-1,1) ;m=np.minimum(m*1.6,ab*1.2);m=np.clip(m,-.4,1);es=np.where(m>0,np.sqrt(np.clip(m,0,1)),0)
    esp=es*(.018+.030*g*(1+.5*n1.clip(-1,2))+.014*n2+.0032*n3)
    # linhas de estria descendo
    base=np.where(zc<2.16,perfil(zc),np.where(zc<2.245,.287,.302));base=cv2.GaussianBlur(base.astype('f4')[:,None],(1,9),0)[:,0]
    rr=base[:,None]+np.where(m>0,esp.clip(.0015),-.012);a=(np.arange(w)/w)*2*np.pi;v=np.stack([rr*np.sin(a),-rr*np.cos(a),np.repeat(Zc,w,1)],-1).reshape(-1,3);fg=grade(w,h);an_=((fg[:,0]%w)/w*2*np.pi+math.radians(16)+np.pi)%(2*np.pi)-np.pi;fg=fg[(np.abs(an_)>math.radians(49))|(np.repeat(zc[:-1],w)>2.2)] if MD=='D' else fg;malha('crosta',v,fg,gelo)
    if g>.5:   # pingentes de gelo na tampa e no ombro + capa de neve em cima
        rg=random.Random(5);cl=mat('pingente',(.80,.92,1.),.08,0.,Transmission_Weight=.85,IOR=1.31)
        for i in range(46):
            an=rg.uniform(0,2*math.pi);top,ra=(2.31,.362) if i<30 else (1.80,.448);cp=rg.uniform(.05,.24)*(1 if i<30 else .7);r0=.010+cp*.075;zz=np.linspace(0,1,14);revolve_=[];aa=np.arange(10)/10*2*np.pi
            v=np.array([[ra*math.sin(an)+r0*(1-t)**.8*math.cos(b)*(1+.18*math.sin(t*22+i)),-ra*math.cos(an)+r0*(1-t)**.8*math.sin(b)*(1+.18*math.sin(t*22+i)),top-cp*t] for t in zz for b in aa]);malha('pg',v,grade(10,14),cl)
        nv=mat('neve',(.86,.92,1.),.75,0.,Subsurface_Weight=.4,Subsurface_Scale=.04);u=np.linspace(0,1,40);aa=np.arange(128)/128*2*np.pi;nn=ruido2(128,40,6,1,1.2,8,1.5);v=np.array([[.312*uu*math.sin(b)*(1+.03*nn[i,j]),-.312*uu*math.cos(b)*(1+.03*nn[i,j]),2.66+.105*(1-uu**4)*(1+.18*nn[i,j])] for i,uu in enumerate(u) for j,b in enumerate(aa)]);malha('capa',v,grade(128,40),nv)
# ---------- chao: lago congelado
ch=mat('chao',(.010,.030,.045),.10,0.,Coat_Weight=0.);bn=ch.node_tree;tr=no(ch,'ShaderNodeTexNoise',Scale=1.6,Detail=9.,Roughness=.62);vo=bn.nodes.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=1.15
tt=bn.nodes.new('ShaderNodeTexCoord');mx=bn.nodes.new('ShaderNodeVectorMath');mx.operation='ADD';nz=no(ch,'ShaderNodeTexNoise',Scale=2.2,Detail=5.);sc=bn.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=.5
for a_,b_ in((tt.outputs['Object'],tr.inputs[0]),(tt.outputs['Object'],nz.inputs[0]),(nz.outputs[1],sc.inputs[0]),(sc.outputs[0],mx.inputs[0]),(tt.outputs['Object'],mx.inputs[1]),(mx.outputs[0],vo.inputs[0])):bn.links.new(a_,b_)
r1=bn.nodes.new('ShaderNodeValToRGB');r1.color_ramp.elements[0].position=.0;r1.color_ramp.elements[0].color=(.35,.52,.62,1);r1.color_ramp.elements[1].position=.020;r1.color_ramp.elements[1].color=(.008,.026,.040,1);bn.links.new(vo.outputs[0],r1.inputs[0]);bn.links.new(r1.outputs[0],bn.nodes['Principled BSDF'].inputs['Base Color'])
r2=bn.nodes.new('ShaderNodeMapRange');r2.inputs[1].default_value=.35;r2.inputs[2].default_value=.70;r2.inputs[3].default_value=.05;r2.inputs[4].default_value=.38;bn.links.new(tr.outputs[0],r2.inputs[0]);bn.links.new(r2.outputs[0],bn.nodes['Principled BSDF'].inputs['Roughness']);rel(ch,tr.outputs[0],.10,.03)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,18,0));bpy.context.object.data.materials.append(ch)
# neve acumulada no chao
nx,ny=700,500;gx=np.linspace(-4.5,4.5,nx);gy=np.linspace(-5.2,7,ny);GX,GY=np.meshgrid(gx,gy);h1=ruido2(nx,ny,9,12.2,.5,21,1.6);h2=ruido2(nx,ny,9,12.2,4,22,1.4);dd=np.hypot(GX,GY);ac=CF['nev'];mo=.10*ac*np.exp(-((dd-.52)/.16)**2)*(1+.5*h2)*(.6+.4*np.sin(np.arctan2(GY,GX)*1.0+2.2));ZZ=-.075+.075*ac*h1.clip(-1,2.5)+.010*h2+np.clip(GY-1.,0,6)*.045*ac+mo+.02*(ac>.9);ZZ=np.where(dd<.44,np.minimum(ZZ,.02),ZZ)
nv2=mat('neve2',(.80,.89,1.),.8,0.,Subsurface_Weight=.35,Subsurface_Scale=.05);tz=no(nv2,'ShaderNodeTexNoise',Scale=120.,Detail=4.);ty=nv2.node_tree.nodes.new('ShaderNodeTexCoord');nv2.node_tree.links.new(ty.outputs['Object'],tz.inputs[0]);rel(nv2,tz.outputs[0],.5,.012);malha('neveC',np.stack([GX,GY,ZZ],-1).reshape(-1,3),grade(nx,ny,False)[:],nv2)
# ---------- fundo: tempestade
fh,fw=1200,1000;n=ruido2(fw,fh,1,1.2,2.2,31,1.5);n5=cv2.warpAffine(ruido2(fw,fh,1,1.2,9,33,1.3).astype('f4'),np.float32([[1,.55,-200],[0,1,0]]),(fw,fh),borderMode=cv2.BORDER_REFLECT);yy,xx=np.mgrid[:fh,:fw]/np.array([fh,fw]).reshape(2,1,1);lu=np.exp(-(((xx-.5)/.30)**2+((yy-.52)/.22)**2))*.62+.10+.05*n+.035*n5
lu=np.maximum(lu,.075+.03*(n5>9))
F=np.stack([lu*.10,lu*.36,lu*.52,np.ones_like(lu)],-1)[::-1].astype('f4').clip(0,4);im=bpy.data.images.new('f',fw,fh,float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(F.ravel());im.update()
fm=bpy.data.materials.new('fundo');fm.use_nodes=True;q=fm.node_tree;q.nodes.clear();ot=q.nodes.new('ShaderNodeOutputMaterial');em=q.nodes.new('ShaderNodeEmission');ii=q.nodes.new('ShaderNodeTexImage');ii.image=im;q.links.new(ii.outputs[0],em.inputs[0]);em.inputs[1].default_value=dict(A=.30,B=.55,C=.38,D=.30)[MD];q.links.new(em.outputs[0],ot.inputs[0]);bpy.ops.mesh.primitive_plane_add(size=1,location=(0,14,3.2),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(16,19.2,1) if MD!='D' else (30,24,1);o.location.x=0. if MD!='D' else 3.2;o.data.materials.append(fm)
# serra de verdade: relevo com neve, sumindo na distancia
mx_,my_=900,420;X_=np.linspace(-9,9,mx_);Y_=np.linspace(6.5,13.5,my_);GX,GY=np.meshgrid(X_,Y_)
hh=0;amp=1.
for k_,fq in enumerate((.16,.33,.68,1.4,2.9,6.,12.)):
    r_=1-np.abs(ruido2(mx_,my_,18,7,fq,60+k_,2.2))/1.6;hh=hh+amp*r_.clip(0,1)**1.6;amp*=.47
en=np.clip((GY-6.5)/3.4,0,1)*(.28+1.05*np.exp(-((GX+4.1)/2.3)**2)+1.25*np.exp(-((GX-4.6)/2.5)**2));zz_=(hh-.55)*en*1.75-.1
ro=mat('serra',(.5,.6,.7),.9);rn=ro.node_tree;ge=rn.nodes.new('ShaderNodeNewGeometry');sx=rn.nodes.new('ShaderNodeSeparateXYZ');cr=rn.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.52;cr.color_ramp.elements[0].color=(.012,.022,.032,1);cr.color_ramp.elements[1].position=.72;cr.color_ramp.elements[1].color=(.55,.68,.80,1);rn.links.new(ge.outputs['Normal'],sx.inputs[0]);rn.links.new(sx.outputs[2],cr.inputs[0]);rn.links.new(cr.outputs[0],rn.nodes['Principled BSDF'].inputs['Base Color'])
cd=rn.nodes.new('ShaderNodeCameraData');m1=rn.nodes.new('ShaderNodeMapRange');m1.inputs[1].default_value=12.5;m1.inputs[2].default_value=21;m1.inputs[3].default_value=dict(A=.30,B=.72,C=.45,D=.30)[MD];m1.inputs[4].default_value=dict(A=.80,B=.97,C=.85,D=.80)[MD];rn.links.new(cd.outputs['View Z Depth'],m1.inputs[0]);eh=rn.nodes.new('ShaderNodeEmission');kf=dict(A=.30,B=.55,C=.38,D=.30)[MD];eh.inputs[0].default_value=(.10*.42,.36*.42,.52*.42,1);eh.inputs[1].default_value=kf;ms_=rn.nodes.new('ShaderNodeMixShader');ou=[n for n in rn.nodes if n.type=='OUTPUT_MATERIAL'][0];rn.links.new(m1.outputs[0],ms_.inputs[0]);rn.links.new(rn.nodes['Principled BSDF'].outputs[0],ms_.inputs[1]);rn.links.new(eh.outputs[0],ms_.inputs[2]);rn.links.new(ms_.outputs[0],ou.inputs[0])
SE=malha('serra',np.stack([GX,GY,zz_],-1).reshape(-1,3),grade(mx_,my_,False),ro);dl=bpy.data.lights.new('lua','SUN');dl.energy=1.1;dl.color=(.55,.80,1.);dl.angle=.02;ol=bpy.data.objects.new('lua',dl);s.collection.objects.link(ol);ol.rotation_euler=V((.8,.25,-.42)).to_track_quat('-Z','Y').to_euler();cl_=bpy.data.collections.new('lk');cl_.objects.link(SE);ol.light_linking.receiver_collection=cl_
# ---------- neve no ar: riscos no sentido do vento
rg=random.Random(9);fl=mat('floco',(.9,.95,1.),.6,0.,Emission_Color=(.55,.78,1.,1),Emission_Strength=.30);lw=fl.node_tree.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;ma=fl.node_tree.nodes.new('ShaderNodeMapRange');ma.interpolation_type='SMOOTHSTEP';ma.inputs[1].default_value=.05;ma.inputs[2].default_value=.95;ma.inputs[3].default_value=.72 if MD in 'BC' else .95;ma.inputs[4].default_value=0.;fl.node_tree.links.new(lw.outputs['Facing'],ma.inputs[0]);fl.node_tree.links.new(ma.outputs[0],fl.node_tree.nodes['Principled BSDF'].inputs['Alpha']);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);bo=bpy.context.object;bo.data.materials.append(fl);bo.data.polygons.foreach_set('use_smooth',[True]*len(bo.data.polygons));bo.location=(0,0,-50);vt=V((-1,.1,-.42 if MD not in 'AD' else -1.4)).normalized()
for i in range(CF['neve']):
    y_=rg.uniform(-2.6,6);o=bpy.data.objects.new('fl',bo.data);s.collection.objects.link(o);lx=1.1+(y_+3)*.36;o.location=(rg.uniform(-lx,lx),y_,rg.uniform(-.0,3.9+(y_+2)*.35));r=(.0011+.0040*rg.random()**4) if MD in 'BC' else (.0021+.0052*rg.random()**2.2);al_=rg.uniform(1.,1.6) if MD in 'AD' else rg.uniform(4,19);o.scale=(r*al_,r,r);o.rotation_euler=vt.to_track_quat('X','Z').to_euler()
    if y_<-.3 and abs(o.location.x)<.62 and .25<o.location.z<2.1 and rg.random()<.86:o.hide_render=True
    if MD=='D' and y_<-.3:o.hide_render=True
if MD=='C':   # o gelo estoura para fora
    g2=mat('caco',(.80,.92,1.),.06,0.,Transmission_Weight=.9,IOR=1.31)
    for i in range(420):
        an=rg.uniform(0,2*math.pi);d=.55+abs(rg.gauss(0,.75));z=rg.uniform(.05,2.7)+(d-.5)*rg.uniform(-.3,.5);p=V((d*math.sin(an),-d*math.cos(an),max(z,.03)));t_=rg.uniform(.012,.075)*(1 if rg.random()<.85 else 1.8);n_=rg.randint(4,6);aa=sorted(rg.uniform(0,2*math.pi) for _ in range(n_));ep=t_*.28
        v=[(t_*math.cos(b)*rg.uniform(.6,1),t_*math.sin(b)*rg.uniform(.6,1),-ep) for b in aa];v+=[(a*rg.uniform(.7,.95),b*rg.uniform(.7,.95),ep) for a,b,_ in v];f=[tuple(range(n_))[::-1],tuple(range(n_,2*n_))]+[(k,(k+1)%n_,n_+(k+1)%n_,n_+k) for k in range(n_)];o=malha('cc',v,f,g2,False);o.location=p;o.rotation_euler=[rg.uniform(0,6.28) for _ in range(3)]
        if p.y<-.45 and abs(p.x)<.46 and .3<p.z<1.8:o.hide_render=True
# ---------- luz
def area(loc,alvo,t,e,cor):
    d=bpy.data.lights.new('l','AREA');d.size=t;d.energy=e;d.color=cor;o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
kz=dict(A=.8,B=1.05,C=.9,D=.8)[MD]
area((-2.6,1.5,2.6),(0,0,1.3),1.1,190*kz,AZ);area((2.8,1.7,2.2),(0,0,1.2),1.3,150*kz,(.42,.72,1.));area((-1.6,-3.2,4.4),(0,0,1.4),2.2,42*kz,(.55,.78,1.));area((0,.6,5.2),(0,0,2.6),1.2,60*kz,(.6,.82,1.));area((-3.4,-1.6,1.6),(0,0,1.2),.55,70*kz,(.62,.84,1.));area((3.2,-.2,1.5),(0,0,1.2),.6,95*kz,(.45,.74,1.))
wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.30,.45,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.05
c=bpy.data.cameras.new('c');co_=bpy.data.objects.new('c',c);s.collection.objects.link(co_);s.camera=co_;c.sensor_fit='VERTICAL';c.sensor_height=24;c.lens=46;c.shift_x=.085 if MD=='D' else 0.;c.dof.use_dof=True;c.dof.aperture_fstop=2.8
lo,al_=dict(A=(V((-.9,-7.0,.62)),V((0,0,1.56))),B=(V((0,-7.4,1.15)),V((0,0,1.60))),C=(V((.8,-7.1,.55)),V((0,0,1.62))),D=(V((-1.95,-6.1,2.95)),V((0.0,0,1.50))))[MD];co_.location=lo;co_.rotation_euler=(al_-lo).to_track_quat('-Z','Y').to_euler();c.dof.focus_distance=(V((0,-.4,1.2))-lo).length
for m_ in bpy.data.materials:
    if m_.name.split('.')[0] in('floco','fundo','serra'):m_.cycles.emission_sampling='NONE'
import time;t0=time.time();bpy.ops.render.render(write_still=True);print('TEMPO',round(time.time()-t0,1))
