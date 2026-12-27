# prova de direcao de arte: prova.py saida escala amostras direcao(A|B|C) quadro(heroi|lado)
import bpy,math,sys,os,mathutils as M
A_='/tmp/claude-0/s/699197924864/scratchpad/bm/';sys.path.insert(0,A_);import fone2;from fone2 import *
out,esc,am,DI,QD=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]
s=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
P=dict(
A=dict(fundo=(.010,.007,.017),brilho=(.10,.045,.23),corpo=(.040,.036,.046),cm=.9,cr=.38,couro=(.016,.013,.020),metal=(.80,.66,.50),texto=(.90,.86,.80),fonte='instrument-serif-400-normal',rim=(.62,.46,1.),rim2=(1,.90,.78),e=1.,mundo=.012),
B=dict(fundo=(.47,.40,.32),brilho=(.70,.62,.52),corpo=(.66,.59,.50),cm=0.,cr=.42,couro=(.30,.135,.060),metal=(.88,.78,.64),texto=(.055,.032,.022),fonte='inter-tight-300-normal',rim=(1,.95,.88),rim2=(1,.97,.93),e=.80,mundo=.32),
C=dict(fundo=(.060,.0045,.010),brilho=(.26,.018,.034),corpo=(.105,.008,.016),cm=0.,cr=.34,couro=(.070,.006,.011),metal=(.90,.60,.40),texto=(.92,.80,.66),fonte='instrument-serif-400-italic',rim=(1,.72,.52),rim2=(1,.90,.80),e=1.,mundo=.03))[DI]
F,LD,AR=fone(P['corpo'],P['couro'])
def bs(n):return bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs
b=bs('corpo');b['Metallic'].default_value=P['cm'];b['Roughness'].default_value=P['cr'];b['Coat Weight'].default_value=.0 if P['cm'] else .25
for n in('aluminio','escovado'):b=bs(n);b['Base Color'].default_value=(*P['metal'],1);b['Metallic'].default_value=1;b['Roughness'].default_value=.17 if n=='aluminio' else .30
T=bpy.data.materials['escovado'].node_tree;t=T.nodes.new('ShaderNodeTangent');t.direction_type='RADIAL';t.axis='X';T.links.new(t.outputs[0],T.nodes['Principled BSDF'].inputs['Tangent']);bs('escovado')['Anisotropic'].default_value=.85
for n in T.nodes:
    if n.type=='BUMP':n.inputs['Strength'].default_value=.10
b=bs('couro');b['Roughness'].default_value=.46;b['Coat Weight'].default_value=.10;b['Sheen Weight'].default_value=.05
for n in bpy.data.materials['couro'].node_tree.nodes:
    if n.type=='TEX_VORONOI':n.inputs['Scale'].default_value=150
    if n.type=='BUMP':n.inputs['Strength'].default_value=.16
bs('cone')['Base Color'].default_value=(.014,.012,.014,1);bs('placa')['Base Color'].default_value=(.010,.009,.011,1)
def area(loc,alvo,tam,e,cor=(1,1,1),ty=None):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.color=cor;d.size=tam
    if ty:d.shape='RECTANGLE';d.size_y=ty
    o=bpy.data.objects.new('l',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
# fundo: parede lisa com um halo suave (cor por distancia), sem textura de brinquedo
bpy.ops.mesh.primitive_plane_add(size=1);PA=bpy.context.object;PA.scale=(40,40,1);PA.location=(0,4.,0);PA.rotation_euler=(math.pi/2,0,0)
pm=mat('parede',P['fundo'],.7);PA.data.materials.append(pm);T=pm.node_tree;ge=T.nodes.new('ShaderNodeNewGeometry');vs=T.nodes.new('ShaderNodeVectorMath');vs.operation='DISTANCE';vs.inputs[1].default_value=(0,4,.15);T.links.new(ge.outputs['Position'],vs.inputs[0]);mr=T.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHERSTEP';T.links.new(vs.outputs['Value'],mr.inputs['Value']);mr.inputs['From Min'].default_value=0;mr.inputs['From Max'].default_value=4.2;mr.inputs['To Min'].default_value=1;mr.inputs['To Max'].default_value=0;mc=T.nodes.new('ShaderNodeMix');mc.data_type='RGBA';T.links.new(mr.outputs[0],mc.inputs['Factor']);mc.inputs[6].default_value=(*P['fundo'],1);mc.inputs[7].default_value=(*P['brilho'],1);em=T.nodes['Principled BSDF'].inputs;T.links.new(mc.outputs[2],em['Base Color']);T.links.new(mc.outputs[2],em['Emission Color']);em['Emission Strength'].default_value=.55 if DI!='B' else .32
e=P['e']
area((-3.4,.9,.6),(0,0,.1),.5,360*e,P['rim'],5.);area((3.3,1.2,.4),(0,0,.0),.4,300*e,P['rim2'],5.)
area((0,.4,4.2),(0,0,0),2.4,190*e,P['rim2'],1.1);area((-2.6,-5.2,1.8),(0,0,-.1),1.0,150*e,(1,.96,.92),4.);area((3.6,-3.8,-.4),(0,0,-.3),.5,70*e,P['rim'],3.5)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.97,.94,1);w.node_tree.nodes['Background'].inputs[1].default_value=P['mundo']
tm=bpy.data.materials.new('texto');tm.use_nodes=True;q=tm.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(*P['texto'],1);q['Roughness'].default_value=.6
if DI!='B':q['Emission Color'].default_value=(*P['texto'],1);q['Emission Strength'].default_value=.62
def letra(tx,tam,x,z,y,al='CENTER',fonte=None,esp=1.):
    c=bpy.data.curves.new('t','FONT');c.body=tx;c.font=bpy.data.fonts.load(A_+'fo/'+(fonte or P['fonte'])+'.ttf');c.size=tam;c.align_x=al;c.space_character=esp;c.resolution_u=32;c.materials.append(tm);o=bpy.data.objects.new('t',c);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);return o
cd=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',cd);s.collection.objects.link(C);s.camera=C;cd.sensor_fit='VERTICAL';cd.sensor_height=24
RX=lambda g:M.Matrix.Rotation(math.radians(g),3,'X');RZ=lambda g:M.Matrix.Rotation(math.radians(g),3,'Z');RY=lambda g:M.Matrix.Rotation(math.radians(g),3,'Y')
SM=0. if P['fonte'][:5]=='inter' else 1.
if QD=='heroi':
    cd.lens=60;C.location=(0,-14.5,.2);C.rotation_euler=(V((0,0,.02))-C.location).to_track_quat('-Z','Y').to_euler()
    F.rotation_euler=(RX(3)@RZ(-34)@RY(-3)).to_euler();F.location=(0,0,-.62);F.scale=(1.12,)*3
    letra('Agora é',.42 if SM else .34,0,2.02,1.2);letra('música.',1.52 if SM else 1.20,0,1.02,1.2,esp=.97 if SM else .95)
else:
    cd.lens=70;C.location=(.0,-9.,.1);C.rotation_euler=(V((0,0,.0))-C.location).to_track_quat('-Z','Y').to_euler()
    for (g,pe),sg in zip(LD,(1,-1)):
        g.rotation_euler=(0,0,math.radians(sg*68));g.location=(sg*.85,0,-.52)
    F.location=(.62,0,.62);F.scale=(1.05,)*3
    letra('Rock',1.02 if SM else .84,0,-1.32,.9)
r=s.render;r.engine='CYCLES';s.cycles.samples=am;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=esc;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';r.image_settings.color_depth='8'
os.makedirs(A_+out,exist_ok=True);r.filepath=f'{A_}{out}/{DI}_{QD}.png';bpy.ops.render.render(write_still=True)
