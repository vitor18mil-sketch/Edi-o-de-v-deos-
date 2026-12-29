import bpy,math,sys,os,numpy as np,cv2
# close da botoeira: bot.py apertado(0/1/2) res amostras saida
ap,esc,am,out=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];so=sys.argv[5] if len(sys.argv)>5 else 'luz'
sys.argv=['x','nada','10','1','x']
src=open('cab.py').read().split("# cabine e vao")[0] if 0 else open('cab.py').read()
exec(src[:src.index('def cx(')].replace("modo,esc,am,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];ids=[int(i) for i in sys.argv[5:]]","")+src[src.index('def cx('):src.index("aco=mat(")])
from PIL import Image,ImageDraw,ImageFont
aco=mat('aco',(.55,.53,.51),.28,1);esc_(aco,1,1,60,14,.12,(.22,.36));bot=mat('bot',(.60,.58,.56),.2,1);esc_(bot,40,1,40,3,.10,(.16,.28));pre=mat('preto',(.02,.02,.022),.4);esc2=mat('escuro',(.085,.072,.066),.3,1);esc_(esc2,1,1,70,16,.16,(.22,.38))
cx('placa',-3,3,0,.05,-3,3.4,esc2,.0)
def disco(x,z,r,y0,y1,m,bv=.006,v=128):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=y1-y0,location=(x,(y0+y1)/2,z),rotation=(math.pi/2,0,0),vertices=v);o=bpy.context.object;o.data.materials.append(m);q=o.modifiers.new('b','BEVEL');q.width=bv;q.segments=5;q.limit_method='ANGLE'
    for p in o.data.polygons:p.use_smooth=True
    return o
def emi(n,f,cor):
    m=bpy.data.materials.new(n);m.use_nodes=True;T=m.node_tree;T.nodes.clear();e=T.nodes.new('ShaderNodeEmission');o=T.nodes.new('ShaderNodeOutputMaterial');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f;T.links.new(e.outputs[0],o.inputs[0]);return m
FN=bpy.data.fonts.load(os.path.abspath('fo/Antonio.ttf'))
def txt(t,x,z,y,tam,m):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.font=FN;c.size=tam;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.0012;o=bpy.data.objects.new('t',c);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);c.materials.append(m);return o
ROX=(.13,.012,1.)
L=[(-.21,.60,''),(.21,.60,None)]
B=[(0,.52,'',1)]+[(sx*.235,.06-j*.40,str(n),0) for j,(a,b) in enumerate(((88,56),(33,12),(7,'T'))) for sx,n in((-1,a),(1,b))]
for x,z,t,u in B:
    r=.165 if u else .135;d=.030 if (u and ap>=1) else 0
    disco(x,z,r+.030,-.012,.01,pre,.004)
    bpy.ops.mesh.primitive_torus_add(location=(x,-.012,z),rotation=(math.pi/2,0,0),major_radius=r+.012,minor_radius=.0065,major_segments=160,minor_segments=16);bpy.context.object.data.materials.append(emi('an',(5.5 if ap>=1 else 2.2),ROX) if u else emi('an2',.05,(1,.9,.8)));bpy.ops.object.shade_smooth()
    disco(x,z,r,-.052+d,.0,bot,.012)
    if t:txt(t,x,z,-.0525,.135,emi('n'+t,1.7,(1,.90,.78)))
# bilhete de papel
W2,H2=760,470;p=Image.new('RGB',(W2,H2),(244,236,214));d=ImageDraw.Draw(p);f=ImageFont.truetype('fo/PermanentMarker.ttf',128);f2=ImageFont.truetype('fo/PermanentMarker.ttf',94)
d.text((W2/2,150),'NÃO APERTE',font=f2,fill=(26,24,30),anchor='mm');d.text((W2/2,300),'o último!',font=f,fill=(26,24,30),anchor='mm');d.line((150,382,600,372),fill=(196,26,36),width=11);d.line((185,404,560,398),fill=(196,26,36),width=8)
a=np.array(p).astype('f4');rg=np.random.default_rng(3);a+=cv2.GaussianBlur(rg.normal(0,1,(H2,W2)),(0,0),1.2)[...,None]*5;Image.fromarray(np.clip(a,0,255).astype('u1')).save('note.png')
def papel(cx_,cz,w,h,rot,tex,y=-.02,curva=.05,cor=None,al=1):
    n=24;vs=[];fs=[]
    for j in range(n+1):
        for i in range(n+1):
            u,v=i/n,j/n;X=(u-.5)*w;Z=(v-.5)*h;Y=y-curva*(1-v)**2.4-.012*np.sin(u*3.1)*(1-v)*2;c,s_=math.cos(rot),math.sin(rot);vs.append((cx_+X*c-Z*s_,Y,cz+X*s_+Z*c))
    for j in range(n):
        for i in range(n):k=j*(n+1)+i;fs.append((k,k+1,k+n+2,k+n+1))
    me=bpy.data.meshes.new('p');me.from_pydata(vs,[],fs);uv=me.uv_layers.new()
    for f_ in me.polygons:
        f_.use_smooth=True
        for li in f_.loop_indices:q=me.loops[li].vertex_index;uv.data[li].uv=((q%(n+1))/n,(q//(n+1))/n)
    o=bpy.data.objects.new('p',me);s.collection.objects.link(o);m=mat('pap',cor or (1,1,1),.75);me.materials.append(m)
    if tex:t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(tex));m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    if al<1:m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=al;m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35
    return o
papel(.0,.98,.86,.532,.045,'note.png');papel(-.33,1.215,.20,.075,.62,None,-.030,.0,(.86,.80,.62),.62);papel(.36,1.235,.20,.075,-.5,None,-.030,.0,(.86,.80,.62),.62)
def area(loc,alvo,sx,sy,e,cor):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.color=cor;d.shape='RECTANGLE';d.size=sx;d.size_y=sy;o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.location=loc
    import mathutils as MU;o.rotation_euler=(MU.Vector(alvo)-MU.Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
if so=='luz':area((-1.3,-1.5,2.6),(0,0,.5),.35,2.2,62,(1,.84,.66));area((1.7,-1.0,.4),(0,0,.2),.25,2.4,16,(.62,.70,1.));area((.2,-2.6,3.0),(0,0,.6),1.4,.3,16,(1,.88,.74))
area((-.9,-3.6,-.9),(0,0,0),2.6,1.1,9,(1,.90,.80));area((1.9,-3.0,1.5),(0,0,.3),.8,2.4,26,(.80,.86,1.))
wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=.02
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);s.collection.objects.link(cam);s.camera=cam;import mathutils as MU
cam.location=(-.42,-2.35,.42);cam.rotation_euler=(MU.Vector((.0,0,.50))-cam.location).to_track_quat('-Z','Y').to_euler();c.sensor_fit='VERTICAL';c.sensor_height=24;c.lens=25;c.dof.use_dof=False
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=6;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=esc;s.view_settings.view_transform='Raw';r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
