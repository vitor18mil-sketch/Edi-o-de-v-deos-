import warnings;warnings.filterwarnings("ignore")
import bpy,sys,math,os,time
from mathutils import Vector,Matrix
S=os.path.dirname(os.path.abspath(__file__))
cl=lambda v,a=0,b=1:min(b,max(a,v));sg=lambda t,a,b:cl((t-a)/(b-a));io=lambda x:x*x*(3-2*x);out=lambda x:1-(1-x)**3;mix=lambda a,b,k:a+(b-a)*k
io5=lambda x:x*x*x*(x*(x*6-15)+10)
def mola(t,z=.6,w=10):
    if t<=0:return 0
    d=w*math.sqrt(1-z*z);return 1-math.exp(-z*w*t)*(math.cos(d*t)+z*w/d*math.sin(d*t))
D=math.pi/180
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items():
        i=b.inputs[a.replace('_',' ')];i.default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 else v
    return m,b,m.node_tree
def img(nt,p,cs='sRGB'):
    n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(p);n.image.colorspace_settings.name=cs;n.extension='EXTEND';return n
def placa(nome,w,h,r,esp,bis,m,n=14):
    # caixa de cantos redondos por curva: chanfro limpo pega o fio de luz
    c=bpy.data.curves.new(nome,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';s=c.splines.new('POLY');P=[];w2,h2=w/2-bis,h/2-bis;r=max(.01,r-bis)
    for cx,cy,a in((w2-r,h2-r,0),(-w2+r,h2-r,90),(-w2+r,-h2+r,180),(w2-r,-h2+r,270)):
        P+=[(cx+r*math.cos((a+90*i/n)*D),cy+r*math.sin((a+90*i/n)*D)) for i in range(n+1)]
    s.points.add(len(P)-1);[setattr(q,'co',(*p,0,1)) for q,p in zip(s.points,P)];s.use_cyclic_u=True;c.extrude=esp/2-bis;c.bevel_depth=bis;c.bevel_resolution=5
    o=bpy.data.objects.new(nome,c);bpy.context.collection.objects.link(o);o.data.materials.append(m)
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);bpy.data.objects.remove(o);o=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=abs(p.normal.z)<.999
    return o
def uvplano(o,w,h):
    me=o.data;u=me.uv_layers.active or me.uv_layers.new()
    for l in me.loops:
        v=me.vertices[l.vertex_index].co;u.data[l.index].uv=(v.x/w+.5,v.y/h+.5)
def luz(nome,loc,alvo,sx,sy,cor,w):
    l=bpy.data.lights.new(nome,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.color=cor;l.energy=w;o=bpy.data.objects.new(nome,l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def fundo(y,w,z,forca):
    m=bpy.data.materials.new('fundo');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');o=nt.nodes.new('ShaderNodeOutputMaterial');i=img(nt,S+'/fundo2/020.jpg');i.extension='MIRROR';tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,3,1);mp.inputs['Location'].default_value=(-2,-1,0);nt.links.new(tc.outputs['UV'],mp.inputs[0]);nt.links.new(mp.outputs[0],i.inputs[0]);nt.links.new(i.outputs[0],e.inputs[0]);e.inputs[1].default_value=forca;nt.links.new(e.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,y,z),rotation=(90*D,0,0));p=bpy.context.object;p.scale=(w*5,w*16/3,1);p.data.materials.append(m);return p,i,e
def pedra(z=0,claro=1.):
    m,b,nt=mat('pedra',Roughness=.32);t=img(nt,S+'/mesa_ard.jpg');t.extension='MIRROR';tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,5,5);nt.links.new(tc.outputs['UV'],mp.inputs[0]);nt.links.new(mp.outputs[0],t.inputs[0])
    h=nt.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.45;h.inputs['Value'].default_value=.55*claro;nt.links.new(t.outputs[0],h.inputs['Color']);nt.links.new(h.outputs[0],b.inputs['Base Color'])
    r=nt.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.02;r.inputs[2].default_value=.25;r.inputs[3].default_value=.16;r.inputs[4].default_value=.5;nt.links.new(t.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Roughness'])
    bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;bu.inputs['Distance'].default_value=.05;nt.links.new(t.outputs[0],bu.inputs['Height']);nt.links.new(bu.outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=70,location=(0,6,z));o=bpy.context.object;o.data.materials.append(m);return o
def camera():
    c=bpy.data.cameras.new('c');c.sensor_fit='HORIZONTAL';c.sensor_width=24;c.lens=72;c.dof.use_dof=True;c.dof.aperture_fstop=.35;c.dof.aperture_blades=0;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;return o
def mira(cam,al,W,az,el,ro=0,foco=None):
    d=W*72/24;f=Vector((math.sin(az*D)*math.cos(el*D),-math.cos(az*D)*math.cos(el*D),math.sin(el*D)));p=al+f*d;cam.location=p;q=(-f).to_track_quat('-Z','Y');cam.rotation_mode='QUATERNION';q=q@Matrix.Rotation(ro*D,3,'Z').to_quaternion();cam.rotation_quaternion=q;cam.data.dof.focus_distance=d if foco is None else foco
def ajusta(am,esc,borrao):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=am;c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.max_bounces=5;c.glossy_bounces=4;c.diffuse_bounces=2;c.transmission_bounces=2;c.transparent_max_bounces=8;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4
    s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=esc;s.render.fps=30;s.render.use_motion_blur=borrao;s.render.motion_blur_shutter=.5;s.render.use_persistent_data=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='PNG';s.render.threads_mode='AUTO';s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.0035,.006,1)
# ============ cena do celular
KA=[(8.60,(.6,2.6),3.4,-52,-4,-10),(9.42,(0,1.24),7.9,-13,3,0),(10.88,(0,1.28),7.6,-6,2,0),(11.42,(-.2,-.85),1.7,0,0,0),(11.7,(-.2,-.85),1.6,0,0,0)]
KB=[(17.40,(-.2,-.85),1.6,0,0,0),(17.92,(0,1.24),7.9,15,3,0),(18.62,(0,1.28),7.7,8,2,0),(19.06,(-.2,-.85),2.4,0,0,8)]
def chave(K,t):
    i=0
    while i<len(K)-2 and t>=K[i+1][0]:i+=1
    a,b=K[i],K[i+1];u=sg(t,a[0],b[0]);e=u if (b[0]-a[0]>.65 and abs(a[2]-b[2])<1) else io5(u);f=lambda j:mix(a[j],b[j],e);W=math.exp(mix(math.log(a[2]),math.log(b[2]),e));return (mix(a[1][0],b[1][0],e),mix(a[1][1],b[1][1],e)),W,f(3),f(4),f(5)
roda=lambda t:io(sg(t,9.56,9.92))+io(sg(t,10.1,10.5)) if t<16 else 2
def fone():
    R={};pai=bpy.data.objects.new('fone',None);bpy.context.collection.objects.link(pai)
    tit,_,_=mat('titanio',Base_Color=(.16,.155,.17),Metallic=1.,Roughness=.27);pr,_,_=mat('preto',Base_Color=(.006,.006,.008),Roughness=.12,Coat_Weight=1.,Coat_Roughness=.03)
    a=placa('aro',4.24,8.72,.62,.40,.11,tit);v=placa('vidro',4.12,8.60,.57,.42,.035,pr)
    m,b,nt=mat('tela',Base_Color=(0,0,0),Roughness=.07,Coat_Weight=.6,Coat_Roughness=.03);b.inputs['Specular IOR Level'].default_value=.45;i=img(nt,S+'/ui/0280.png');nt.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.9
    te=placa('tela',3.98,8.46,.50,.424,.004,m);uvplano(te,3.98,8.46);L=[a,v,te];R['ui']=i
    for y,h in((1.5,1.15),(.35,.55)):
        q=placa('bt',.40*.45,h,.08,.09,.03,tit);q.rotation_euler=(0,90*D,0);q.location=(2.13,y,0);L.append(q)
    cer,_,_=mat('ceramica',Base_Color=(.02,.019,.022),Roughness=.3,Coat_Weight=.5,Coat_Roughness=.12);R['p']=[]
    for k in range(5):
        g=bpy.data.objects.new(f'p{k}',None);bpy.context.collection.objects.link(g);g.parent=pai
        bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=1.05,depth=.10);d=bpy.context.object;d.data.materials.append(cer);bv=d.modifiers.new('b','BEVEL');bv.width=.035;bv.segments=5;bv.limit_method='ANGLE'
        for p in d.data.polygons:p.use_smooth=len(p.vertices)==4
        d.parent=g;m,b,nt=mat(f'foto{k}',Roughness=.5);i=img(nt,S+('/tx/pizza.png' if k==2 else '/tx/vazio.png'));nt.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.25 if k==2 else 1.0;h=nt.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.5;nt.links.new(i.outputs[0],h.inputs['Color']);nt.links.new(h.outputs[0],b.inputs['Base Color'])
        bpy.ops.mesh.primitive_circle_add(vertices=128,radius=1.0,fill_type='NGON',location=(0,0,.0525));f=bpy.context.object;f.data.materials.append(m);uvplano(f,2.0,2.0);f.parent=g;R['p'].append((g,i,f))
    for o in L:o.parent=pai
    R['pai']=pai;return R
def monta_fone():
    limpa();R=fone();pedra(0);R['pl'],R['fd'],R['fe']=fundo(17,17.5,7.6,1.25);R['cam']=camera()
    R['rim']=luz('violeta',(5.6,3.4,7.5),(0,0,4.5),1.1,9,(.40,.16,1),2600);R['rim2']=luz('violeta2',(-5.2,4.4,6.5),(0,0,4.8),.7,8,(.46,.22,1),1300);R['key']=luz('quente',(-5.5,-6.5,10.5),(0,0,4.5),4.5,6,(1,.74,.52),330);R['topo']=luz('topo',(1.2,1.5,12.5),(0,0,6),5,.7,(1,.95,.9),260);luz('chao',(4,-1,3.6),(1,0,0),3,3,(.36,.13,1),120)
    return R
def poe_fone(R,t,K):
    p=R['pai'];sobe=1 if t>16 else io5(sg(t,8.5,9.3));p.location=(0,0,4.40);p.rotation_euler=(90*D-3*D,0,0);bpy.context.view_layer.update()
    rv=roda(t)
    for i,(g,_,f) in enumerate(R['p']):
        d=i-rv;ad=abs(d);h=math.exp(-((d*1.5)**2));px=175+178*ad;py=503-150*d;s=mix(.60,1.50 if i==2 else 1.40,h)*(1-sg(ad,1.05,1.6));v=ad<1.58
        g.location=((px-195)/100,(420-py)/100,.30+.42*h);g.scale=(max(s,.001),)*3;g.rotation_euler=(0,0,d*.5+(.10*(t-9) if i==2 and t<16 else 0));g.hide_render=not v
        for c in g.children:c.hide_render=not v
    (x,y),W,az,el,ro=chave(K,t);M=p.rotation_euler.to_matrix();al=p.location+M@Vector((x,y,.25));mira(R['cam'],al,W,az,el,ro);R['cam'].data.dof.aperture_fstop=.42 if W>5 else mix(.9,.42,sg(W,1.6,5))
def faz_fone(L,out,K,am,esc,borrao):
    R=monta_fone();ajusta(am,esc,borrao);sc=bpy.context.scene
    for f in range(min(L)-1,max(L)+2):
        poe_fone(R,f/30,K);p=R['cam'];p.keyframe_insert('location',frame=f);p.keyframe_insert('rotation_quaternion',frame=f);p.data.dof.keyframe_insert('focus_distance',frame=f);p.data.dof.keyframe_insert('aperture_fstop',frame=f)
        for g,_,_ in R['p']:
            for a in('location','rotation_euler','scale'):g.keyframe_insert(a,frame=f)
    for f in L:
        o=f'{out}/{f:04d}.png'
        if os.path.exists(o):continue
        t0=time.time();sc.frame_set(f);t=f/30;rv=roda(t)
        for i,(g,im,_) in enumerate(R['p']):
            v=abs(i-rv)<1.56
            for c in g.children:c.hide_render=not v
        ui=min(K is KB and 552 or 351,max(258,f));troca(R['ui'],f'{S}/ui/{f:04d}.png');troca(R['fd'],f'{S}/fundo2/{(f%165)+1:03d}.jpg')
        if K is KB:troca(R['p'][2][1],f'{S}/tx/fios/{f:04d}.jpg')
        lig=1 if t>16 else io(sg(t,8.62,9.0));R['fe'].inputs[1].default_value=1.25
        M=R['pai'].matrix_world;guarda(o,dict(tela=proj(R['cam'],[M@Vector((x,y,.212)) for x,y in((-1.99,4.23),(1.99,4.23),(1.99,-4.23),(-1.99,-4.23))]),pratos=[proj(R['cam'],[g.matrix_world@Vector((1.07*math.cos(k*math.pi/12),1.07*math.sin(k*math.pi/12),z)) for k in range(24) for z in(.05,-.05)]) for i,(g,_,_) in enumerate(R['p']) if abs(i-rv)<1.56]))
        sc.render.filepath=o;bpy.ops.render.render(write_still=True);print(f,round(time.time()-t0,1),flush=True)
def proj(cam,P):
    from bpy_extras.object_utils import world_to_camera_view as w
    return [[round(q.x*1080,2),round((1-q.y)*1920,2)] for q in(w(bpy.context.scene,cam,Vector(p)) for p in P)]
def guarda(o,d):
    import json;json.dump(d,open(o.replace('.png','.json'),'w'))
def troca(n,p):
    if n.image.filepath!=p:
        v=n.image;n.image=bpy.data.images.load(p,check_existing=True)
        if v and v.users==0:bpy.data.images.remove(v)
def lista(s):
    o=[]
    for x in s.split(','):
        a=[int(v) for v in x.replace('/','-').split('-')];o+=[a[0]] if len(a)==1 else list(range(a[0],a[1]+1,a[2] if len(a)>2 else 1))
    return o
# ============ cena da comanda
LP,AP=9.45,5.4
PAS=[(20.62,1.6),(20.86,3.1),(21.22,5.85),(21.72,8.1),(22.05,9.25)]
def saiu(t):
    h=a=.25
    for q,v in PAS:
        h=mix(a,v,out(sg(t,q,q+.22)))
        if t<q+.22:break
        a=v
    return h
KC=[(20.2,(0,2.2,.7),5.2,-16,30,-3),(21.5,(0,-.75,.2),7.75,-5,60,-1),(23.05,(0,-.95,.2),7.3,3,63,1)]
def monta_comanda():
    limpa();R={}
    m,b,nt=mat('madeira',Roughness=.5);tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5.2,5.2,1);mp.inputs['Rotation'].default_value=(0,0,7*D);mp.inputs['Location'].default_value=(.31,.2,0);nt.links.new(tc.outputs['UV'],mp.inputs[0]);T={}
    for k in('diff','nor_gl','rough'):
        q=T[k]=img(nt,S+f'/mad/wood_table_001_{k}.jpg');q.extension='REPEAT';nt.links.new(mp.outputs[0],q.inputs[0])
        if k!='diff':q.image.colorspace_settings.name='Non-Color'
    g=nt.nodes.new('ShaderNodeHueSaturation');g.inputs['Value'].default_value=1.5;g.inputs['Saturation'].default_value=.8;nt.links.new(T['diff'].outputs[0],g.inputs['Color']);nt.links.new(g.outputs[0],b.inputs['Base Color'])
    nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1.0;nt.links.new(T['nor_gl'].outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    r=nt.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value=.22;r.inputs[4].default_value=.72;nt.links.new(T['rough'].outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Roughness'])
    bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(m)
    # uma pizza de verdade no canto da mesa
    m,b,nt=mat('pizza',Roughness=.45);i=img(nt,S+'/tx/pizza.png');hs=nt.nodes.new('ShaderNodeGamma');hs.inputs[1].default_value=1.35;nt.links.new(i.outputs[0],hs.inputs[0]);nt.links.new(hs.outputs[0],b.inputs['Base Color']);bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.25;bu.inputs['Distance'].default_value=.12;nt.links.new(i.outputs[0],bu.inputs['Height']);nt.links.new(bu.outputs[0],b.inputs['Normal'])
    ce,_,_=mat('ard',Base_Color=(.02,.019,.022),Roughness=.4)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=3.05,depth=.22,location=(-4.55,-7.7,.11));d=bpy.context.object;d.data.materials.append(ce);bv=d.modifiers.new('b','BEVEL');bv.width=.06;bv.segments=4;bv.limit_method='ANGLE'
    bpy.ops.mesh.primitive_circle_add(vertices=128,radius=2.98,fill_type='NGON',location=(-4.55,-7.7,.226),rotation=(0,0,.6));f=bpy.context.object;f.data.materials.append(m);uvplano(f,5.96,5.96)
    pl,_,_=mat('plastico',Base_Color=(.010,.009,.012),Roughness=.55,Coat_Weight=.12,Coat_Roughness=.35);es,_,_=mat('fenda',Base_Color=(.001,.001,.001),Roughness=.9)
    c=placa('impressora',7.0,3.6,.55,1.9,.16,pl);c.location=(0,4.95,.97);t_=placa('tampa',6.2,2.3,.35,.16,.07,pl);t_.location=(0,5.2,1.98);f=placa('fenda',5.9,.20,.09,.12,.02,es);f.rotation_euler=(90*D,0,0);f.location=(0,3.17,1.02)
    m,b,nt=mat('simb',Base_Color=(0,0,0),Roughness=.3);i=img(nt,S+'/simbolo-transparente.png');nt.links.new(i.outputs[0],b.inputs['Emission Color']);nt.links.new(i.outputs[1],b.inputs['Alpha']);b.inputs['Emission Strength'].default_value=1.1;im=i.image;a=im.size[1]/im.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,5.2,2.075));q=bpy.context.object;q.scale=(1.35,1.35*a,1);q.data.materials.append(m)
    m,b,nt=mat('led',Base_Color=(0,0,0),Emission_Color=(1,.62,.02));R['led']=b;bpy.ops.mesh.primitive_uv_sphere_add(radius=.06,location=(3.0,3.13,1.45));bpy.context.object.data.materials.append(m)
    # papel: malha que sai da fenda, desce até a mesa e levanta a ponta
    NX,NY=12,150;me=bpy.data.meshes.new('papel');V=[(0,0,0)]*((NX+1)*(NY+1));F=[(j*(NX+1)+i,j*(NX+1)+i+1,(j+1)*(NX+1)+i+1,(j+1)*(NX+1)+i) for j in range(NY) for i in range(NX)];me.from_pydata(V,[],F);u=me.uv_layers.new()
    for l in me.loops:
        k=l.vertex_index;u.data[l.index].uv=((k%(NX+1))/NX,(k//(NX+1))/NY)
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('papel',me);bpy.context.collection.objects.link(o);m,b,nt=mat('papel',Roughness=.62);i=img(nt,S+'/tx/papel0.png');nt.links.new(i.outputs[0],b.inputs['Base Color']);b.inputs['Subsurface Weight'].default_value=0;me.materials.append(m);R['pp']=(o,NX,NY,i)
    # carimbo de mão
    g=bpy.data.objects.new('car',None);bpy.context.collection.objects.link(g);md,mb,mn=mat('cabo',Roughness=.3,Coat_Weight=.7);mi=img(mn,S+'/mad/rosewood_veneer1_diff.jpg');mt=mn.nodes.new('ShaderNodeTexCoord');mm=mn.nodes.new('ShaderNodeMapping');mm.inputs['Scale'].default_value=(.35,.35,.35);mm.inputs['Rotation'].default_value=(.5,.4,1.5);mn.links.new(mt.outputs['Object'],mm.inputs[0]);mn.links.new(mm.outputs[0],mi.inputs[0]);mi.projection='BOX';mi.extension='REPEAT';mi.projection_blend=.3;mh=mn.nodes.new('ShaderNodeHueSaturation');mh.inputs['Value'].default_value=.75;mn.links.new(mi.outputs[0],mh.inputs['Color']);mn.links.new(mh.outputs[0],mb.inputs['Base Color']);bo,_,_=mat('borracha',Base_Color=(.05,.012,.16),Roughness=.6)
    a=placa('base',3.0,1.55,.12,.34,.05,md);a.location=(0,0,.32);a2=placa('bor',2.85,1.4,.1,.14,.02,bo);a2.location=(0,0,.08)
    bpy.ops.mesh.primitive_cylinder_add(radius=.30,depth=1.5,location=(0,0,1.2),vertices=64);h=bpy.context.object;h.data.materials.append(md);bpy.ops.mesh.primitive_uv_sphere_add(radius=.52,location=(0,0,2.1),segments=48,ring_count=24);h2=bpy.context.object;h2.scale=(1,1,.85);h2.data.materials.append(md)
    for x in(h,h2):
        for p in x.data.polygons:p.use_smooth=len(p.vertices)<20
    for x in(a,a2,h,h2):x.parent=g
    R['car']=g;R['cam']=camera()
    luz('quente',(-6.5,-2.5,9),(0,0,0),5,5,(1,.91,.79),900);luz('violeta',(7,5.5,5.0),(0,1,0),1.6,7,(.42,.12,1),300);luz('violeta2',(-8,7,4),(0,3,0),1.2,6,(.42,.12,1),420);luz('topo',(1,9,6),(0,4,1),6,1,(1,.93,.86),110);return R
def forma(R,t):
    o,NX,NY,_=R['pp'];L=saiu(t);v=o.data.vertices
    for j in range(NY+1):
        m=j/NY*LP;s=max(-.4,L-m);z=.035+.98*(1-io(sg(s,.0,2.7)))+(.42*max(0,1-m/1.5)**2)*sg(L,.5,2.5)+.012*math.sin(m*2.1);y=3.2-s*.985
        for i in range(NX+1):
            x=(i/NX-.5)*AP;v[j*(NX+1)+i].co=(x,y,z+.03*(2*i/NX-1)**2)
    o.data.update()
def poe_comanda(R,t):
    i=0
    while i<len(KC)-2 and t>=KC[i+1][0]:i+=1
    a,b=KC[i],KC[i+1];u=sg(t,a[0],b[0]);e=out(u) if i==0 else io(u);tr=.05*math.sin(t*170)*math.exp(-max(0,t-22.54)*16) if t>=22.53 else 0
    mira(R['cam'],Vector([mix(p,q,e) for p,q in zip(a[1],b[1])])+Vector((tr,tr*.6,0)),mix(a[2],b[2],e),mix(a[3],b[3],e),mix(a[4],b[4],e),mix(a[5],b[5],e));R['cam'].data.dof.aperture_fstop=1.1
    d=io5(sg(t,22.18,22.54))**1.6;s=io(sg(t,22.66,23.0));g=R['car'];alvo=Vector((1.22,-4.4,.06));alto=Vector((4.6,-7.6,5.2));g.location=alto.lerp(alvo,d) if t<22.6 else alvo.lerp(Vector((5.4,-7.4,5.6)),s);g.rotation_euler=((1-d)*-.35 if t<22.6 else -.3*s,(1-d)*.3 if t<22.6 else .25*s,.1);return 22.1<t<23.05
def faz_comanda(L,out_,am,esc,borrao):
    R=monta_comanda();ajusta(am,esc,borrao);sc=bpy.context.scene;sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    for f in range(min(L)-1,max(L)+2):
        poe_comanda(R,f/30);c=R['cam'];c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f);c.data.dof.keyframe_insert('focus_distance',frame=f);[R['car'].keyframe_insert(a,frame=f) for a in('location','rotation_euler')]
    for f in L:
        o=f'{out_}/{f:04d}.png'
        if os.path.exists(o):continue
        t0=time.time();t=f/30;sc.frame_set(f);forma(R,t);v=22.1<t<23.05
        for x in R['car'].children:x.hide_render=not v
        troca(R['pp'][3],f'{S}/tx/papel{1 if t>=22.56 else 0}.png');R['led'].inputs['Emission Strength'].default_value=9 if any(a<=t<a+.24 for a,_ in PAS) else .3
        w=R['pp'][0];guarda(o,dict(L=saiu(t),papel=proj(R['cam'],[x.co for x in w.data.vertices]),car=proj(R['cam'],[R['car'].matrix_world@Vector((x,y,z)) for x in(-1.6,1.6) for y in(-.85,.85) for z in(0,2.6)]) if v else []))
        sc.render.filepath=o;bpy.ops.render.render(write_still=True);print(f,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    q,l,sai,am,esc=sys.argv[1:6];os.makedirs(sai,exist_ok=True);L=lista(l);bl=len(sys.argv)<7
    if q=='A':faz_fone(L,sai,KA,int(am),int(esc),bl)
    if q=='B':faz_fone(L,sai,KB,int(am),int(esc),bl)
    if q=='C':faz_comanda(L,sai,int(am),int(esc),bl)
