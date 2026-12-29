import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,math
from cores import T,lin
i=int(sys.argv[1]);duas=len(sys.argv)>2;n,A,B,CC=T[i]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;c=S.collection
def mat(h,r=.45,m=0,em=0,cc=0):
    M=bpy.data.materials.new('m');M.use_nodes=True;p=M.node_tree.nodes['Principled BSDF'];k=(*lin(h),1);p.inputs['Base Color'].default_value=k;p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m;p.inputs['Coat Weight'].default_value=cc
    if em:p.inputs['Emission Color'].default_value=k;p.inputs['Emission Strength'].default_value=em
    return M
def ob(me,M,loc=(0,0,0),bev=0,sm=True):
    o=bpy.data.objects.new('o',me);c.objects.link(o);o.location=loc;me.materials.append(M)
    if sm:me.shade_smooth()
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=6;b.limit_method='ANGLE'
    return o
import bmesh
def prism(pts,d):
    me=bpy.data.meshes.new('p');bm=bmesh.new();f=[bm.verts.new((x,-d/2,z)) for x,z in pts];k=[bm.verts.new((x,d/2,z)) for x,z in pts]
    bm.faces.new(f);bm.faces.new(k[::-1])
    for a in range(len(f)):b=(a+1)%len(f);bm.faces.new((f[b],f[a],k[a],k[b]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);me.set_sharp_from_angle(angle=.6);return me
def esf(r):
    me=bpy.data.meshes.new('e');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=32,radius=r);bm.to_mesh(me);return me
# ciclorama na cor dominante
pr=[(-6,0)]+[(2.2+1.6*math.sin(t),1.6-1.6*math.cos(t)) for t in [j*math.pi/32 for j in range(17)]]+[(3.8,12)]
me=bpy.data.meshes.new('c');v=[(x,y,z) for y,z in pr for x in(-14,14)];me.from_pydata(v,[],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(len(pr)-1)]);ob(me,mat(A,.55))
# escada de arcos na cor de apoio
def arco(R,r,h):
    N=48;o=[(R,0)]+[(R*math.cos(t),h+R*math.sin(t)) for t in [math.pi*j/N for j in range(N+1)]]+[(-R,0),(-r,0)]
    return o+[(-r*math.cos(t),h+r*math.sin(t)) for t in [math.pi*j/N for j in range(N+1)]]+[(r,0)]
mb=mat(B,.32,cc=.4)
for k,(R,y) in enumerate(((1.5,1.0),(1.17,.45),(.84,-.1))):ob(prism(arco(R,R-.27,.95),.5),mb,(0,y,0),.05)
# bola no acento: e a luz
esc=duas
ma=mat(B if duas else CC,.35,em=0 if duas else (.55 if sum(lin(A))<.6 else .22))
ob(esf(.4),ma,(0,-.25,.4))
if not duas:
    for loc,e in(((0,.75,1.15),55),((0,-1.3,.12),3)):
        l=bpy.data.lights.new('p','POINT');l.color=lin(CC);l.energy=e;l.shadow_soft_size=.35;q=bpy.data.objects.new('p',l);q.location=loc;c.objects.link(q)
esc=sum(lin(A))<.6
def area(loc,rot,e,s):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;q=bpy.data.objects.new('a',l);q.location=loc;q.rotation_euler=rot;c.objects.link(q)
area((-4,-3.5,5.5),(math.radians(48),0,math.radians(-48)),330 if not esc else 420,2.2);area((4.5,-1,4),(math.radians(55),0,math.radians(75)),60 if not esc else 130,3)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1) if not esc else (*[.3+x for x in lin(A)],1);W.node_tree.nodes['Background'].inputs[1].default_value=.42 if not esc else .35
cd=bpy.data.cameras.new('c');cd.lens=62;cm=bpy.data.objects.new('c',cd);cm.location=(0,-9.2,1.75);cm.rotation_euler=(math.radians(87.5),0,0);cd.shift_y=.09;c.objects.link(cm);S.camera=cm
S.render.engine='CYCLES';S.cycles.samples=90;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=2
S.render.resolution_x=540;S.render.resolution_y=560;S.view_settings.view_transform='Khronos PBR Neutral';S.view_settings.exposure=(-.15 if esc else .12)
S.render.filepath=f'{H}/r{i}{"d" if duas else ""}.png';bpy.ops.render.render(write_still=True)
