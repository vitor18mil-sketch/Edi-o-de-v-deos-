"""Câmera 3D dentro das fotos. Uso: python3 3_camera.py saida.mp4 inicio fim [amostras] | python3 3_camera.py --quadros 0,30,60"""
import numpy as np,cv2,moderngl,subprocess,sys
FPS=30;N=450;OW,OH=1080,1920;W,H=2600,1734;F=1155.;VW=H*9/16
ctx=moderngl.create_standalone_context(backend='egl')
prog=ctx.program(vertex_shader='''#version 330
in vec3 p; uniform vec3 cam; uniform vec4 view; uniform vec2 jit; uniform float x0; uniform vec2 sz; out vec2 uv; out float dd;
void main(){ float Z=1./p.z; vec3 P=vec3((p.x-1300.)/1155.*Z,(p.y-867.)/1155.*Z,Z)-cam;
 uv=vec2((p.x-x0+.5)/sz.x,(p.y+.5)/sz.y); dd=p.z;
 float n=.05,f=400.; vec2 o=vec2(1300.-view.x,867.-view.y);
 vec2 c=vec2((P.x*1155.+o.x*P.z)/(view.z*.5),(P.y*1155.+o.y*P.z)/(view.w*.5));
 gl_Position=vec4(c.x+jit.x*P.z,-(c.y+jit.y*P.z)*-1.,(f+n)/(f-n)*P.z-2.*f*n/(f-n),P.z);}''',
fragment_shader='''#version 330
in vec2 uv; in float dd; uniform sampler2D tex; uniform sampler2D agua; uniform float t; uniform float wat; uniform float forca; out vec4 o;
void main(){ vec2 q=uv; if(wat>.5){ float a=texture(agua,uv).r; float y=1./max(dd,.03); vec2 w=vec2(uv.x*1500.,uv.y*1734.);
  float s1=sin(w.y*.16*y*.45+w.x*.03+t*2.1)+.6*sin(w.x*.07-w.y*.09+t*1.6)+.5*sin(w.x*.045+w.y*.21-t*2.7);
  float s2=sin(w.x*.06+w.y*.11-t*1.8)+.5*sin(w.y*.25+t*2.4);
  q+=a*vec2(s1*1.1/1500.,s2*.9/1734.)*clamp(dd*3.2,.35,1.)*forca;}
 vec4 c=texture(tex,q); float al=texture(tex,uv).a; if(al<.02) discard; o=vec4(c.rgb*al,al);}''')
def load(n,k,passo=3):
    L=[]
    for i in range(k):
        z=np.load(f'{n}_{i}.npz');d=z['d'];x0=int(z['x0']);im=cv2.imread(f'{n}_{i}.png',-1)
        h,w=d.shape;step=passo
        yy_,xx_=np.mgrid[0:h:40,0:w:40];A_=np.c_[xx_.ravel(),yy_.ravel(),np.ones(xx_.size)];q_=np.linalg.lstsq(A_,d[::40,::40].ravel(),rcond=None)[0]
        if np.abs(A_@q_-d[::40,::40].ravel()).max()<1e-3: step=24                  # camada plana: malha grossa dá o mesmo resultado
        ys=np.r_[np.arange(0,h,step),h-1];xs=np.r_[np.arange(0,w,step),w-1];X,Y=np.meshgrid(xs,ys)
        v=np.dstack([X+x0,Y,d[Y,X]]).astype('f4');r,c=X.shape
        # só os triângulos onde a camada existe
        a=cv2.dilate(cv2.resize(im[...,3],(w,h)),np.ones((2*step+1,)*2))[Y,X]>0;I=np.arange(r*c).reshape(r,c)
        k4=a[:-1,:-1]|a[1:,:-1]|a[:-1,1:]|a[1:,1:]
        q=np.stack([I[:-1,:-1],I[1:,:-1],I[:-1,1:],I[:-1,1:],I[1:,:-1],I[1:,1:]],-1)[k4].astype('i4')
        rgba=cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA)
        t=ctx.texture(im.shape[1::-1],4,rgba.tobytes());t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.anisotropy=8;t.repeat_x=t.repeat_y=False
        vao=ctx.vertex_array(prog,[(ctx.buffer(v.tobytes()),'3f','p')],ctx.buffer(q.tobytes()))
        L.append((vao,t,x0,w,h))
    return L
CAM={'fachada':7,'sala':7,'quarto':6,'piscina':4}
SC={};AG={}
def cena(n):
    if n not in SC:
        SC[n]=load(n,CAM[n])
        if n in('fachada','piscina'):
            g=cv2.imread(n+'_agua.png',0);AG[n]=ctx.texture(g.shape[::-1],1,g.tobytes(),alignment=1);AG[n].filter=(moderngl.LINEAR,)*2
    return SC[n]
fbo=ctx.framebuffer([ctx.texture((OW,OH),4)],ctx.depth_renderbuffer((OW,OH)))
_q=ctx.program(vertex_shader='#version 330\nin vec2 p;void main(){gl_Position=vec4(p,.999999,1);}',fragment_shader='#version 330\nout vec4 o;void main(){o=vec4(0);}')
_qv=ctx.vertex_array(_q,[(ctx.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()),'2f','p')])
def dclear(): ctx.depth_func='1';_qv.render();ctx.depth_func='<='
def draw(n,cam,view,t,jit):
    cena(n);fbo.use();ctx.clear(0,0,0,1);ctx.enable(moderngl.BLEND|moderngl.DEPTH_TEST);ctx.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA);ctx.depth_func='<='
    prog['cam']=cam;prog['view']=view;prog['jit']=jit;prog['t']=t;prog['tex']=0;prog['forca']=.55 if n=='piscina' else 1.;prog['agua']=1
    if n in AG: AG[n].use(1)
    for i,(vao,tx,x0,w,h) in enumerate(SC[n]):
        fbo.depth_mask=True;dclear()                             # cada camada cobre a anterior
        ctx.depth_func='<=';tx.use(0);prog['x0']=x0;prog['sz']=(w,h);prog['wat']=1. if n in AG else 0.;vao.render()
    return np.frombuffer(fbo.read(components=3),np.uint8).reshape(OH,OW,3).astype(np.float32)
S=lambda x:np.clip(x,0,1)
def ss(a,b,x): x=S((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
C=(3.80,7.61,11.42)                            # trocas = primeira batida de cada compasso da música
T0=(0,)+C
A,B=.34,.24                                    # a passagem dura 0,58 s, em volta da batida
def plunge(t,cut): return S((t-(cut-.95))/1.2)**2.4       # mergulho no vidro
def entra(a): return 1-np.exp(-max(a,0)/.50)              # chega e freia
def fachada(t):
    u=S(t/C[0]);z=.85*(.4*u+.6*u*u*(3-2*u))+3.0*plunge(t,C[0])
    return ((1213-1300)/F*z,0.,z),1065+148*ss(0,C[0]-.4,t)
def sala(t):
    a=t-C[0]+A;p=plunge(t,C[1]);z=.34*entra(a)+.12*max(a,0)+1.7*p
    return (-.08+.03*a+(1600-1300)/F*(z-1.7*p)*.5+(1600-1300)/F*1.7*p,0.,z),1470+130*ss(C[0]+.2,C[1]-.1,t)
def quarto(t):
    a=t-C[1]+A;p=plunge(t,C[2]);z=.16*entra(a)+.06*max(a,0)+1.5*p;m=ss(C[1]-.7,C[2]+.25,t)
    return (.08-.15*m+(1130-1300)/F*1.5*p,0.,z),1600-480*m
def piscina(t):
    a=t-C[2]+A;z=.28*entra(a)+.62*ss(-.3,5.2,a)
    return (.08-.08*ss(0,3.6,a),0.,z),1490-75*ss(0,3.6,a)
VID=((1158,640,1272,1000,.146),(1462,100,1740,1090,.18),(600,470,1420,1085,.173))   # vidro por onde se passa: x0,y0,x1,y1,distância
def vidro(i,t):
    """Onde o vidro está na tela agora."""
    (tx,ty,tz),cx=SEQ[i](t);x0,y0,x1,y1,d=VID[i];Z=1/d;o=[]
    for u,v in((x0,y0),(x1,y1)):
        U=F*((u-1300)/F*Z-tx)/max(Z-tz,.3)+1300;V=F*((v-867)/F*Z-ty)/max(Z-tz,.3)+867
        o+=[(U-cx)/(VW*.985)*OW+OW/2,(V-867)/(H*.985)*OH+OH/2]
    return o
SEQ=(fachada,sala,quarto,piscina)
def grade(x,n):
    if n!='piscina': return x
    l=x.mean(-1,keepdims=True);return (l+(x-l)*.86)*np.array([1.05,1.,.94],np.float32)
def plano(i,t,j):
    cam,cx=SEQ[i](t);return grade(draw(SEQ[i].__name__,cam,(cx,867.,VW*.985,H*.985),t,j),SEQ[i].__name__)
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32)
def sub(t,j):
    i=sum(t>=x-A for x in C)
    if i==0: return plano(0,t,j)
    k=(t-(C[i-1]-A))/(A+B);b=plano(i,t,j)
    if k>=1: return b
    x0,y0,x1,y1=vidro(i-1,t);e=S((k-.18)/.82)**2.2;e2=e*e*(3-2*e)          # primeiro acende dentro do vidro, depois o vidro cresce até a tela
    f=10+.13*(x1-x0)+150*e2;x0+=(-f-x0)*e2;y0+=(-f-y0)*e2;x1+=(OW+f-x1)*e2;y1+=(OH+f-y1)*e2
    g=lambda q:(lambda v:v*v*(3-2*v))(np.clip(q/f,0,1))
    m=g(xx-x0)*g(x1-xx)*g(yy-y0)*g(y1-yy)*(lambda v:v*v*(3-2*v))(S(k/.34))
    return plano(i-1,t,j)*(1-m[...,None])+b*m[...,None]
LET=cv2.imread('letra.png',-1)
rng=np.random.default_rng(7);GR=cv2.GaussianBlur(rng.normal(0,1,(OH+64,OW+64)).astype(np.float32),(0,0),.7)*2.0
def frame(f,ns=6):
    t=f/FPS;fast=any(-.6<t-x<.4 for x in C);n=ns*3 if fast else ns;acc=0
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
