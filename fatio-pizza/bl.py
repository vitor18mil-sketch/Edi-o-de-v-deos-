import bpy,sys,json,math,numpy as np,os
from mathutils import noise,Vector
B=os.path.dirname(os.path.abspath(__file__))+'/'
def reset(w,h,spp,thr):
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
  s.render.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=3;s.cycles.use_adaptive_sampling=True
  s.render.film_transparent=True;s.render.resolution_x=w;s.render.resolution_y=h;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.compression=30
  s.view_settings.view_transform='Standard';s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=thr
  W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.9,1);W.node_tree.nodes['Background'].inputs[1].default_value=.55
  c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2.3;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o
  def area(p,e,sz,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;l.color=col;q=bpy.data.objects.new('l',l);s.collection.objects.link(q);q.location=p;q.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
  area((-2.2,2.6,3.2),128,1.6,(1,.96,.9));area((2.5,-2.2,2.6),45,2.5,(1,.9,.8));area((2.6,2.6,.9),70,1,(1,.85,.65));area((-.6,-3.6,.9),60,2.2,(1,.86,.66))
  return s,o
def cam(o,t):
  a=math.radians(t);o.location=(0,-6*math.sin(a),6*math.cos(a));o.rotation_euler=(a,0,0)
def mat(tex,rough=.42,coat=.0,alpha=False,bump=.0,gain=1.0,sat=1.0):
  m=bpy.data.materials.new(tex);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];i=n.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(B+'tex/'+tex+'.png');i.interpolation='Cubic'
  h=n.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=gain;h.inputs['Saturation'].default_value=sat;n.links.new(i.outputs[0],h.inputs['Color']);n.links.new(h.outputs[0],b.inputs['Base Color'])
  b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;b.inputs['Specular IOR Level'].default_value=.35;b.inputs['Coat Roughness'].default_value=.18
  if alpha:n.links.new(i.outputs[1],b.inputs['Alpha'])
  if bump:
    q=n.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=.02;n.links.new(i.outputs[0],q.inputs['Height']);n.links.new(q.outputs[0],b.inputs['Normal'])
  return m
def mesh(n,v,f,uv,m,par=None):
  me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();l=me.uv_layers.new()
  for p in me.polygons:
    p.use_smooth=True
    for k in p.loop_indices:l.data[k].uv=uv[me.loops[k].vertex_index]
  me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
  if par:o.parent=par
  return o
def empty(n='e'):
  e=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(e);return e
def disc(n,m,R,zf,NR=90,NA=360,rf=None,under=None,par=None,uvs=1.0):
  v=[(0,0,zf(0,0))];uv=[(.5,.5)];f=[]
  for i in range(1,NR+1):
    for j in range(NA):
      a=2*math.pi*j/NA;r=i/NR;rr=r*R*(rf(a) if rf else 1);v.append((rr*math.cos(a),rr*math.sin(a),zf(r,a)));uv.append((.5+.5*uvs*r*math.cos(a),.5+.5*uvs*r*math.sin(a)))
  for j in range(NA):f.append((0,1+j,1+(j+1)%NA))
  for i in range(NR-1):
    for j in range(NA):a=1+i*NA+j;b=1+i*NA+(j+1)%NA;f.append((a,a+NA,b+NA,b))
  if under is not None:
    base=1+(NR-1)*NA;st=len(v)
    for k,(dr,dz) in enumerate(under):
      for j in range(NA):
        a=2*math.pi*j/NA;x,y,z=v[base+j];d=dz(a) if callable(dz) else dz;v.append((x*dr,y*dr,z+d));uv.append(tuple(.5+(c-.5)*(.985-.02*k) for c in uv[base+j]))
      p=base if k==0 else st+(k-1)*NA
      for j in range(NA):q=st+k*NA;f.append((p+j,q+j,q+(j+1)%NA,p+(j+1)%NA))
  return mesh(n,v,f,uv,m,par)
def n3(x,y,z=0):return noise.noise(Vector((x,y,z)))
def photo(name,par,h=.10):
  "pizza de foto: silhueta real + borda em relevo"
  im=bpy.data.images.load(B+'tex/'+name+'.png');w,hh=im.size;px=np.array(im.pixels[:],dtype=np.float32).reshape(hh,w,4);al=px[...,3]>.5;lum=px[...,:3].mean(2)
  k=np.ones(9)/9;L=lum.copy()
  for _ in range(2):L=np.apply_along_axis(lambda r:np.convolve(r,k,'same'),0,L);L=np.apply_along_axis(lambda r:np.convolve(r,k,'same'),1,L)
  NA,NR=420,110;rad=[]
  for j in range(NA):
    a=2*math.pi*j/NA;r=np.linspace(.5,1.03,220);X=np.clip((.5+.5*r*math.cos(a))*w,0,w-1).astype(int);Y=np.clip((.5+.5*r*math.sin(a))*hh,0,hh-1).astype(int);g=np.where(al[Y,X])[0];rad.append(min(1,r[g[-1]]-.012) if len(g) else .9)
  rad=np.array(rad);rad=np.convolve(np.r_[rad[-4:],rad,rad[:4]],np.ones(5)/5,'same')[4:-4]
  v=[(0,0,.045)];uv=[(.5,.5)];f=[]
  for i in range(1,NR+1):
    r=1-(1-i/NR)**1.35
    for j in range(NA):
      a=2*math.pi*j/NA;q=r*rad[j];x,y=q*math.cos(a),q*math.sin(a);d=(1-r)
      rim=math.sqrt(max(0,1-(max(0,.075-d)/.075)**2)) if d<.075 else 0
      dip=1/(1+math.exp((d-.15)/.018));base=.05+(h-.05)*dip+.018*n3(x*5,y*5,3)*dip
      z=(base*rim if d<.075 else base)+(L[int(np.clip((.5+.5*y)*hh,0,hh-1)),int(np.clip((.5+.5*x)*w,0,w-1))]-.45)*.05*min(1,d/.05);v.append((x,y,z));uv.append((.5+.5*x,.5+.5*y))
  for j in range(NA):f.append((0,1+j,1+(j+1)%NA))
  for i in range(NR-1):
    for j in range(NA):a=1+i*NA+j;b=1+i*NA+(j+1)%NA;f.append((a,a+NA,b+NA,b))
  return mesh(name,v,f,uv,mat(name,.5,.08,bump=.25,gain=1.08,sat=1.18),par)
def layer(k,par):
  import random;R=random.Random(7)
  if k=='dough':
    m=mat('dough',.6,0,bump=.3,gain=1.12,sat=1.2)
    h=lambda r,a:(lambda d:(.05+.085*(1/(1+math.exp((d-.17)/.02))))*(math.sqrt(max(0,1-(max(0,.09-d)/.09)**2)) if d<.09 else 1)+.022*n3(math.cos(a)*r*4,math.sin(a)*r*4,1)*(1 if d>.03 else 0)+.01*n3(math.cos(a)*r*14,math.sin(a)*r*14,2)*(1 if d>.03 else 0))(1-r)
    o=disc('dough',m,1.0,h,rf=lambda a:.985+.022*n3(math.cos(a)*2,math.sin(a)*2,5),par=par)
  if k=='sauce':
    disc('sauce',mat('sauce',.25,.35,bump=.5,gain=1.0,sat=1.15),.80,lambda r,a:.02*n3(math.cos(a)*r*6,math.sin(a)*r*6,8)+.03,rf=lambda a:1+.05*n3(math.cos(a)*3,math.sin(a)*3,9),under=[(1.012,-.018),(1.0,-.05),(.9,-.05)],par=par,uvs=.95)
  if k=='cheese':
    dr=lambda a:max(0,n3(math.cos(a)*5.5,math.sin(a)*5.5,4)+.08)**1.25*.62
    disc('cheese',mat('cheese',.3,.4,bump=.35,gain=1.08,sat=1.2),.84,lambda r,a:.05+.03*n3(math.cos(a)*r*4,math.sin(a)*r*4,6)-.0*r,rf=lambda a:1+.03*n3(math.cos(a)*4,math.sin(a)*4,4),under=[(1.02,-.02),(1.025,lambda a:-.045-.45*dr(a)),(1.012,lambda a:-.06-.9*dr(a)),(.99,lambda a:-.07-dr(a)),(.965,lambda a:-.06-.8*dr(a)),(.95,-.05)],par=par,uvs=.97)
  def cup(tex,x,y,r,z,rot,tilt,cl,uvr=.86,th=.022,coat=.35,uc=(.5,.5)):
    e=empty();e.parent=par;e.location=(x,y,z);e.rotation_euler=(tilt*math.cos(rot*3),tilt*math.sin(rot*3),rot)
    o=disc('p',M[tex],r,lambda q,a:cl*q**4*(1+.35*math.sin(3*a)),NR=14,NA=56,under=[(1.03,-th*.4),(1.0,-th),(.5,-th-1.4*cl)],par=e,uvs=uvr)
    for l in o.data.uv_layers[0].data:l.uv=(l.uv[0]-.5+uc[0],l.uv[1]-.5+uc[1])
  if k=='pepp':
    M={t:mat(t,.38,.15,bump=.9,gain=1.5,sat=1.12) for t in('pp0','pp2','pp4')};P=[(0.05,.03)]+[(.36*math.cos(a),.36*math.sin(a)) for a in np.arange(5)*2*math.pi/5+.4]+[(.66*math.cos(a),.66*math.sin(a)) for a in np.arange(10)*2*math.pi/10+.1]
    U={'pp0':(.5,.53),'pp2':(.49,.42),'pp4':(.5,.47)}
    for i,(x,y) in enumerate(P):
      t=('pp0','pp2','pp4')[i%3];cup(t,x+R.uniform(-.03,.03),y+R.uniform(-.03,.03),.150+R.uniform(-.008,.01),.02+R.uniform(0,.03),R.uniform(0,6),.10,.035,uvr=.84,uc=U[t])
    ol=bpy.data.materials.new('ol');ol.use_nodes=True;b=ol.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.018,.012,.018,1);b.inputs['Roughness'].default_value=.18
    for a,r in((.75,.5),(1.9,.52),(3.3,.5),(4.4,.54),(5.6,.5),(2.7,.2)):
      bpy.ops.mesh.primitive_torus_add(major_radius=.05,minor_radius=.021,major_segments=32,minor_segments=14,location=(r*math.cos(a),r*math.sin(a),.05),rotation=(R.uniform(-.3,.3),R.uniform(-.3,.3),0));o=bpy.context.object;o.scale[2]=1.2;o.data.materials.append(ol);o.parent=par;bpy.ops.object.shade_smooth()
  if k=='basil':
    M={'tom':mat('tom',.2,.5,bump=.3,gain=1.05,sat=1.15)}
    for a,r in((.2,.52),(2.25,.5),(4.15,.52)):cup('tom',r*math.cos(a),r*math.sin(a),.165,.03,a*2,.16,.0,uvr=.9,th=.035,coat=.5)
    ml={j:mat(f'leaf{j}',.35,.25,alpha=True,bump=.4,gain=1.25,sat=1.12) for j in(1,2,3)}
    for i,(x,y,s,rot) in enumerate([(-.02,.10,.42,.3),(.14,-.05,.40,2.3),(-.16,-.08,.38,4.2),(.60,.42,.30,1.2),(-.62,.30,.32,3.1),(.12,-.64,.31,5.2),(-.30,.62,.27,.8)]):
      j=1+i%3;im=bpy.data.images[f'leaf{j}.png'];w,h=im.size;D=max(w,h);ax=math.radians({1:52,2:55,3:-12}[j]);n=16;v=[];uv=[];f=[]
      for q in range(n+1):
        for p in range(n+1):
          u,t=p/n,q/n;X,Y=(u-.5)*w/D*s,(t-.5)*h/D*s;l=X*math.cos(ax)+Y*math.sin(ax);c=-X*math.sin(ax)+Y*math.cos(ax);v.append((X,Y,.38*abs(c)-.55*l*l/s+.0));uv.append((u,t))
      for q in range(n):
        for p in range(n):a=q*(n+1)+p;f.append((a,a+1,a+n+2,a+n+1))
      o=mesh('leaf',v,f,uv,ml[j],par);o.location=(x,y,.09+.02*i%.05);o.rotation_euler=(R.uniform(-.25,.25),R.uniform(-.25,.25),rot)
if __name__=='__main__':
  job=json.loads(sys.argv[-1]);s,c=reset(job['w'],job['h'],job['spp'],job.get('thr',1));c.data.ortho_scale=job.get('scale',2.3);p=empty('root')
  (photo(job['name'],p) if job['kind']=='photo' else layer(job['name'],p))
  os.makedirs(B+job['out'],exist_ok=True);import time
  for i,t,sp in job['frames']:
    f=B+f"{job['out']}/{i:03d}.png"
    if os.path.exists(f):continue
    t0=time.time();cam(c,t);p.rotation_euler=(0,0,math.radians(sp));s.render.filepath=f;bpy.ops.render.render(write_still=True);print('T',job['name'],i,round(time.time()-t0,1),flush=True)
