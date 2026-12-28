import cv2,numpy as np,sys
a,b=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1)
# posicao da xicara: acha pela cor (claro e pouco saturado) acima do pires
for i in range(a,b):
    s=cv2.resize(cv2.imread(f'fr/{i}.png'),(360,640),interpolation=3);h=cv2.cvtColor(s,cv2.COLOR_BGR2HSV).astype('f4');v=h[...,2];sa=h[...,1]
    m=np.full(s.shape[:2],2,'u1');cl=(v>150)&(sa<38);m[cl]=3;m[(v<70)]=0
    # blusa branca desfocada no canto de cima a direita: nao e louca
    yy,xx=np.mgrid[0:640,0:360];blu=(yy<300)&(xx>270+(yy-0)*-.17)&(yy<250);
    if i>=226:m[blu]=0
    m[(yy>525)]=0
    n=cv2.erode((cl&~(blu&(i>=226))).astype('u1'),np.ones((7,7)));m[n>0]=1
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK);r=((m==1)|(m==3)).astype('u1')
    k,l,st,_=cv2.connectedComponentsWithStats(r);o=np.zeros_like(r)
    for j in range(1,k):
        if st[j,4]>1500:o[l==j]=1
    o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(25,25)))
    # mao: tom de pele perto da xicara, a esquerda
    b_,g_,r_=[s[...,q].astype('f4') for q in range(3)];p=((r_-g_>14)&(r_-g_<75)&(r_>95)&(xx<250)).astype('u1')*(1-o)
    cv2.imwrite(f'fr/m{i}.png',np.dstack([o*255,p*255,o*0]))
