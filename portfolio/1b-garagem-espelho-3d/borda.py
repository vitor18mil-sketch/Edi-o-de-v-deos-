# tira o serrilhado da malha na borda da espuma (entre os raios e na caixa de roda) — roda depois do furo.py
import cv2,numpy as np
B=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
o=[]
for i in range(115,157):
    r0=cv2.imread(f'pos_esp/{i:04d}.jpg').astype('float32')
    viz=(range(max(112,i-1),i+2) if i<131 else range(i-1,min(134,i+1)+1)) if i<135 else range(136,143)   # mediana no tempo: sem respingo nem jato
    a=np.median([cv2.imread(f'pos_esp/{k:04d}.jpg') for k in viz],0).astype('float32')
    mov=np.abs(r0-a).max(2); mov=cv2.dilate((B(mov,1.5)>(16 if i<115 else 34)).astype('uint8'),np.ones((13,13)) if i<135 else np.ones((45,45))).astype('float32')
    if i>=131:                                     # enxágue: protege só a frente da água (área grande que mudou)
        q=(B((np.abs(r0-a).max(2)>16).astype('float32'),14)>.38).astype('uint8')
        mov=cv2.dilate(q,np.ones((61,61))).astype('float32'); a=r0.copy()
    forca=np.clip((i-114)/3,0,1)*(1-B(mov,3)); g=cv2.cvtColor(a.astype('uint8'),6)
    m=(g>104).astype('uint8')
    def grande(q,ar):
        n,l,s,_=cv2.connectedComponentsWithStats(q,connectivity=4);k=np.zeros(n,'uint8');k[1:]=s[1:,4]>ar;return k[l]
    F=grande(m,20000); E=1-grande(1-m,0)*1       # espuma grande / resto
    livre=(m>0)&(F==0)                             # respingos soltos: não mexe
    S=B(F.astype('float32'),5.5)
    novo=np.clip((S-.5)*7+.5,0,1)                  # contorno liso, com antialias
    C=lambda q:(B(a*q[...,None],7)/np.maximum(B(q,7),1e-4)[...,None])
    fo=cv2.erode(F,np.ones((5,5))).astype('float32');es=((g<80)&(F==0)).astype('float32');es=cv2.erode(es,np.ones((3,3)))
    cf,ce=C(fo),C(es)
    dif=cv2.dilate((np.abs(novo-F)>.02).astype('uint8'),np.ones((5,5))).astype('float32')
    ok=((B(fo,7)>.02)&(B(es,7)>.02)&~cv2.dilate(livre.astype('uint8'),np.ones((9,9))).astype(bool)).astype('float32')
    cont=np.clip((cf.mean(2)-ce.mean(2)-50)/40,0,1)
    w=B(dif*ok,1.2)*cont
    w*=np.clip((np.arange(g.shape[0])[:,None]-430)/60,0,1)*np.clip((1420-np.arange(g.shape[0])[:,None])/40,0,1)
    w*=forca
    if i>=135:                                     # não mexe na base da lataria (a borda ali já é lisa)
        Y,X=np.mgrid[:g.shape[0],:g.shape[1]];lim=np.where(X>780,1225,np.where(X<400,1180,1420))
        w*=B(np.clip((lim-Y)/25,0,1).astype('float32'),6)
    alvo=cf*novo[...,None]+ce*(1-novo[...,None])
    r=r0*(1-w[...,None])+alvo*w[...,None]
    cv2.imwrite(f'pos/{i:04d}.jpg',np.clip(r,0,255).astype('uint8'),[1,97])
    if i in(118,130,147,150): o+=[np.hstack([r0[640:1240,200:900],r[640:1240,200:900]])]
cv2.imwrite('q4.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
