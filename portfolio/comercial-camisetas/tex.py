# prepara cada camiseta: borda sem halo, tecido escuro com volume, recorte justo; grava em .npy para abrir rapido
import cv2,numpy as np,sys
def faz(k,img,alf,boost):
    C=cv2.imread(img).astype('f4');A=cv2.imread(alf,0).astype('f4')/255
    if k=='jd':   # contorno do ombro liso no encontro com a gola
        M=(A>.5).astype('u1')
        for x0,x1 in((1230,1450),(2016,2230)):
            r=M[740:960,x0:x1];p=np.argwhere(r)[:,::-1].astype('i4');q=np.zeros_like(r);cv2.fillPoly(q,[cv2.convexHull(p)],1);r[:]=np.maximum(r,q)
        r=M[840:960,1500:1960];r[:]=cv2.medianBlur(r,75)
        S=cv2.GaussianBlur(M.astype('f4'),(0,0),7);S=np.clip((S-.5)*7+.5,0,1);S=cv2.GaussianBlur(S,(0,0),1);w=np.zeros(A.shape,'f4');w[740:960,1190:1432]=1;w[740:960,2034:2270]=1;w[850:960,1500:1960]=1;w=cv2.GaussianBlur(w,(0,0),6);A=A*(1-w)+S*w
    c,_=cv2.findContours((A>.5).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);m=np.zeros(A.shape,'u1');cv2.drawContours(m,[max(c,key=cv2.contourArea)],-1,1,-1);A=np.maximum(A,cv2.erode(m,np.ones((25,25),'u1')).astype('f4'))   # sem furo por dentro
    nu=cv2.erode((A>.98).astype('u1'),np.ones((13,13),'u1')).astype('f4');s8=lambda q:cv2.resize(q,None,fx=.25,fy=.25,interpolation=3)
    b=cv2.GaussianBlur(s8(C*nu[...,None]),(0,0),5)/np.maximum(cv2.GaussianBlur(s8(nu),(0,0),5),1e-3)[...,None];b=cv2.resize(b,C.shape[1::-1]);C=np.where(nu[...,None]>0,C,np.where(A[...,None]>0,b,b))
    if k=='jd':
        L=C.mean(2);p=np.clip((95-L)/30,0,1)[...,None];d=cv2.GaussianBlur(L*p[...,0],(0,0),5)/np.maximum(cv2.GaussianBlur(p[...,0],(0,0),5),.05);dt=np.clip(cv2.GaussianBlur(L,(0,0),1.3)-d,-14,7);sm=np.ones(L.shape,'f4');sm[1100:1205,1625:1880]=0;dt*=cv2.GaussianBlur(sm,(0,0),8)*cv2.GaussianBlur(cv2.erode((A>.98).astype('u1'),np.ones((15,15),'u1')).astype('f4'),(0,0),4)*cv2.GaussianBlur(cv2.erode((p[...,0]>.99).astype('u1'),np.ones((9,9),'u1')).astype('f4'),(0,0),3);tr=np.random.RandomState(7).normal(0,1,L.shape).astype('f4');tr=cv2.GaussianBlur(tr,(0,0),sigmaX=1.1,sigmaY=2.2);tr/=tr.std();C=C*(1-p)+(27+(d-27)*1.35+dt*1.9+tr*1.2)[...,None]*np.float32([1,.985,1])*p
        for x,y,w,h in((620,380,60,40),(520,372,60,40),(935,110,40,30)):   # restos claros perto da gola
            X,Y=300*4+x,190*4+y;r=C[Y-h:Y+h,X-w:X+w];m=cv2.GaussianBlur(np.pad(np.ones((2*h-24,2*w-24),'f4'),12),(0,0),5)[...,None];C[Y-h:Y+h,X-w:X+w]=r*(1-m)+np.minimum(r,cv2.medianBlur(r.clip(0,255).astype('u1'),41).astype('f4')+3)*m
    else:
        if k=='hb':   # resto da etiqueta dentro da gola: cor interpolada linha a linha
            a,b=404*4,460*4
            for y in range(int(264.5*4),int(275.5*4)):
                w=np.linspace(0,1,b-a)[:,None];la,lb=C[y-3:y+4,a-14:a].mean((0,1)),C[y-3:y+4,b:b+14].mean((0,1));lim=float(np.clip((275.2*4-y)/6,0,1));m=np.minimum(np.clip(np.arange(b-a)/14,0,1),np.clip((b-a-1-np.arange(b-a))/14,0,1))[:,None]*lim;alvo=np.minimum(la*(1-w)+lb*w,C[y,a:b]+4);C[y,a:b]=C[y,a:b]*(1-m)+alvo*m
        # sombras do tecido um pouco mais marcadas, sem mudar a cor
        L=C.mean(2);lo=cv2.GaussianBlur(cv2.resize(L*nu,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),45)/np.maximum(cv2.GaussianBlur(cv2.resize(nu,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),45),1e-3);mi=cv2.GaussianBlur(cv2.resize(C.mean(2),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),2.5);g=np.clip(1+boost*(mi/np.maximum(lo,1)-1),.6,1.5);est=np.clip(np.abs(mi-lo)/np.maximum(lo,1)-.35,0,.3)/.3;L8=cv2.resize(C.mean(2),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);pr=(np.abs(L8-cv2.medianBlur(L8.clip(0,255).astype('u1'),41))>14).astype('f4');pr[:60]=0;est=np.maximum(est,np.clip(cv2.GaussianBlur(cv2.dilate(pr,np.ones((19,19))),(0,0),5)*1.3,0,1));g=g*(1-est)+est;C*=cv2.resize(g,C.shape[1::-1],interpolation=1)[...,None]
    if k=='di':   # tom igual no tecido todo, sem mancha arroxeada
        Y=C.mean(2,keepdims=True);R=C/np.maximum(Y,1);q=cv2.resize(R,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);n8=cv2.resize(nu,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);md=np.median(q[n8>.99],0);dist=np.abs(R-md).max(2);w=np.clip((.12-cv2.GaussianBlur(cv2.dilate(dist*nu,np.ones((9,9))),(0,0),3))/.05,0,1)[...,None];C=C*(1-w)+Y*(md*.85+R*.15)*w
    ys,xs=np.where(A>.02);x0,x1,y0,y1=xs.min()-8,xs.max()+9,ys.min()-8,ys.max()+9
    o=np.dstack([C,A*255])[y0:y1,x0:x1].clip(0,255).astype('u1');np.save('t_'+k+'.npy',o);np.save('t2_'+k+'.npy',cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));np.save('t4_'+k+'.npy',cv2.resize(o,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA));print(k,o.shape)
for k in sys.argv[1:]:faz(k,'base.png' if k=='jd' else k+'_l.png','alfa.png' if k=='jd' else k+'_a.png',.5 if k in('hb','ad') else .35)
