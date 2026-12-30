# galáxia larga para o final do site: laço de 8 s, só ela gira (12 graus por segundo)
import sys,os,time
from cena import *
from cena import G,estrelas,luzes,fecha,Ser
import cena,mot
D=10.;L_=8.;FP=24;OM=np.radians(12)
o=np.array(esf(66,-76,7.6));c0=Cam(o,(0,0,0),.12,1330);
# desloca o alvo para a galáxia ficar à direita
al=np.array([0,0,0.])-c0.r*1.62-c0.u*.05;c=Cam(o,al,.12,1330)
def prep():
    G['ser']=Ser(2600000,3);pal=[(['eafcff','8fe7ff','4a8cff','6a4bff','a14be0','ff8fc0'],['8fe7ff','4a8cff','6a4bff','b04be0','ff6fa8','ffd0b0']),(['fff0cf','ffbe5c','ff7a45','e0486b','a23ad0','5a7bff'],['ffbe5c','ff7a45','e0486b','a23ad0','5a7bff','58e0e6']),(['effff6','9ff5d8','38d6c8','2f9fe8','5468ff','b48bff'],['9ff5d8','38d6c8','2f9fe8','5468ff','a37bff','e2c0ff'])]
    G['pq']=[Ser(170000,20+i,nf=46,cores=pal[i]) for i in range(3)]
def q_(t):
    im=ceu(c,None,0.,0.,.95);st=np.zeros((H,W,3),'f4');Z=np.full((H,W),1e9,'f4');estrelas(c,Z,st,1.,0.);im=im+st
    P,C,w,fa=G['ser'].forma(0.,1.,OM*t);x,y,zz=c.pr(P);k=np.clip(9.0/np.maximum(zz,1.),.2,2.6)**1.7;im=im+luzes(P,C,w*k*.112,c,Z)
    for (r_,u_,z_),S,f,k_ in (((-8.6,4.6,9.),.62,.3,0),((5.6,2.9,7.),.8,.1,2),):
        q=o+c.d*(7.6+z_)+c.r*r_+c.u*u_;P,C,w,fa=G['pq'][k_].forma(0.,1.,OM*t*(1 if k_ else -1)+f*6,f*1.25);T_=np.array([[1,0,0],[0,np.cos(f),-np.sin(f)],[0,np.sin(f),np.cos(f)]]);P=(P@T_.T)*S*.55+q
        x,y,zz=c.pr(q[None]);im=im+luzes(P.astype('f4'),C,w*np.clip(9*S/np.maximum(zz,.8),.05,3)**1.7*.5,c,Z)
    return fecha(im)
if __name__=='__main__':
    prep();a=sys.argv
    if a[1]=='t':
        t0=time.time();im=q_(0.);print(im.dtype,im.shape,time.time()-t0);cv2.imwrite('t.png',im)
    else:
        os.makedirs('f',exist_ok=True)
        for i in range(int(a[1]),int(D*FP),int(a[2])):cv2.imwrite(f'f/{i:04d}.png',q_(i/FP))
