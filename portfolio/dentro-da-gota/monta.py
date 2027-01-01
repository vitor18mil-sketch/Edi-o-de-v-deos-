# monta.py pasta_carro pasta_sala saida.mp4 : junta o mergulho (a lente da gota abre a sala), brilho, logo e musica
import cv2,numpy as np,sys,subprocess as sp,os
A,B,OUT=sys.argv[1:4];FPS=30;NF=150;T1=2.71
h,w=cv2.imread(f'{B}/0100.png').shape[:2];w-=w%2;h-=h%2;k=w/1080;Y,X=np.mgrid[:h,:w].astype(np.float32);cx,cy=w/2,h*.497
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def le(d,f):return cv2.imread(f'{d}/{f:04d}.png')[:h,:w].astype(np.float32)/255
def pega(im,dx,dy):return cv2.remap(im,(X+dx).astype(np.float32),(Y+dy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def lente(im,am,ond,t):        # a sala vista atraves da agua: entorta nas bordas e cada cor um pouco diferente
    u,v=(X-cx)/h,(Y-cy)/h;r=np.hypot(u,v)+1e-6;q=r**2*am*1.9;an=np.arctan2(v,u);o=ond*.030*np.sin(r*34-t*26)
    out=np.zeros_like(im)
    for c,e in((0,1.10),(1,1.),(2,.90)):d=(q*e*r+o*e)*h;out[...,c]=pega(im,u/r*d,v/r*d)[...,c]
    return out
def brilho(x,ex=0.):
    x=np.clip(x,0,1)
    l=x.max(2,keepdims=True);br=(x**1.25)*np.clip((l-.72)/.28,0,1)**1.5;g=0;p=cv2.resize(br,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    for s_,f in((5,.50),(18,.36),(60,.30),(150,.20)):g=g+f*(1+ex)*cv2.GaussianBlur(p,(0,0),max(.6,s_*k/2))
    g=g+cv2.GaussianBlur(p,(0,0),sigmaX=35*k,sigmaY=max(.5,.7*k))*.28;g=cv2.resize(g,(w,h));return 1-(1-np.clip(x,0,1))*(1-np.clip(g,0,1))
vg=(1-.34*np.clip(np.hypot((X-w/2)/w,(Y-h*.48)/h*1.1)-.30,0,1)**1.3*2)[...,None];rn=np.random.default_rng(1)
lg=cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/simbolo-transparente.png',-1)
mus='../mus/m.wav'
ff=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-ss','0.19','-i',mus,'-t','5','-af','afade=t=out:st=4.75:d=0.25,volume=2.5dB','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','15','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',OUT],stdin=sp.PIPE)
for f in range(NF):
    t=f/FPS;T0=2.12
    if t<T0:x=le(A,f)
    else:
        b=le(B,f);am=1-ss(T0,T1+.42,t);im=lente(b,am*1.05,.55*am,t)
        if f<84:
            a=le(A,f);ro=.05+1.15*((t-T0)/(T1-.06-T0))**2.2;an=np.arctan2(Y-cy,X-cx);r=np.hypot(X-cx,(Y-cy)*.80)/h;r=r+.007*np.sin(an*3+t*9)+.004*np.sin(an*7-t*13)
            m=np.clip((ro-r)/.030+.5,0,1)[...,None];anel=np.exp(-((r-ro)/.020)**2)[...,None]
            d=np.exp(-((r-ro)/.05)**2)*.05*h;a=pega(a,(X-cx)/h/(r+.05)*-d,(Y-cy)/h/(r+.05)*-d);x=a*(1-m)+im*m+anel*np.array([1.,.93,.80])*.20*(1-.5*m)
        else:x=im
        u=t-T1                            # onda que passa pela imagem na chegada
        if 0<=u<.75:
            r=np.hypot(X-cx,Y-cy)/h;R=.02+1.15*(1-(1-u/.75)**2);o=np.exp(-((r-R)/.045)**2)*np.sin((r-R)*60)*.022*(1-u/.75)*h;x=pega(x,(X-cx)/h/(r+1e-3)*o,(Y-cy)/h/(r+1e-3)*o)
    fl=np.exp(-max(0,t-T1)/.12)*(t>=T1-.01);x=brilho(x,fl*.8+.15*(t<.2));x=x*(1+.10*fl)*vg+rn.normal(0,.010,(h,w,1))
    ff.stdin.write(np.clip(x*255,0,255).astype(np.uint8).tobytes())
ff.stdin.close();ff.wait()
