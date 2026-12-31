# mundo.py: a cena inteira da VULKO montada uma vez; quem anima mexe nos controles de C
import bpy,sys,math,numpy as np,cv2,random
from mathutils import Vector as V
AQ='/tmp/claude-0/s/699197924864/scratchpad/borralho/'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=7;s.cycles.glossy_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.transmission_bounces=7;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.cycles.sample_clamp_indirect=6
s.render.resolution_x,s.render.resolution_y=1080,1920;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='PNG';s.render.fps=30
AZ=(.30,.62,1.);BR=(1.,.16,.012)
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
def obj(m,alvo):
    c=m.node_tree.nodes.new('ShaderNodeTexCoord');m.node_tree.links.new(c.outputs['Object'],alvo)
def malha(n,v,f,m,liso=True,pai=None):
    me=bpy.data.meshes.new(n)
    if isinstance(v,np.ndarray):
        me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype('f4').ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype('i4').ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i4')*4);me.update(calc_edges=True);me.validate()
    else:me.from_pydata(v,[],f)
    me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),liso));me.materials.append(m);o=bpy.data.objects.new(n,me);s.collection.objects.link(o);o.parent=pai;return o
def grade(nx,ny,fecha=True):
    i=np.arange(nx-(0 if fecha else 1));j=np.arange(ny-1);I,J=np.meshgrid(i,j);a=J*nx+I;b=J*nx+(I+1)%nx;return np.stack([a,b,b+nx,a+nx],-1).reshape(-1,4)
def vazio(n,pai=None):
    o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.parent=pai;return o
def ruido2(w,h,Lx,Ly,fs,s_,ex):
    r=np.random.RandomState(s_);f=np.fft.fft2(r.normal(0,1,(2*h,w)));k=np.hypot(np.fft.fftfreq(2*h)[:,None]*h/Ly,np.fft.fftfreq(w)[None]*w/Lx);n=np.real(np.fft.ifft2(f/(1+(k/fs)**2)**ex))[:h];return (n-n.mean())/n.std()
R=.42;HT=2.30;C_=2*np.pi*R
def perfil(z):
    z=np.asarray(z,float);r=np.full_like(z,R);p=np.clip(z/.05,0,1);r=np.where(z<.05,R-.05+.05*np.sqrt(1-(1-p)**2),r);t=np.clip((z-1.80)/.36,0,1);return np.where(z>1.80,R-(R-.27)*(t*t*(3-2*t)),r)
ZS=np.r_[np.linspace(0,.05,24),np.linspace(.055,1.79,200),np.linspace(1.80,2.16,90)]
def giro(n,zs,rs,m,a0=0.,a1=2*np.pi,nx=512,uv=False,pai=None,dentro=False):
    fe=abs(a1-a0-2*np.pi)<1e-6;a=a0+(a1-a0)*np.arange(nx)/(nx if fe else nx-1);A,Z=np.meshgrid(a,zs);Rr=np.repeat(np.asarray(rs,float)[:,None],nx,1);v=np.stack([Rr*np.sin(A),-Rr*np.cos(A),Z],-1).reshape(-1,3);f=grade(nx,len(zs),fe);f=f[:,::-1] if dentro else f;o=malha(n,v,f,m,True,pai)
    if uv:
        me=o.data;u=me.uv_layers.new(name='uv');k=f.ravel();U=a[k%nx]/(2*np.pi)+.5
        if fe:U=np.where((k%nx==0)&(np.tile([0,1,1,0],len(f))==1),1.5,U)
        u.data.foreach_set('uv',np.stack([U,np.asarray(zs)[k//nx]/HT],-1).astype('f4').ravel())
    return o
G=vazio('garrafa');TA=vazio('tampa',G);C={}
# ---------- pintura preta com as linhas de calor (acendem do centro para fora)
def img(m,f):
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(AQ+f);t.image.colorspace_settings.name='Non-Color';t.interpolation='Cubic';return t
corpo=mat('corpo',(.012,.0125,.014),.42,0.,Coat_Weight=.25,Coat_Roughness=.28);nt=corpo.node_tree;L=nt.links;bs=nt.nodes['Principled BSDF'].inputs
te=img(corpo,'emi.png');ts=img(corpo,'sulco.png');to=img(corpo,'ordem.png');ti=no(corpo,'ShaderNodeTexNoise',Scale=260.,Detail=3.);obj(corpo,ti.inputs[0]);b=rel(corpo,ti.outputs[0],.12,.004);rel(corpo,ts.outputs[0],1.,.012,b)
fr=nt.nodes.new('ShaderNodeMapRange');fr.interpolation_type='SMOOTHSTEP';fv=nt.nodes.new('ShaderNodeValue');fv.outputs[0].default_value=2.;C['frente']=fv.outputs[0]
su=nt.nodes.new('ShaderNodeMath');su.operation='SUBTRACT';L.new(fv.outputs[0],su.inputs[0]);L.new(to.outputs[0],su.inputs[1]);L.new(su.outputs[0],fr.inputs[0]);fr.inputs[1].default_value=0;fr.inputs[2].default_value=.05
mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(te.outputs[0],mu.inputs[0]);L.new(fr.outputs[0],mu.inputs[1])
rp=nt.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=0;e[0].color=(0,0,0,1);e[1].position=1;e[1].color=(1.,.235,.022,1);x=rp.color_ramp.elements.new(.35);x.color=(.30,.035,.003,1);x=rp.color_ramp.elements.new(.7);x.color=(1.,.13,.008,1)
L.new(mu.outputs[0],rp.inputs[0]);L.new(rp.outputs[0],bs['Emission Color']);lp=nt.nodes.new('ShaderNodeLightPath');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=20;mr.inputs[4].default_value=1.2;L.new(lp.outputs['Is Camera Ray'],mr.inputs[0]);fo=nt.nodes.new('ShaderNodeValue');fo.outputs[0].default_value=1.;C['forca']=fo.outputs[0];m2=nt.nodes.new('ShaderNodeMath');m2.operation='MULTIPLY';L.new(mr.outputs[0],m2.inputs[0]);L.new(fo.outputs[0],m2.inputs[1]);L.new(m2.outputs[0],bs['Emission Strength'])
def metal(n,cor,ru,esc,f,d,fino=120.):   # metal torneado: riscos finos em volta + ondulacao leve
    m=mat(n,cor,ru,1.);mp=no(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(.6,.6,fino);obj(m,mp.inputs[0]);tn=no(m,'ShaderNodeTexNoise',Scale=esc,Detail=5.,Roughness=.65);m.node_tree.links.new(mp.outputs[0],tn.inputs[0]);n2=no(m,'ShaderNodeTexNoise',Scale=2.4,Detail=2.);obj(m,n2.inputs[0]);b=rel(m,n2.outputs[0],.10,.05);rel(m,tn.outputs[0],f,d,b)
    rr=m.node_tree.nodes.new('ShaderNodeMapRange');rr.inputs[1].default_value=.3;rr.inputs[2].default_value=.7;rr.inputs[3].default_value=ru*.75;rr.inputs[4].default_value=ru*1.35;m.node_tree.links.new(tn.outputs[0],rr.inputs[0]);m.node_tree.links.new(rr.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Roughness']);return m
aco=metal('aco',(.62,.64,.68),.22,2.,.05,.002,320.);acoD=metal('acoD',(.60,.61,.63),.30,2.,.07,.002,420.);cobre=metal('cobre',(.95,.42,.22),.17,2.,.05,.0016,420.);preto=mat('preto',(.012,.0125,.014),.38,0.,Coat_Weight=.3);borda=metal('borda',(.78,.80,.83),.14,3.,.03,.002)
C['inteira']=giro('inteira',np.r_[0,ZS],np.r_[0.,perfil(ZS)],corpo,uv=True,pai=G)
# duas metades: casca fina de aco com a pintura por fora
ES=.013;FO=.0  # espessura
def metade(sg):
    P=vazio('eixo',G);P.location=(0,R-.02,0);h=vazio('meia',P);h.location=(0,-(R-.02),0);a0,a1=(0.,np.pi) if sg>0 else (np.pi,2*np.pi)
    giro('fora',np.r_[0,ZS],np.r_[0.,perfil(ZS)],corpo,a0,a1,360,True,h)
    zi=np.clip(ZS,ES,None);ri=perfil(ZS)-ES;giro('dentro',np.r_[ES,zi],np.r_[0.,ri],acoD,a0,a1,360,False,h,True)
    ro=np.r_[0.,perfil(ZS)];zo=np.r_[0,ZS];r2=np.r_[0.,ri];z2=np.r_[ES,zi]
    for an in(a0,a1):            # canto do metal: levemente abaulado, para pegar brilho
        v=[];f=[];d=V((math.cos(an),math.sin(an),0))*(1 if an==a0 else -1);K=5
        for i in range(len(zo)):
            for k in range(K):
                q=k/(K-1);r_=ro[i]*(1-q)+r2[i]*q;z_=zo[i]*(1-q)+z2[i]*q;bo=-.0022*(1-(2*q-1)**2);v.append((r_*math.sin(an)+d.x*bo,-r_*math.cos(an)+d.y*bo,z_))
        for i in range(len(zo)-1):
            for k in range(K-1):a=i*K+k;f.append((a,a+1,a+K+1,a+K))
        malha('canto',v,f,borda,True,h)
    return P
C['eixos']=[metade(1),metade(-1)]
# garrafa de dentro: cobre polido, solda no gargalo, fundo abaulado
zf=np.r_[np.linspace(.085,.165,26),np.linspace(.17,1.70,170),np.linspace(1.71,2.17,90)];p=np.clip((zf-.085)/.08,0,1);t=np.clip((zf-1.72)/.30,0,1);rf=np.where(zf<.165,.345-.08+.08*np.sqrt(1-(1-p)**2),.345-(.345-.245)*(t*t*(3-2*t)))
rf=rf-.0035*np.exp(-((zf-.30)/.006)**2)-.0035*np.exp(-((zf-1.66)/.006)**2)+.003*np.exp(-((zf-2.06)/.008)**2)
C['cobre']=giro('cobre',np.r_[.10,.098,zf],np.r_[0.,.18,rf],cobre,pai=G)
def anel(z0,z1,r,m,bi=.012,pai=G,buraco=0.):
    q=np.linspace(0,np.pi/2,10);zz=np.r_[z0,z0+bi*(1-np.cos(q)),z1-bi+bi*np.sin(q)];rr=np.r_[buraco,r-bi+bi*np.sin(q),r-bi+bi*np.cos(q)]
    if buraco:zz=np.r_[zz,z1,z1-.012,z0-.6];rr=np.r_[rr,buraco+.012,buraco,buraco]
    else:zz=np.r_[zz,z1];rr=np.r_[rr,0.]
    return giro('anel',zz,rr,m,nx=256,pai=pai)
C['aro']=anel(2.155,2.235,.285,aco,buraco=.225)
anel(2.25,2.66,.300,preto,.03,TA);anel(2.655,2.675,.235,aco,.006,TA);anel(2.20,2.252,.222,aco,.006,TA)
al=mat('alca',(.015,.0155,.017),.40,0.,Coat_Weight=.2);cu=bpy.data.curves.new('al','CURVE');cu.dimensions='3D';cu.bevel_depth=.030;cu.bevel_resolution=8;cu.use_fill_caps=True;sp=cu.splines.new('NURBS');pt=[(-.322,0,2.43),(-.340,0,2.60),(-.29,0,2.86),(0,0,2.95),(.29,0,2.86),(.340,0,2.60),(.322,0,2.43)];sp.points.add(len(pt)-1)
for p_,q in zip(sp.points,pt):p_.co=(*q,1)
sp.use_endpoint_u=True;sp.order_u=4;cu.resolution_u=24;oa=bpy.data.objects.new('al',cu);s.collection.objects.link(oa);cu.materials.append(al);oa.parent=TA
for sg in(-1,1):   # pino de aco da alca
    for r_,d_,m_ in((.044,.030,al),(.022,.040,aco)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r_,depth=d_*2,vertices=48,location=(sg*.322,0,2.43),rotation=(0,math.pi/2,0));o=bpy.context.object;o.data.materials.append(m_);bm=o.modifiers.new('b','BEVEL');bm.width=.006;bm.segments=3;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.parent=TA
# ---------- chao: lago congelado
ch=mat('chao',(.010,.030,.045),.10);bn=ch.node_tree;tr=no(ch,'ShaderNodeTexNoise',Scale=1.6,Detail=9.,Roughness=.62);vo=bn.nodes.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=1.15;tt=bn.nodes.new('ShaderNodeTexCoord');mx=bn.nodes.new('ShaderNodeVectorMath');mx.operation='ADD';nz=no(ch,'ShaderNodeTexNoise',Scale=2.2,Detail=5.);sc=bn.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=.5
for a_,b_ in((tt.outputs['Object'],tr.inputs[0]),(tt.outputs['Object'],nz.inputs[0]),(nz.outputs[1],sc.inputs[0]),(sc.outputs[0],mx.inputs[0]),(tt.outputs['Object'],mx.inputs[1]),(mx.outputs[0],vo.inputs[0])):bn.links.new(a_,b_)
r1=bn.nodes.new('ShaderNodeValToRGB');r1.color_ramp.elements[0].position=.0;r1.color_ramp.elements[0].color=(.35,.52,.62,1);r1.color_ramp.elements[1].position=.020;r1.color_ramp.elements[1].color=(.008,.026,.040,1);bn.links.new(vo.outputs[0],r1.inputs[0]);bn.links.new(r1.outputs[0],bn.nodes['Principled BSDF'].inputs['Base Color'])
r2=bn.nodes.new('ShaderNodeMapRange');r2.inputs[1].default_value=.35;r2.inputs[2].default_value=.70;r2.inputs[3].default_value=.05;r2.inputs[4].default_value=.38;bn.links.new(tr.outputs[0],r2.inputs[0]);bn.links.new(r2.outputs[0],bn.nodes['Principled BSDF'].inputs['Roughness']);rel(ch,tr.outputs[0],.10,.03);CH=ch
ir=bn.nodes.new('ShaderNodeTexImage');ir.image=bpy.data.images.load(AQ+'racha.png');ir.image.colorspace_settings.name='Non-Color';ir.extension='CLIP';ir.interpolation='Cubic';mr_=bn.nodes.new('ShaderNodeMapping');mr_.inputs['Scale'].default_value=(1/6,1/6,1);mr_.inputs['Location'].default_value=(.5,.5,0);bn.links.new(tt.outputs['Object'],mr_.inputs[0]);bn.links.new(mr_.outputs[0],ir.inputs[0]);se=bn.nodes.new('ShaderNodeSeparateColor');bn.links.new(ir.outputs[0],se.inputs[0])
def nm(op,a=None,b=None):
    n=bn.nodes.new('ShaderNodeMath');n.operation=op
    for i,q in enumerate((a,b)):
        if q is None:continue
        if hasattr(q,'links') or not isinstance(q,(int,float)):bn.links.new(q,n.inputs[i])
        else:n.inputs[i].default_value=q
    return n
vr=bn.nodes.new('ShaderNodeValue');vr.outputs[0].default_value=-.2;C['racha']=vr.outputs[0];vb=bn.nodes.new('ShaderNodeValue');vb.outputs[0].default_value=0;C['racha_luz']=vb.outputs[0]
d_=nm('SUBTRACT',vr.outputs[0],se.outputs[1]);d_=nm('MULTIPLY',d_.outputs[0],14.);d_.use_clamp=True;ar=nm('MULTIPLY',se.outputs[0],d_.outputs[0]);ha=nm('MULTIPLY',se.outputs[2],d_.outputs[0]);cb=bn.nodes.new('ShaderNodeMix');cb.data_type='RGBA';bn.links.new(ar.outputs[0],cb.inputs[0]);bn.links.new(r1.outputs[0],cb.inputs[6]);cb.inputs[7].default_value=(.05,.03,.025,1);bn.links.new(cb.outputs[2],bn.nodes['Principled BSDF'].inputs['Base Color'])
so_=nm('ADD',nm('MULTIPLY',ar.outputs[0],1.9).outputs[0],nm('MULTIPLY',ha.outputs[0],.22).outputs[0]);el=nm('MULTIPLY',so_.outputs[0],vb.outputs[0]);bn.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1.,.15,.012,1);lc=bn.nodes.new('ShaderNodeLightPath');mc=bn.nodes.new('ShaderNodeMapRange');mc.inputs[3].default_value=4.;mc.inputs[4].default_value=1.;bn.links.new(lc.outputs['Is Camera Ray'],mc.inputs[0]);el=nm('MULTIPLY',el.outputs[0],mc.outputs[0]);bn.links.new(el.outputs[0],bn.nodes['Principled BSDF'].inputs['Emission Strength'])
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,0));C['chao']=bpy.context.object;C['chao'].data.materials.append(ch)
nx,ny=760,640;gx=np.linspace(-6,6,nx);gy=np.linspace(-5.2,7.5,ny);GX,GY=np.meshgrid(gx,gy);h1=ruido2(nx,ny,12,12.7,.5,21,1.6);h2=ruido2(nx,ny,12,12.7,4,22,1.4);dd=np.hypot(GX,GY);ac=.6;ZZ=-.075+.075*ac*h1.clip(-1,2.5)+.010*h2+np.clip(dd-1.6,0,6)*.040*ac*(GY>-9);ZZ-=.10*np.clip((1.25-dd)/.5,0,1);ZZ-=.35*np.clip(1-np.minimum(np.minimum(GX+6,6-GX),np.minimum(GY+5.2,7.5-GY))/1.6,0,1)**2
nv2=mat('neve2',(.80,.89,1.),.8,0.,Subsurface_Weight=.35,Subsurface_Scale=.05);tz=no(nv2,'ShaderNodeTexNoise',Scale=120.,Detail=4.);obj(nv2,tz.inputs[0]);rel(nv2,tz.outputs[0],.5,.012);C['neveC']=malha('neveC',np.stack([GX,GY,ZZ],-1).reshape(-1,3),grade(nx,ny,False),nv2)
# ---------- horizonte em volta (a camera gira): ceu em arco e serra em arco
ka=1800;kh=700;n=ruido2(ka,kh,6,2.4,1.1,31,1.5);n5=ruido2(ka,kh,6,2.4,5,33,1.3);yy=np.linspace(1,0,kh)[:,None];tx=(np.arange(ka)/ka-.5)[None];lu=(np.exp(-(tx/.13)**2)+.75*np.exp(-((tx+.31)/.10)**2)+.75*np.exp(-((tx-.32)/.10)**2)+.5*np.exp(-((np.abs(tx)-.5)/.07)**2))*np.exp(-((yy-.60)/.24)**2)*.42+.16*np.exp(-((yy-.72)/.25)**2)+.085+.035*n+.02*n5;lu=np.maximum(lu,.06)
F=np.stack([lu*.10,lu*.36,lu*.52,np.ones_like(lu)],-1)[::-1].astype('f4').clip(0,4);im=bpy.data.images.new('f',ka,kh,float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(F.ravel());im.update()
fm=bpy.data.materials.new('fundo');fm.use_nodes=True;q=fm.node_tree;q.nodes.clear();ot=q.nodes.new('ShaderNodeOutputMaterial');em=q.nodes.new('ShaderNodeEmission');ii=q.nodes.new('ShaderNodeTexImage');ii.image=im;ii.extension='EXTEND';q.links.new(ii.outputs[0],em.inputs[0]);em.inputs[1].default_value=.42;C['ceu']=em.inputs[1];q.links.new(em.outputs[0],ot.inputs[0])
def arco(r,a,z):return np.stack([r*np.sin(a),r*np.cos(a),z],-1)
A_,Z_=np.meshgrid(np.linspace(-math.pi,math.pi,240),np.linspace(-1,15,20));o=malha('fundo',arco(17.,A_,Z_).reshape(-1,3),grade(240,20,False),fm);u=o.data.uv_layers.new(name='uv');k=grade(240,20,False).ravel();u.data.foreach_set('uv',np.stack([(k%240)/239,(k//240)/19],-1).astype('f4').ravel())
mx_,my_=2200,300;AA,RR=np.meshgrid(np.linspace(-math.pi,math.pi,mx_),np.linspace(7.,14.,my_));hh=0;amp=1.
for k_,fq in enumerate((.16,.33,.68,1.4,2.9,6.,12.)):hh=hh+amp*(1-np.abs(ruido2(mx_,my_,44,7,fq,60+k_,2.2))/1.6).clip(0,1)**1.6;amp*=.47
en=np.clip((RR-7.)/3.4,0,1)*(.34+.95*np.exp(-((AA+.42)/.20)**2)+1.15*np.exp(-((AA-.46)/.22)**2)+.8*np.exp(-((AA-1.25)/.3)**2)+.9*np.exp(-((AA+1.25)/.3)**2)+1.0*np.exp(-((AA-2.05)/.28)**2)+1.1*np.exp(-((AA+2.0)/.25)**2)+.7*np.exp(-((np.abs(AA)-2.85)/.25)**2));zz_=(hh-.55)*en*1.75-.1
ro=mat('serra',(.5,.6,.7),.9);rn=ro.node_tree;ge=rn.nodes.new('ShaderNodeNewGeometry');sx=rn.nodes.new('ShaderNodeSeparateXYZ');cr=rn.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.52;cr.color_ramp.elements[0].color=(.012,.022,.032,1);cr.color_ramp.elements[1].position=.72;cr.color_ramp.elements[1].color=(.55,.68,.80,1);rn.links.new(ge.outputs['Normal'],sx.inputs[0]);rn.links.new(sx.outputs[2],cr.inputs[0]);rn.links.new(cr.outputs[0],rn.nodes['Principled BSDF'].inputs['Base Color'])
cd=rn.nodes.new('ShaderNodeCameraData');m1=rn.nodes.new('ShaderNodeMapRange');m1.inputs[1].default_value=11.;m1.inputs[2].default_value=21;m1.inputs[3].default_value=.22;m1.inputs[4].default_value=.74;C['nevoa']=(m1.inputs[3],m1.inputs[4]);rn.links.new(cd.outputs['View Z Depth'],m1.inputs[0]);eh=rn.nodes.new('ShaderNodeEmission');eh.inputs[0].default_value=(.026,.094,.136,1);eh.inputs[1].default_value=.42;C['ceu2']=eh.inputs[1];ms_=rn.nodes.new('ShaderNodeMixShader');ou=[n for n in rn.nodes if n.type=='OUTPUT_MATERIAL'][0];rn.links.new(m1.outputs[0],ms_.inputs[0]);rn.links.new(rn.nodes['Principled BSDF'].outputs[0],ms_.inputs[1]);rn.links.new(eh.outputs[0],ms_.inputs[2]);rn.links.new(ms_.outputs[0],ou.inputs[0])
SE=malha('serra',arco(RR,AA,zz_).reshape(-1,3),grade(mx_,my_,False)[:,::-1],ro);SE.visible_glossy=True
# ---------- luz: acompanha a camera em volta
RIG=vazio('rig');C['rig']=RIG;LZ=[]
def area(loc,alvo,t,e,cor,pai=RIG,ty=None):
    d=bpy.data.lights.new('l','AREA');d.size=t;d.energy=e;d.color=cor
    if ty:d.shape='RECTANGLE';d.size_y=ty
    o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.parent=pai;o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;LZ.append((d,e));return o
area((-2.6,1.5,2.6),(0,0,1.3),1.1,152,AZ);area((2.8,1.7,2.2),(0,0,1.2),1.3,120,(.42,.72,1.));area((-1.6,-3.2,4.4),(0,0,1.4),2.2,34,(.55,.78,1.));area((0,.6,5.2),(0,0,2.6),1.2,48,(.6,.82,1.));area((-3.4,-1.6,1.6),(0,0,1.2),.55,56,(.62,.84,1.));area((3.2,-.2,1.5),(0,0,1.2),.6,76,(.45,.74,1.))
C['luz']=lambda k:[setattr(d,'energy',e*k) for d,e in LZ]
dl=bpy.data.lights.new('lua','SUN');dl.energy=1.1;dl.color=(.55,.80,1.);dl.angle=.02;ol=bpy.data.objects.new('lua',dl);s.collection.objects.link(ol);ol.rotation_euler=V((.8,.25,-.42)).to_track_quat('-Z','Y').to_euler();cl_=bpy.data.collections.new('lk');cl_.objects.link(SE);ol.light_linking.receiver_collection=cl_
wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.30,.45,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.05
# luz da abertura: brasa entre o cobre e as metades (some quando fechada)
BL=[]
def faixa(loc,alvo,t,ty,e,cor,so=None):
    d=bpy.data.lights.new('br','AREA');d.shape='RECTANGLE';d.size=t;d.size_y=ty;d.color=cor;d.energy=0;o=bpy.data.objects.new('br',d);s.collection.objects.link(o);o.parent=G;o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;BL.append((d,e))
    if so:c=bpy.data.collections.new('lk');[c.objects.link(q) for q in so];d.id_data;o.light_linking.receiver_collection=c
for sg in(-1,1):
    faixa((sg*.05,.385,1.05),(sg*1.,-.35,1.05),.05,1.75,1.,(1.,.34,.10))
    faixa((sg*1.5,-1.9,1.3),(0,0,1.1),.30 if sg<0 else .16,2.3,2.6 if sg<0 else 1.5,(1.,.50,.22),[C['cobre']])
faixa((.35,-2.6,1.2),(0,0,1.1),.9,2.4,1.1,(1.,.42,.16),[C['cobre']])
C['brasa']=lambda e:[setattr(d,'energy',e*k) for d,k in BL]
cdat=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',cdat);s.collection.objects.link(CAM);s.camera=CAM;cdat.sensor_fit='VERTICAL';cdat.sensor_height=24;cdat.lens=46;cdat.clip_end=80
def abre(g,desl):   # g: graus de cada porta; desl: afasta
    for P,sg in zip(C['eixos'],(1,-1)):P.rotation_euler=(0,0,sg*math.radians(g));P.location=(sg*desl,R-.02,0)
def modo(aberta):
    C['inteira'].hide_render=aberta;C['cobre'].hide_render=not aberta
    for P in C['eixos']:
        for h in P.children_recursive:h.hide_render=not aberta
def camera(az,di,z,alvo,lens=46,shx=0.,shy=0.):
    a=math.radians(az);CAM.location=(di*math.sin(a),-di*math.cos(a),z);CAM.rotation_euler=(V(alvo)-CAM.location).to_track_quat('-Z','Y').to_euler();cdat.lens=lens;cdat.shift_x=shx;cdat.shift_y=shy;RIG.rotation_euler=(0,0,a)
for m_ in bpy.data.materials:
    if m_.name.split('.')[0] in('fundo','serra','chao','gelo'):m_.cycles.emission_sampling='NONE'

# a brasa fica no fundo da boca, fora da vista: so o reflexo dela aparece na parede de aco (disco a mostra parece liquido)
bm_=mat('boca',(0,0,0),1.,0.,Emission_Color=(1.,.17,.014,1),Emission_Strength=0.);C['boca']=bm_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];bpy.ops.mesh.primitive_circle_add(vertices=64,radius=.224,fill_type='NGON',location=(0,0,2.075));o=bpy.context.object;o.data.materials.append(bm_);o.parent=G
giro('tubo',[2.08,2.15,2.225],[.226,.226,.2255],acoD,nx=128,pai=G,dentro=True)
