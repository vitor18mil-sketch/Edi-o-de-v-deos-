# pastilha gasta e nova na bancada: close macro com foco raso (fundo transparente: atrás entra filmagem de oficina)
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/699197924864/scratchpad/po')
from freio import *
from mathutils import Matrix
def tex(n,pasta,esc=1.,ro=1.,bump=.5,met=0,cor=(1,1,1)):
    m=mat(n,(.5,.5,.5),met,.5);t,N,L,b=nos(m);g=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,)*3;L.new(g.outputs['Object'],mp.inputs[0])
    def im(s,nc):
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(MT+f'{pasta}_{s}.jpg');i.projection='BOX';i.projection_blend=.2;L.new(mp.outputs[0],i.inputs[0])
        if nc:i.image.colorspace_settings.name='Non-Color'
        return i
    d=im('Diffuse',0);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*cor,1);L.new(d.outputs[0],x.inputs[6]);L.new(x.outputs[2],b.inputs['Base Color'])
    r=im('Rough',1);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=ro;L.new(r.outputs[0],k.inputs[0]);L.new(k.outputs[0],b.inputs['Roughness'])
    h=im('Displacement',1);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.03;L.new(h.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
AM=radians((A0+A1)/2);EX=V((cos(AM),0,sin(AM)));YY=V((0,1,0));TT=EX.cross(YY)
def poe_pad(g,pe,x,y,yaw,dx=0):
    """pe: em pé (comprimento = altura); deitada: chapa embaixo e massa para cima"""
    S=Matrix((EX,YY,TT)).transposed()
    if pe:D_=Matrix((V((0,-1,0)),V((1,0,0)),V((0,0,1)))).transposed()   # raio->-y, espessura->x
    else:D_=Matrix((V((0,1,0)),V((0,0,1)),V((1,0,0)))).transposed()
    if S.determinant()*D_.determinant()<0:D_=Matrix((D_.col[0],D_.col[1],-D_.col[2])).transposed()
    R3=Matrix.Rotation(radians(yaw),3,'Z')@D_@S.inverted();M=R3.to_4x4();g.matrix_world=Matrix.Translation(-(R3@(EX*1.6)))@M;bpy.context.view_layer.update()
    z=min((o.matrix_world@v.co).z for o in g.children for v in o.data.vertices);g.matrix_world=Matrix.Translation((x,y,-z))@g.matrix_world
def caixa(m):# caixa de papelão baixa, aberta
    obs=[]
    def pl(a,b):
        bpy.ops.mesh.primitive_cube_add(size=1,location=[(p+q)/2 for p,q in zip(a,b)]);o=bpy.context.object;o.scale=[q-p for p,q in zip(a,b)];bpy.ops.object.transform_apply(scale=True);o.data.materials.append(m);chanfro(o,.008,2);obs.append(o)
    w,d,h,e=1.25,.72,.42,.035
    pl((-w,-d,0),(w,d,e));pl((-w,-d,0),(w,-d+e,h));pl((-w,d-e,0),(w,d,h));pl((-w,-d,0),(-w+e,d,h));pl((w-e,-d,0),(w,d,h));return obs
def cena(q):
    bpy.ops.wm.read_factory_settings(use_empty=True);M={}
    M['chapa']=fundido('chapa',(.03,.031,.036),.3,.34,60,.12);M['massa']=atrito('massa',(.30,.29,.28));M['massa_velha']=atrito('massa_velha',(.075,.060,.050),True);M['aco_velho']=gasto('aco_velho',(.22,.21,.20),(.30,.105,.035),.9,.62);M['branco']=mat('branco',(.86,.85,.82),0,.35)
    ban=tex('ban','metal_plate',.33,.85,.7,.75,(.55,.56,.60));bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0));p=bpy.context.object;p.scale=(16,15,1);bpy.ops.object.transform_apply(scale=True);p.data.materials.append(ban)
    c=estudio(forca=.16);s=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o)
    luz('chave',(-3.2,-1.2,3.6),(0,0,.5),(1.6,1.6),(1,.95,.88),230);luz('rec',(2.6,2.8,2.0),(0,0,.6),(.5,3.0),(.62,.78,1),300);luz('lar',(-3.,2.6,1.0),(0,0,.5),(.6,2.2),(1,.36,.10),170);luz('fre',(.6,-4.5,1.2),(0,0,.6),(2.5,1.2),(1,1,1),70);bpy.context.scene.view_settings.exposure=.3
    if q=='p1':g=grupo('v',pastilha(M,True));poe_pad(g,False,0,0,24)
    if q=='p2':g=grupo('v',pastilha(M,True));poe_pad(g,True,-.40,0,-14);g=grupo('n',pastilha(M));poe_pad(g,True,.24,0,-14)
    if q=='p3':
        k=tex('kraft','fabric_leather_02',.8,1.,.05,0,(.0,.0,.0));t,N,L,b=nos(k)
        for l in list(b.inputs['Base Color'].links):L.remove(l)
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=30;n.inputs['Detail'].default_value=8;r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.30,.175,.085,1);r.color_ramp.elements[1].color=(.46,.29,.155,1);L.new(n.outputs['Fac'],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
        cx=caixa(k);g=grupo('v',pastilha(M,True));poe_pad(g,False,0,.0,8);g.location.z+=.06;g.rotation_euler;tx=texto3d('PEÇA SUBSTITUÍDA',.19,mat('tinta',(.03,.03,.035),0,.6),.001);tx.rotation_euler=(pi/2,0,0);tx.location=(0,-.722,.21)
    return c
def camera(c,q,u):
    e=u*u*(3-2*u)*.35+u*.65
    if q=='p1':a=radians(lerp(-112,-78,e));r=lerp(3.3,2.5,e);al=(lerp(-.25,.1,e),-.05,.12);p=(r*cos(a),r*sin(a),lerp(1.35,.8,e));le,fs,fo=84,4.5,(lerp(-.25,.1,e),-.38,.14)
    if q=='p2':a=radians(lerp(-97,-84,e));r=lerp(4.6,3.9,e);al=(.02,0,.70);p=(r*cos(a),r*sin(a),lerp(1.15,1.0,e));le,fs,fo=62,6.,(0,-.3,.8)
    if q=='p3':a=radians(lerp(-104,-88,e));r=lerp(3.9,3.3,e);al=(0,0,.16);p=(r*cos(a),r*sin(a),lerp(2.9,2.5,e));le,fs,fo=50,3.2,(0,-.4,.2)
    mira(c,p,al,le);d=c.data;d.dof.use_dof=True;d.dof.aperture_fstop=fs*.1;d.dof.focus_distance=max(.1,(V(fo)-V(p)).dot((V(al)-V(p)).normalized()))
if __name__=='__main__':
    q,out,W_,am,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);fs=[int(x) for x in sys.argv[6:]] or range(n);os.makedirs(out,exist_ok=True)
    c=cena(q);s=bpy.context.scene;s.render.resolution_x,s.render.resolution_y=W_,W_*16//9;s.cycles.samples=am;s.render.image_settings.color_mode='RGBA';s.render.image_settings.compression=20;import time,json
    for f in fs:
        if os.path.exists(f'{out}/{f:04d}.png'):continue
        t=time.time();camera(c,q,f/max(1,n-1))
        if q=='p2' and f in(0,n-1) or len(sys.argv)>6:
            from bpy_extras.object_utils import world_to_camera_view as wv
        s.render.filepath=f'{out}/{f:04d}.png';bpy.ops.render.render(write_still=True);print(q,f,round(time.time()-t,1),flush=True)
