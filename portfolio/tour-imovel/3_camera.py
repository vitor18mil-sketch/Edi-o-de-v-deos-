"""Câmera 3D dentro das fotos. Uso: python3 3_camera.py saida.mp4 inicio fim [amostras] | python3 3_camera.py --quadros 0,30,60"""
import numpy as np,cv2,moderngl,subprocess,sys
FPS=30;N=180;OW,OH=1080,1920;W,H=2600,1734;F=1155.;VW=H*9/16
ctx=moderngl.create_standalone_context(backend='egl')
prog=ctx.program(vertex_shader='''#version 330
in vec3 p; uniform vec3 cam; uniform vec4 view; uniform vec2 jit; uniform float x0; uniform vec2 sz; out vec2 uv; out float dd;
void main(){ float Z=1./p.z; vec3 P=vec3((p.x-1300.)/1155.*Z,(p.y-867.)/1155.*Z,Z)-cam;
 uv=vec2((p.x-x0+.5)/sz.x,(p.y+.5)/sz.y); dd=p.z;
 float n=.05,f=400.; vec2 o=vec2(1300.-view.x,867.-view.y);
 vec2 c=vec2((P.x*1155.+o.x*P.z)/(view.z*.5),(P.y*1155.+o.y*P.z)/(view.w*.5));
 gl_Position=vec4(c.x+jit.x*P.z,-(c.y+jit.y*P.z)*-1.,(f+n)/(f-n)*P.z-2.*f*n/(f-n),P.z);}''',
fragment_shader='''#version 330
in vec2 uv; in float dd; uniform sampler2D tex; uniform sampler2D agua; uniform float t; uniform float wat; out vec4 o;
void main(){ vec2 q=uv; if(wat>.5){ float a=texture(agua,uv).r; float y=1./max(dd,.03); vec2 w=vec2(uv.x*1500.,uv.y*1734.);
  float s1=sin(w.y*.16*y*.45+w.x*.03+t*2.1)+.6*sin(w.x*.07-w.y*.09+t*1.6)+.5*sin(w.x*.045+w.y*.21-t*2.7);
  float s2=sin(w.x*.06+w.y*.11-t*1.8)+.5*sin(w.y*.25+t*2.4);
  q+=a*vec2(s1*1.1/1500.,s2*.9/1734.)*clamp(dd*3.2,.35,1.3);}
 vec4 c=texture(tex,q); float al=texture(tex,uv).a; if(al<.02) discard; o=vec4(c.rgb*al,al);}''')
def load(n,k,step=2):
    L=[]
    for i in range(k):
        z=np.load(f'{n}_{i}.npz');d=z['d'];x0=int(z['x0']);im=cv2.imread(f'{n}_{i}.png',-1)
        h,w=d.shape;ys=np.r_[np.arange(0,h,step),h-1];xs=np.r_[np.arange(0,w,step),w-1];X,Y=np.meshgrid(xs,ys)
        v=np.dstack([X+x0,Y,d[Y,X]]).astype('f4');r,c=X.shape
        # só os triângulos onde a camada existe
        a=cv2.dilate(im[...,3],np.ones((5,5)))[Y,X]>0;I=np.arange(r*c).reshape(r,c)
        k4=a[:-1,:-1]|a[1:,:-1]|a[:-1,1:]|a[1:,1:]
        q=np.stack([I[:-1,:-1],I[1:,:-1],I[:-1,1:],I[:-1,1:],I[1:,:-1],I[1:,1:]],-1)[k4].astype('i4')
        rgba=cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA)
        t=ctx.texture((w,h),4,rgba.tobytes());t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.anisotropy=8;t.repeat_x=t.repeat_y=False
        vao=ctx.vertex_array(prog,[(ctx.buffer(v.tobytes()),'3f','p')],ctx.buffer(q.tobytes()))
        L.append((vao,t,x0,w,h))
    return L
SC={'fachada':load('fachada',6),'sala':load('sala',5)}
ag=cv2.imread('fachada_agua.png',0);ag=ctx.texture(ag.shape[::-1],1,ag.tobytes(),alignment=1);ag.filter=(moderngl.LINEAR,)*2
fbo=ctx.framebuffer([ctx.texture((OW,OH),4)],ctx.depth_renderbuffer((OW,OH)))
_q=ctx.program(vertex_shader='#version 330\nin vec2 p;void main(){gl_Position=vec4(p,.999999,1);}',fragment_shader='#version 330\nout vec4 o;void main(){o=vec4(0);}')
_qv=ctx.vertex_array(_q,[(ctx.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()),'2f','p')])
def dclear(): ctx.depth_func='1';_qv.render();ctx.depth_func='<='
def draw(n,cam,view,t,jit):
    fbo.use();ctx.clear(0,0,0,1);ctx.enable(moderngl.BLEND|moderngl.DEPTH_TEST);ctx.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA);ctx.depth_func='<='
    prog['cam']=cam;prog['view']=view;prog['jit']=jit;prog['t']=t;prog['tex']=0;prog['agua']=1;ag.use(1)
    for i,(vao,tx,x0,w,h) in enumerate(SC[n]):
        fbo.depth_mask=True;dclear()                             # cada camada cobre a anterior
        ctx.depth_func='<=';tx.use(0);prog['x0']=x0;prog['sz']=(w,h);prog['wat']=1. if n=='fachada' else 0.;vao.render()
    return np.frombuffer(fbo.read(components=3),np.uint8).reshape(OH,OW,3).astype(np.float32)
S=lambda x:np.clip(x,0,1)
def ss(a,b,x): x=S((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
CUT=2.95                                       # s: a câmera cruza o vidro
def fach(t):
    u=S(t/3.2)
    z=1.25*(.35*u+.65*u*u*(3-2*u))+3.6*S((t-2.3)/.8)**2.6     # passeio e depois o mergulho no vidro
    cx=1065+(1213-1065)*ss(0,2.7,t);tx=(1213-1300)/F*z
    return (tx,0.,z),(cx,867.,VW*.985,H*.985)
def sala(t):
    a=t-CUT+.15
    z=.62*(1-np.exp(-max(a,0)/.42))+.16*max(a,0)               # chega rápido, freia e segue devagar
    tx=-.10+.05*a+(1560-1300)/F*z*.55
    return (tx,0.,z),(1462+14*a,867.,VW*.985,H*.985)
def grade(x,n):
    if n=='sala':
        x=x/255.;l=x.mean(-1,keepdims=True);x=l+(x-l)*1.02
        x=x*np.array([1.06,1.0,.90],np.float32);x=np.clip(x,0,1);x=x**1.04
        return x*255
    return x
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32)
def sub(t,j):
    # máscara macia que nasce no vidro alto da fachada
    k=S((t-(CUT-.2))/.36);k=k*k*(3-2*k)
    a=grade(draw('fachada',*fach(t),t,j),'f') if k<1 else 0
    if k<=0: return a
    b=grade(draw('sala',*sala(t),t,j),'sala')
    if k>=1: return b
    r=np.maximum(np.abs(xx-540)/(OW*.5),np.abs(yy-900)/(OH*.52));m=np.clip((k*1.9-r)/.55,0,1)[...,None];m=m*m*(3-2*m)
    return a*(1-m)+b*m
LET=cv2.imread('letra.png',-1)
rng=np.random.default_rng(7);GR=cv2.GaussianBlur(rng.normal(0,1,(OH+64,OW+64)).astype(np.float32),(0,0),.7)*2.0
def frame(f,ns=6):
    t=f/FPS;fast=CUT-.55<t<CUT+.5;n=ns*3 if fast else ns;acc=0
    for i in range(n):
        h=((i*.754877)%1-.5,(i*.569840)%1-.5)
        acc=acc+sub(max(t+((i+.5)/n-.5)*.5/FPS,0),(h[0]*2/OW,h[1]*2/OH))
    x=acc/n
    if LET is not None: a=LET[...,3:]/255.*.8;x=x*(1-a)+LET[...,2::-1]*a
    gx,gy=(f*37)%64,(f*53)%64;x=x+GR[gy:gy+OH,gx:gx+OW,None]
    return np.clip(x,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--quadros':
        for f in map(int,sys.argv[2].split(',')): cv2.imwrite(f'q{f:03d}.png',frame(f,3)[...,::-1])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);ns=int(sys.argv[4]) if len(sys.argv)>4 else 6
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {OW}x{OH} -r {FPS} -i - -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p {sys.argv[1]}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(frame(f,ns).tobytes())
        p.stdin.close();p.wait()
