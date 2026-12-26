# Pessoa de costas: corpo CC0 do MakeHuman, pose por ossos, roupa simulada. Olha para +y.
import json,numpy as np,bpy,sys,os
MH=os.environ.get('MH',os.path.dirname(os.path.abspath(__file__))+'/mh')+'/'
P='makehuman_data_'
def carrega():
    V=[];F=[];G=[];g=''
    for l in open(MH+'base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '):g=l[2:].strip()
        elif l.startswith('f '):F.append([int(p.split('/')[0])-1 for p in l.split()[1:]]);G.append(g)
    V=np.array(V)
    for t,w in((P+'targets_macrodetails_caucasian-male-young.target',1),(P+'targets_macrodetails_universal-male-young-averagemuscle-averageweight.target',1),(P+'targets_macrodetails_height_male-young-averagemuscle-averageweight-maxheight.target',.25)):
        for l in open(MH+t):
            if l[0]!='#' and l.strip():
                a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
    V=np.stack([-V[:,0],V[:,2],V[:,1]],1)*.1   # olhando para +y
    b=[f for f,q in zip(F,G) if q=='body'];V[:,2]-=V[np.unique(np.concatenate(b))][:,2].min()
    return V,F,G
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c+1e-9)
def eixo(e,g):
    e=np.array(e,float);e/=np.linalg.norm(e);t=np.radians(g);K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def posa(V,maoR=None,maoL=None,cabeca=(0,0),tronco=0,peso=.0,cotR=(.6,-.4,-1),cotL=(-.6,-.4,-1),perna=5):
    S=json.load(open(MH+P+'rigs_default.mhskel'));B=S['bones'];J=S['joints'];W=json.load(open(MH+P+'rigs_default_weights.mhw'))['weights']
    j=lambda n:V[J[n]].mean(0);H={b:j(B[b]['head']) for b in B};T={b:j(B[b]['tail']) for b in B}
    R={};O={};ordem=[]
    def desce(b):
        ordem.append(b)
        for c in B:
            if B[c]['parent']==b:desce(c)
    [desce(b) for b in B if not B[b]['parent']]
    def glob(b,Rl=np.eye(3)):
        p=B[b]['parent'];Rp=R[p] if p else np.eye(3);O[b]=(O[p]+Rp@(H[b]-H[p])) if p else H[b]+np.array([0,0,0]);R[b]=Rl@Rp
    alvo={}
    for b in ordem:
        L=np.eye(3)
        if b=='spine03':L=eixo((0,0,1),tronco/2)
        if b=='spine01':L=eixo((0,0,1),tronco/2)
        if b=='neck01':L=eixo((1,0,0),cabeca[0]/2)@eixo((0,0,1),cabeca[1]/2)
        if b=='head':L=eixo((1,0,0),cabeca[0]/2)@eixo((0,0,1),cabeca[1]/2)
        if b in('upperleg01.R','upperleg01.L'):L=eixo((0,1,0),perna if b[-1]=='R' else -perna)
        glob(b,L)
        for s,m,cot in(('R',maoR,cotR),('L',maoL,cotL)):
            if b=='clavicle.'+s and m is not None and m[2]>1.45:R[b]=eixo((0,1,0),(-1 if s=='R' else 1)*10)@R[b]
            if b in('upperarm01.'+s,'upperarm02.'+s,'lowerarm01.'+s,'lowerarm02.'+s,'wrist.'+s):
                k=b[:-2]
                if k=='upperarm01':
                    a=np.linalg.norm(H['lowerarm01.'+s]-H[b]);c=np.linalg.norm(H['wrist.'+s]-H['lowerarm01.'+s]);o=O[b]
                    if m is None:
                        sg=1 if s=='R' else -1;d1=np.array([.24*sg,-.05,-1]);d1/=np.linalg.norm(d1);e=o+d1*a;d2=np.array([.05*sg,.16,-1]);alvo[s]=(d1,d2,np.array([0,.1,-1]))
                    else:
                        D=np.array(m)-o;d=min(np.linalg.norm(D),(a+c)*.985);D/=np.linalg.norm(D);x=(a*a-c*c+d*d)/2/d;h=np.sqrt(max(a*a-x*x,0));q=np.array(cot,float);q-=D*(q@D);q/=np.linalg.norm(q);e=o+D*x+q*h;alvo[s]=(e-o,o+D*d-e,np.array([.25*(1 if s=='R' else -1),.75,.45]))
                i=0 if 'upper' in k else 1 if 'lower' in k else 2;u={'upperarm01':('upperarm01','lowerarm01'),'upperarm02':('upperarm01','lowerarm01'),'lowerarm01':('lowerarm01','wrist'),'lowerarm02':('lowerarm01','wrist'),'wrist':('wrist','finger3-1')}[k]
                r=H[u[1]+'.'+s]-H[u[0]+'.'+s];Rp=R[B[b]['parent']];R[b]=rot(Rp@r,alvo[s][i])@Rp
        if b.startswith('finger') and b[6]!='1' :
            s=b[-1];m=maoR if s=='R' else maoL;g=(48 if m is not None else 16)
            ax=R['wrist.'+s]@(H['finger2-1.'+s]-H['finger5-1.'+s]);R[b]=eixo(ax,g*(1 if s=='R' else -1))@R[b]
    N=len(V);X=np.zeros((N,3));sw=np.zeros(N)
    for b,w in W.items():
        w=np.array(w);i=w[:,0].astype(int);X[i]+=w[:,1:]*((V[i]-H[b])@R[b].T+O[b]);sw[i]+=w[:,1]
    ok=sw>1e-6;X[ok]/=sw[ok][:,None];X[~ok]=V[~ok];return X,O,R
def malha(n,V,F,suave=True):
    u=np.unique(np.concatenate([np.array(f) for f in F]));mp=-np.ones(len(V),int);mp[u]=np.arange(len(u))
    m=bpy.data.meshes.new(n);m.from_pydata(V[u].tolist(),[],[[int(mp[i]) for i in f] for f in F]);m.update()
    o=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(o);m.polygons.foreach_set('use_smooth',[suave]*len(m.polygons));return o
def ativa(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def aplica(o):
    dg=bpy.context.evaluated_depsgraph_get();dg.update();m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=m
def roupa(n,X,F,folga,V0=None,barra=0,quadros=18,rigidez=6,abre=1.06):
    import bmesh
    u=np.unique(np.concatenate([np.array(f) for f in F]));o=malha(n,X,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
    nn=[v.normal.copy() for v in bm.verts]
    for v,k in zip(bm.verts,nn):v.co+=k*folga
    if barra:
        bm.verts.ensure_lookup_table();r0=V0[u];zc=r0[:,2].min()+.12
        es=[e for e in bm.edges if e.is_boundary and all(r0[v.index][2]<zc and abs(r0[v.index][0])<.3 for v in e.verts)]
        bv={v for e in es for v in e.verts};zm=sum(v.co.z for v in bv)/len(bv)
        for v in bv:v.co.z=zm
        c=None
        for k in range(3):
            r=bmesh.ops.extrude_edge_only(bm,edges=es);vs=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)];es=[g for g in r['geom'] if isinstance(g,bmesh.types.BMEdge)]
            cx=sum((v.co for v in vs),vs[0].co*0)/len(vs)
            zm=cx.z
            for v in vs:e=(1.17,1.07,1.02)[k];v.co.x=cx.x+(v.co.x-cx.x)*e;v.co.y=cx.y+(v.co.y-cx.y)*(e+.05);v.co.z=(v.co.z*.4+zm*.6)-barra/3
    bm.to_mesh(o.data);bm.free();s=o.modifiers.new('s','SUBSURF');s.levels=1;aplica(o)
    c=o.modifiers.new('c','CLOTH');q=c.settings;q.quality=5;q.mass=.25;q.tension_stiffness=q.compression_stiffness=18;q.shear_stiffness=6;q.bending_stiffness=rigidez*.02;q.air_damping=2
    c.collision_settings.distance_min=.005;c.collision_settings.collision_quality=2;c.collision_settings.use_self_collision=False;c.point_cache.frame_end=quadros
    sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=quadros
    if n=='calca':
        g=o.vertex_groups.new(name='p');zt=max(v.co.z for v in o.data.vertices);g.add([v.index for v in o.data.vertices if v.co.z>zt-.05],1,'REPLACE');q.vertex_group_mass='p'
    for f in range(1,quadros+1):sc.frame_set(f)
    print(n,len(o.data.vertices),flush=True);aplica(o);sc.frame_set(1);s=o.modifiers.new('e','SOLIDIFY');s.thickness=.006;s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1;aplica(o)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def cabelo(p,semente=3,n=900):
    # mechas achatadas que saem do couro cabeludo e caem para a nuca
    rng=np.random.default_rng(semente);me=p['corpo'].data;Rh=p['Rh'];hb=p['hb']
    P=(p['loc']);hd=np.linalg.norm(P,axis=1)<.33;c=np.array([0,P[hd][:,1].mean()*0+.015,.105])
    d=(P-c);ok=hd&(P[:,2]>.0)
    # couro: acima da linha orelha-nuca, fora do rosto
    lim=np.where(P[:,1]>.03,.10+.9*(P[:,1]-.03),.02);ok&=(P[:,2]>lim)
    ids=np.where(ok)[0];vs=[];fs=[]
    for k in range(n):
        a=P[rng.choice(ids)];b=P[rng.choice(ids)]
        q=(a+b)/2 if np.linalg.norm(a-b)<.07 else a
        if k%3==0:q=P[ids[np.argsort(-P[ids][:,2]+rng.normal(0,.02,len(ids)))[rng.integers(0,max(4,len(ids)//4))]]]
        nrm=(q-c);nrm/=np.linalg.norm(nrm);L=rng.uniform(.055,.105)*(1.15 if q[2]>.15 else .8);w=rng.uniform(.008,.016)
        az=np.arctan2(q[1],q[0]);g=np.array([rng.normal(0,.35),-.35+rng.normal(0,.3),-.9 if q[2]<.17 else rng.normal(-.1,.3)])
        g-=nrm*(g@nrm);g/=np.linalg.norm(g)+1e-6;lado=np.cross(nrm,g);N=6;b0=len(vs)
        for i in range(N+1):
            t=i/N;x=q+nrm*(.004+.045*np.sin(min(t*1.9,1.57))*(1-.35*t))+g*L*t**1.25;ww=w*(1-t**2.2)+.0006
            for m,h in((-1,0),(0,.55),(1,0)):vs.append(hb+Rh@(x+lado*ww*m+nrm*ww*h))
        for i in range(N):
            for m in(0,1):u=b0+i*3+m;fs.append((u,u+1,u+4,u+3))
    m=bpy.data.meshes.new('cabelo');m.from_pydata([tuple(v) for v in vs],[],fs);o=bpy.data.objects.new('cabelo',m);bpy.context.collection.objects.link(o);m.polygons.foreach_set('use_smooth',[True]*len(fs));return o
def pessoa(**k):
    V,F,G=carrega();X,O,R=posa(V,**k)
    corpo=malha('corpo',X,[f for f,g in zip(F,G) if g=='body']);t=[f for f,g in zip(F,G) if g=='helper-tights']
    fr=np.array([V[f].mean(0) for f in t]);q=np.abs(fr[:,0]);zq=V[[i for f in t for i in f]][:,2]
    pul=np.abs(V[json.load(open(MH+P+'rigs_default.mhskel'))['joints']['wrist.R____head']].mean(0)[0]);cint=O['pelvis.L'][2] if 'pelvis.L' in O else 1.0
    zh=O['upperleg01.R'][2]
    cam=[f for f,p in zip(t,fr) if p[2]>zh+.02 and p[2]<O['neck01'][2]+.03 and abs(p[0])<pul-.01]
    cal=[f for f,p in zip(t,fr) if p[2]<zh+.13 and p[2]>.05 and abs(p[0])<.35]
    corpo.modifiers.new('col','COLLISION');corpo.collision.thickness_outer=.006;corpo.collision.cloth_friction=12
    ca=roupa('calca',X,cal,.026,rigidez=12);ca.modifiers.new('col','COLLISION').settings.thickness_outer=.004
    cs=roupa('camisa',X,cam,.034,V0=V,barra=.17,rigidez=4,abre=1.05)
    # tira a camisa de dentro da calca
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bv=BVHTree.FromPolygons([v.co[:] for v in ca.data.vertices],[p.vertices[:] for p in ca.data.polygons]);zt=max(v.co.z for v in ca.data.vertices);mc=cs.data
    zb=min(v.co.z for v in mc.vertices if abs(v.co.x)<.14)
    for v in mc.vertices:
        if zb-.02<v.co.z<zt+.06 and np.hypot(v.co.x,v.co.y)<.34:
            c0=Vector((X[:,0].mean()*0,float(O['pelvis.L'][1]) if 'pelvis.L' in O else 0,v.co.z));d=v.co-c0;l=d.length
            if l<1e-4:continue
            h=bv.ray_cast(c0+d/l*.6,-d/l,.6)
            if h[0] is not None:
                r=.6-h[3]+.014
                if abs(v.co.x)<.21 and l<r:v.co=c0+d/l*(r+(.004 if l>r-.02 else 0))
    for o in(corpo,ca):
        for m in list(o.modifiers):o.modifiers.remove(m)
    s=corpo.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1
    # couro cabeludo: vértices do corpo na cabeça, sem rosto
    hb=O['head'];Rh=R['head'];ub=np.unique(np.concatenate([np.array(f) for f,g in zip(F,G) if g=='body']))
    loc=(X[ub]-hb)@Rh;H=[(tuple(p)) for p in loc]
    p=dict(corpo=corpo,calca=ca,camisa=cs,O=O,Rh=Rh,hb=hb,loc=loc,X=X,ub=ub);p['cabelo']=cabelo(p)
    me=corpo.data;me.materials.append(bpy.data.materials.new('pele'));me.materials.append(bpy.data.materials.new('couro'))
    for f in me.polygons:
        q=np.mean([loc[i] for i in f.vertices],0)
        if np.linalg.norm(q)<.33 and q[2]>(.10+.9*(q[1]-.03) if q[1]>.03 else .03):f.material_index=1
    return p

if __name__=='__main__':
    # figura.py saida.blend '{"maoR":[..]}'
    bpy.ops.wm.read_factory_settings(use_empty=True);k=json.loads(sys.argv[2]);p=pessoa(**k)
    for n in('corpo','calca','camisa','cabelo'):
        for m in p[n].modifiers:
            if m.type=='COLLISION':p[n].modifiers.remove(m)
        p[n].name=n
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]));print('mao',p['O']['wrist.R'])
