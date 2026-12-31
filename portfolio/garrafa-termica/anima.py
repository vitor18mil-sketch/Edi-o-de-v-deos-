# anima.py saida_dir escala amostras f0 f1 passo
import sys,os,time;OUT,ESC,AM,F0,F1,PS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
exec(open('/tmp/claude-0/s/699197924864/scratchpad/borralho/mundo.py').read());import tempo as T
from mathutils import Quaternion as Q
os.makedirs(OUT,exist_ok=True);s.cycles.samples=AM;s.render.resolution_percentage=ESC;s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','2'));s.render.image_settings.compression=60;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5;s.cycles.adaptive_threshold=float(os.environ.get('AD','.01'));s.cycles.adaptive_min_samples=int(os.environ.get('MI','0'))
PV=vazio('pivo');G.parent=PV;G.location=(0,0,-T.CZ);PV.rotation_mode=CAM.rotation_mode=TA.rotation_mode='QUATERNION'
# ---------- casca de gelo que derrete em volta das linhas acesas
w,h=1024,720;zc=np.linspace(.0,2.68,h);n1=ruido2(w,h,C_,2.68,1.2,1,1.5).astype('f4');n2=ruido2(w,h,C_,2.68,7,2,1.4).astype('f4');n3=ruido2(w,h,C_,2.68,26,3,1.3).astype('f4')
sul=(cv2.imread(AQ+'sulco.png',0)[::-1]<120).astype('u1');od=np.load(AQ+'ordem.npy')[::-1];hq=int(round(h*HT/2.68));NV=sorted(set(np.round(np.unique(od),3)));DD=[]
sg=cv2.resize(sul,(w*2,hq*2),interpolation=cv2.INTER_AREA);og=cv2.resize(od,(w*2,hq*2),interpolation=cv2.INTER_NEAREST)
for v in NV:
    m=((sg>0)&(np.abs(og-v)<.004)).astype('u1')
    if m.sum()<20:continue
    d=cv2.distanceTransform(1-np.hstack([m,m]),cv2.DIST_L2,5)[:,:]*(C_/(w*2));d=np.minimum(d[:,:w*2],d[:,w*2:]);q=np.full((h,w),9.,'f4');q[:hq]=cv2.resize(d,(w,hq));DD.append((v,np.roll(q,w//2,1)))
base=np.where(zc<2.16,perfil(zc),np.where(zc<2.245,.287,.302));base=cv2.GaussianBlur(base.astype('f4')[:,None],(1,9),0);an=(np.arange(w)/w)*2*np.pi;Zc=zc[:,None].astype('f4');xw=np.minimum(np.arange(w),w-np.arange(w))[None]*C_/w
GEADA=float(os.environ.get('GE','.505'));LEITE=float(os.environ.get('LE','.03'))
# gelo transparente: camada lisa e molhada que escorreu, com geada em manchas; a garrafa preta aparece por baixo
fl=ruido2(w,h,C_,2.68/7,5,21,1.7).astype('f4');fl2=ruido2(w,h,C_,2.68/5,15,22,1.7).astype('f4');lb=ruido2(w,h,C_,2.68,2.0,23,1.6).astype('f4')
gelo=bpy.data.materials.new('gelo');gelo.use_nodes=True;gn=gelo.node_tree;gn.nodes.remove(gn.nodes['Principled BSDF']);L_=gn.links.new;N_=gn.nodes.new
def pr_(**k):
    q=N_('ShaderNodeBsdfPrincipled')
    for a,b in k.items():q.inputs[a.replace('_',' ')].default_value=b
    return q
def ma_(op,a,b=None,c=None,cl=False):
    q=N_('ShaderNodeMath');q.operation=op;q.use_clamp=cl
    for i,x in enumerate((a,b,c)):
        if x is None:continue
        if hasattr(x,'links'):L_(x,q.inputs[i])
        else:q.inputs[i].default_value=x
    return q.outputs[0]
tc_=N_('ShaderNodeTexCoord');mp_=N_('ShaderNodeMapping');mp_.inputs['Scale'].default_value=(1.,1.,.38);L_(tc_.outputs['Object'],mp_.inputs[0])
def rn2(sc,de,ro,v=None):
    q=N_('ShaderNodeTexNoise');q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=de;q.inputs['Roughness'].default_value=ro;L_(v or mp_.outputs[0],q.inputs[0]);return q.outputs[0]
g1_=rn2(5.,4.,.62);g2_=rn2(46.,5.,.72,tc_.outputs['Object']);g3_=rn2(17.,3.,.6)
vo_=N_('ShaderNodeTexVoronoi');vo_.feature='DISTANCE_TO_EDGE';vo_.inputs['Scale'].default_value=4.2;dv_=N_('ShaderNodeVectorMath');dv_.operation='ADD';nv_=N_('ShaderNodeTexNoise');nv_.inputs['Scale'].default_value=3.;L_(tc_.outputs['Object'],nv_.inputs[0]);sv_=N_('ShaderNodeVectorMath');sv_.operation='SCALE';sv_.inputs['Scale'].default_value=.35;L_(nv_.outputs[1],sv_.inputs[0]);L_(tc_.outputs['Object'],dv_.inputs[0]);L_(sv_.outputs[0],dv_.inputs[1]);L_(dv_.outputs[0],vo_.inputs[0])
tri_=ma_('MULTIPLY',ma_('SUBTRACT',1.,ma_('MULTIPLY',vo_.outputs[0],38.),cl=True),ma_('MULTIPLY',ma_('SUBTRACT',g1_,.46),2.6,cl=True),cl=True)
gd_=ma_('ADD',ma_('MULTIPLY',ma_('SUBTRACT',g1_,GEADA),7.),ma_('MULTIPLY',ma_('SUBTRACT',g2_,.5),3.2))       # manchas de geada com borda de cristal
sg_=N_('ShaderNodeSeparateXYZ');ge_=N_('ShaderNodeNewGeometry');L_(ge_.outputs['Normal'],sg_.inputs[0]);cim_=ma_('MULTIPLY',ma_('SUBTRACT',sg_.outputs[2],.30),2.2,cl=True)
fac_=ma_('ADD',ma_('ADD',ma_('MULTIPLY',ma_('MAXIMUM',gd_,0.),.62,cl=True),ma_('MULTIPLY',cim_,.7)),ma_('ADD',ma_('MULTIPLY',tri_,.55),LEITE),cl=True)
ga=N_('ShaderNodeAttribute');ga.attribute_name='calor'
vid_=pr_(Base_Color=(.66,.90,1.,1),Coat_Weight=.6,Coat_Roughness=.03,Metallic=0.,Transmission_Weight=1.,IOR=1.31);L_(ma_('ADD',.02,ma_('MULTIPLY',ma_('MAXIMUM',ma_('SUBTRACT',g3_,.48),0.),.7)),vid_.inputs['Roughness'])
gea_=pr_(Base_Color=(.90,.97,1.,1),Roughness=.55,Subsurface_Weight=.0,Subsurface_Scale=.05,Specular_IOR_Level=.6);gea_.inputs['Subsurface Radius'].default_value=(.5,.8,1.)
gea_.inputs['Emission Color'].default_value=(1.,.17,.015,1);L_(ma_('MULTIPLY',ma_('MAXIMUM',ma_('SUBTRACT',ga.outputs['Fac'],.10),0.),1.15),gea_.inputs['Emission Strength'])
b1_=N_('ShaderNodeBump');b1_.inputs['Strength'].default_value=.55;b1_.inputs['Distance'].default_value=.012;L_(g3_,b1_.inputs['Height']);L_(b1_.outputs[0],vid_.inputs['Normal'])
b2_=N_('ShaderNodeBump');b2_.inputs['Strength'].default_value=.6;b2_.inputs['Distance'].default_value=.012;L_(g2_,b2_.inputs['Height']);L_(b2_.outputs[0],gea_.inputs['Normal'])
mx_=N_('ShaderNodeMixShader');L_(fac_,mx_.inputs[0]);L_(vid_.outputs[0],mx_.inputs[1]);L_(gea_.outputs[0],mx_.inputs[2]);L_(mx_.outputs[0],gn.nodes['Material Output'].inputs[0]);gelo.cycles.emission_sampling='NONE'

CR=malha('crosta',np.zeros((w*h,3),'f4')+np.arange(w*h)[:,None]*1e-5,grade(w,h),gelo,pai=G);CR.data.attributes.new('calor','FLOAT','POINT');CR.data.polygons.foreach_set('use_smooth',np.ones(len(CR.data.polygons),bool));ULT=[None]
_nome=T.pchip([4.40,4.60,4.80,5.02,5.30],[.066,.030,-.018,-.062,-.080])
def casca(t):
    fr=T.frente(t)
    qe=np.full((h,w),9.,'f4');qg=qe.copy()
    for v,q in DD:
        a=T.cl((fr-v)/.05);b=T.cl((T.frente(t-.42)-v)/.10) if t>.5 else 0
        if a>0:qg=np.minimum(qg,q+.12*(1-a))
        if v>.99:                     # nome da marca: o gelo recua aos poucos, sem salto e sem deixar farelo
            if t>4.44:qe=np.minimum(qe,q+float(_nome(t)))
        elif b>0:qe=np.minimum(qe,q+.06*(1-b)-.085*T.cl((T.frente(t-.42)-v)/.42))
    pr=T.cl((t-3.3)/1.9);cen=np.exp(-((xw/.32)**2+((Zc-1.02)/.40)**2))*pr
    m=np.minimum(1.9-np.minimum(Zc,2.68-Zc)*.15+n1*.12,1.3);ab=np.clip((qe-.022*pr-.010-.012*n2-.12*cen)/.034,-1,1);m=np.minimum(m,ab*1.2).clip(-.4,1);es=np.where(m>0,np.sqrt(m.clip(0,1)),0);cres=.90+.10*T.eo(t/2.2)
    esp=es*(.040+.014*lb.clip(-1.5,2)+.024*fl.clip(-1.5,2.5)+.0075*fl2+.0011*n3+.034*np.exp(-((Zc-2.31)/.045)**2)+.055*np.exp(-Zc/.10))*cres;rr=base+np.where(m>0,np.maximum(esp,np.maximum(.013+.38*(esp-.013),.004)*np.clip(m*2.5,0,1))+m*.004,m*.06);co=np.empty((h,w,3),'f4');co[...,0]=rr*np.sin(an);co[...,1]=-rr*np.cos(an);co[...,2]=Zc;CR.data.vertices.foreach_set('co',co.ravel())
    cal=np.exp(-(qg.clip(0)/.040)**1.3)*.62*(.6+.4*T.forca(t))+np.exp(-qg.clip(0)/.13)*.10
    pu=T.pulso(t)
    if pu>.01:cal=cal+pu*np.exp(-DD[3][1]/.10)*.8+pu*.7*np.exp(-DD[1][1]/.09)
    CR.data.attributes['calor'].data.foreach_set('value',cal.astype('f4').ravel());CR.data.update()
rg=random.Random(5);cla=mat('pingente',(.80,.92,1.),.08,0.,Transmission_Weight=.85,IOR=1.31);PG=[]
for i in range(46):
    a_=rg.uniform(0,2*math.pi);top,ra=(2.31,.362) if i<30 else (1.80,.448);cp=rg.uniform(.05,.24)*(1 if i<30 else .7);r0=.010+cp*.075;zz=np.linspace(0,1,14);aa=np.arange(10)/10*2*np.pi;v=np.array([[ra*math.sin(a_)+r0*(1-t)**.8*math.cos(b)*(1+.18*math.sin(t*22+i)),-ra*math.cos(a_)+r0*(1-t)**.8*math.sin(b)*(1+.18*math.sin(t*22+i)),top-cp*t] for t in zz for b in aa]);PG.append(malha('pg',v,grade(10,14),cla,pai=G))
nv=mat('neve',(.86,.92,1.),.75,0.,Subsurface_Weight=.4,Subsurface_Scale=.04);u=np.linspace(0,1,40);aa=np.arange(128)/128*2*np.pi;nn=ruido2(128,40,6,1,1.2,8,1.5);v=np.array([[.312*uu*math.sin(b)*(1+.03*nn[i,j]),-.312*uu*math.cos(b)*(1+.03*nn[i,j]),2.66+.105*(1-uu**4)*(1+.18*nn[i,j])] for i,uu in enumerate(u) for j,b in enumerate(aa)]);PG.append(malha('capa',v,grade(128,40),nv,pai=G))
# gelo na alca: capa fina, pingentes pequenos e neve em cima
_hx=np.array([-.322,-.340,-.29,-.16,0,.16,.29,.340,.322]);_hz=np.array([2.43,2.60,2.79,2.89,2.925,2.89,2.79,2.60,2.43])
cg=bpy.data.curves.new('algelo','CURVE');cg.dimensions='3D';cg.bevel_depth=.041;cg.bevel_resolution=8;cg.use_fill_caps=True;sg2=cg.splines.new('NURBS');pt_=[(-.322,0,2.47),(-.340,0,2.60),(-.29,0,2.86),(0,0,2.95),(.29,0,2.86),(.340,0,2.60),(.322,0,2.47)];sg2.points.add(len(pt_)-1)
for q_,p_ in zip(sg2.points,pt_):q_.co=(*p_,1);q_.radius=rg.uniform(.86,1.40)
sg2.order_u=4;sg2.use_endpoint_u=True;cg.resolution_u=24;ga2=gelo.copy();[setattr(n_.inputs[1],'default_value',.43) for n_ in ga2.node_tree.nodes if n_.type=='MATH' and n_.operation=='SUBTRACT' and abs(n_.inputs[1].default_value-GEADA)<1e-5];cg.materials.append(ga2);oa=bpy.data.objects.new('algelo',cg);s.collection.objects.link(oa);oa.parent=G;PG.append(oa)
for i in range(9):
    u_=.14+.72*(i+rg.uniform(-.25,.25))/8;x_=float(np.interp(u_,np.linspace(0,1,9),_hx));z_=float(np.interp(u_,np.linspace(0,1,9),_hz))-.012;cp=rg.uniform(.05,.15);r0=.013+cp*.06;zz=np.linspace(0,1,14);aa=np.arange(10)/10*2*np.pi
    PG.append(malha('pg',np.array([[x_+r0*(1-t)**.8*math.cos(b)*(1+.18*math.sin(t*22+i)),r0*(1-t)**.8*math.sin(b)*(1+.18*math.sin(t*22+i)),z_-cp*t] for t in zz for b in aa]),grade(10,14),cla,pai=G))
# ---------- cacos: estouro rapido, camera lenta, queda; ficam no chao
g2=mat('caco',(.80,.92,1.),.06,0.,Transmission_Weight=.9,IOR=1.31);g3=mat('caco2',(.74,.89,1.),.20,0.,Transmission_Weight=.62,IOR=1.31);tq=no(g3,'ShaderNodeTexNoise',Scale=22.,Detail=5.);obj(g3,tq.inputs[0]);rel(g3,tq.outputs[0],.5,.02);NC=520;CC=[];rn_=np.random.RandomState(8);P0=np.zeros((NC,3));VV=np.zeros((NC,3));EX=[];WW=np.zeros(NC);TM=np.zeros(NC)
for i in range(NC):
    a_=rn_.uniform(0,2*np.pi);z=rn_.uniform(.05,2.72);r0=float(np.interp(z,zc,base[:,0]))+.03;P0[i]=(r0*math.sin(a_),-r0*math.cos(a_),z);sp=rn_.uniform(.30,1.)**1.6*2.5;VV[i]=(math.sin(a_)*sp+rn_.normal(0,.18),-math.cos(a_)*sp+rn_.normal(0,.18),rn_.normal(.35,.45)*sp+(z-1.2)*.35)
    t_=(rn_.uniform(.010,.045) if rn_.rand()<.72 else rn_.uniform(.055,.105) if rn_.rand()<.75 else rn_.uniform(.11,.17));TM[i]=t_;n_=rn_.randint(4,7);q=np.sort(rn_.uniform(0,2*np.pi,n_));ep=t_*rn_.uniform(.22,.45);vv=[(t_*math.cos(b)*rn_.uniform(.6,1),t_*math.sin(b)*rn_.uniform(.6,1),-ep) for b in q];vv+=[(a*rn_.uniform(.7,.95),b*rn_.uniform(.7,.95),ep) for a,b,_ in vv];f=[tuple(range(n_))[::-1],tuple(range(n_,2*n_))]+[(k,(k+1)%n_,n_+(k+1)%n_,n_+k) for k in range(n_)];o=malha('cc',vv,f,g2 if rn_.rand()<.50 else g3,False);o.rotation_mode='QUATERNION';CC.append(o);EX.append(V(rn_.normal(size=3)).normalized());WW[i]=rn_.uniform(2.,9.)
def cacos(t):
    x=max(t-T.D[0],0.);r=(1-math.exp(-9*x))/9*6.0+.20*min(x,1.35)+2.6*max(x-1.35,0)**1.5   # rapido, lento, volta a correr
    q=.22*x*x if x<1.2 else .22*1.44+.9*(x-1.2)+4.9*(x-1.2)**2;P=P0+VV*r*np.array([1,1,.9]);P[:,2]-=q;ch=P[:,2]<TM*.35;P[:,2]=np.maximum(P[:,2],TM*.35);return P,r,ch
_pc={}
def grava(f):   # posicoes no quadro f (com borrao entre quadros)
    t=f/30;p,al,le,az=T.camera(t);CAM.location=V(p);CAM.rotation_quaternion=(V(al)-V(p)).to_track_quat('-Z','Y');cdat.lens=le;CAM.keyframe_insert('location',frame=f);CAM.keyframe_insert('rotation_quaternion',frame=f);cdat.keyframe_insert('lens',frame=f)
    RIG.rotation_euler=(0,0,math.radians(az));RIG.keyframe_insert('rotation_euler',frame=f)
    hh_,ti,ya=T.garrafa(t);v=V((math.sin(math.radians(az)),-math.cos(math.radians(az)),0));PV.location=(0,0,hh_);PV.rotation_quaternion=Q(v,math.radians(ti))@Q((0,0,1),math.radians(ya));PV.keyframe_insert('location',frame=f);PV.keyframe_insert('rotation_quaternion',frame=f)
    g=T.portas(t);abre(g,.10*T.ss(T.cl((g-1)/45)))
    for P in C['eixos']:P.keyframe_insert('rotation_euler',frame=f);P.keyframe_insert('location',frame=f)
    z,gi,la,inc=T.tampa(t);r=math.radians(az-ya+18);TA.location=(la*math.cos(r),la*math.sin(r),z+(2.45*(1-math.cos(math.radians(inc)))));ax=V((-math.sin(r),math.cos(r),0));TA.rotation_quaternion=Q(ax,math.radians(inc))@Q((0,0,1),math.radians(gi));off=TA.rotation_quaternion@V((0,0,2.45))-V((0,0,2.45));TA.location=V((la*math.cos(r),la*math.sin(r),z))-off;TA.keyframe_insert('location',frame=f);TA.keyframe_insert('rotation_quaternion',frame=f)
    if 158<f<300:
        P,rr,chh=cacos(t);y0=T.garrafa(T.D[0])[2];c_,s_=math.cos(math.radians(y0)),math.sin(math.radians(y0))
        for i,o in enumerate(CC):
            o.location=(P[i,0]*c_-P[i,1]*s_,P[i,0]*s_+P[i,1]*c_,P[i,2]);a=WW[i]*rr*2.2
            if chh[i]:a=_pc.get(i,a)
            else:_pc[i]=a
            o.rotation_quaternion=Q(EX[i],a);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=5
for m in bpy.data.materials:
    n=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
    if n:n.subsurface_method='RANDOM_WALK' if m.name.startswith('gelo') else 'BURLEY'
t0=time.time();fs=[f for f in range(F0,F1,PS)];fk=sorted(set(k for f in fs for k in (f-1,f,f+1) if k>=0))
if any(k>=300 for k in fk):fk=sorted(set(fk)|{298,299})
for f in fk:grava(f)
def lin(ac):
    for l in ac.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
for ac in bpy.data.actions:lin(ac)
print('TEMPO montar',round(time.time()-t0,1),flush=True)
for f in fs:
    out=f'{OUT}/{f:04d}.png'
    if os.path.exists(out):continue
    t0=time.time();t=f/30;frio=t<T.D[0]
    CR.hide_render=not frio
    for i_,o in enumerate(PG):o.hide_render=(not frio) or 30<=i_<46   # a fileira de baixo ficava solta quando o gelo recuava
    if frio:casca(t)
    for o in CC:o.hide_render=frio
    ab=T.portas(t);modo(ab>.02);C['frente'].default_value=T.frente(t);C['forca'].default_value=T.forca(t);C['brasa'](24*T.cl(ab/3)*(1-.45*T.ss(T.cl((ab-15)/40)))*(.8+.2*T.forca(t)))
    C['luz']((.86+.14*T.tempest(t))*(1+.9*math.exp(-9*(t-T.D[0]))*(t>=T.D[0])))
    x=t-T.D[4];C['racha'].default_value=-.2 if x<0 else 1.25*T.eo(x/.55,3);C['racha_luz'].default_value=0 if x<0 else 1.25*math.exp(-.42*max(x-.5,0))*(.7+.3*T.forca(t))*(1-T.ss(T.rp(t,17.4,18.6)))
    C['boca'].default_value=0 if t<15.45 or t>18.0 else float(os.environ.get('BO','60'))*T.ss(T.rp(t,15.45,15.95))
    s.frame_set(f);s.render.filepath=out[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(out[:-4]+'.tmp.png',out);print('TEMPO',f,round(time.time()-t0,1),flush=True)
