import cv2,numpy as np,glob,os
from scipy import ndimage as nd
P=np.array([255,54,122],float) # bgr roxo
def recolor(o,lim,tol=0):
    b=o[:,:,:3].astype(float);y=np.minimum(b[:,:,2],b[:,:,1])-b[:,:,0]
    hsv=cv2.cvtColor(o[:,:,:3],cv2.COLOR_BGR2HSV);m=(hsv[:,:,0]>19)&(hsv[:,:,0]<42)&(hsv[:,:,1]>95)&(hsv[:,:,2]>70)&(o[:,:,3]>128)
    m[int(lim*len(m)):]=0;l,n=nd.label(m);sz=nd.sum(m,l,range(1,n+1));keep=np.isin(l,[i+1 for i,s in enumerate(sz) if s>len(m)*len(m[0])*.0006])
    r=cv2.dilate(keep.astype(np.uint8),np.ones((9,9)))>0
    if keep.sum()==0:return o,None
    ref=np.percentile(y[keep],60);t=np.clip(y/ref,0,1.0)*r;v=np.clip(b[:,:,2]/np.percentile(b[:,:,2][keep],60),.75,1.12)
    # tira o amarelo e soma o roxo na mesma proporção
    base=b.copy();g=b[:,:,0];dark=np.stack([np.minimum(g,45)]*3,2);nb=dark*(1-t[:,:,None])+P*t[:,:,None]*np.where(t>.6,v,1)[:,:,None]
    b[r&(y>14)]=nb[r&(y>14)];o=o.copy();o[:,:,:3]=np.clip(b,0,255);ys,xs=np.where(keep);return o,(xs.min(),ys.min(),xs.max(),ys.max())
if __name__=='__main__':
    for f in sorted(glob.glob('art/*-u.png')):
        n=os.path.basename(f)[:-6];im=cv2.imread(f);h,w=im.shape[:2];bg=np.median(np.concatenate([im[:20].reshape(-1,3),im[:200,-20:].reshape(-1,3)]),0)
        d=np.abs(im.astype(float)-bg).max(2);sat=im.max(2).astype(int)-im.min(2);c=((d<13)|(im.mean(2)>bg.mean()-4))&(sat<16);l,k=nd.label(c);sz=np.bincount(l.ravel());bd=set(np.unique(np.concatenate([l[0],l[:,0],l[:,-1],l[-1]])))
        B=np.isin(l,[i for i in range(1,k+1) if (i in bd and sz[i]>300) or sz[i]>1500 and n not in('happy','wow','wink')])
        band=cv2.dilate(B.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))>0;lum=im.mean(2);a=np.where(B,0,1.);dk=np.clip((bg.mean()-8-lum)/(bg.mean()-70),0,1);a=np.where(band&~B,dk,a)
        col=np.where((a>.02)[:,:,None],(im-(1-a[:,:,None])*bg)/np.maximum(a,.02)[:,:,None],0);o=np.dstack([np.clip(col,0,255),a*255]).astype(np.uint8)
        # só o maior corpo
        l,k=nd.label(o[:,:,3]>60);sz=np.bincount(l.ravel());sz[0]=0;big=cv2.dilate((l==sz.argmax()).astype(np.uint8),np.ones((7,7)))>0;o[~big]=0
        o,bb=recolor(o,.62 if n not in('happy','wow','wink') else 1.1);cv2.imwrite(f'art/{n}.png',o);print(n,o.shape,bg,bb)
    for n,lim in(('pixel-art',.62),('editorial',.6),('comic-pop',.55),('3d-cinema',.6)):
        o=cv2.imread(f'pac/vitor-{n}-transparente.png',-1);o,bb=recolor(o,lim);cv2.imwrite(f'art/{n}.png',o);print(n,o.shape,bb)
