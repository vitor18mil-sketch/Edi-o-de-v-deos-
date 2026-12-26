import cv2,numpy as np,os
W,H=1080,1920
for f in range(320,360):
    o=cv2.imread(f'fin/{f:04d}.jp2',-1);c=cv2.imread(f'uk2/{f:04d}.jp2',-1);h,w=c.shape[:2]
    x0=int(round(.35*W));y0=int(round((1-.375)*H))
    m=np.zeros((h,w),'f4');m[14:-14,14:-14]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None]
    a=o[y0:y0+h,x0:x0+w].astype('f4');dif=abs(a-c)[:12].mean()/257
    o2=o.copy();o2[y0:y0+h,x0:x0+w]=np.clip(a*(1-m)+c*m,0,65535).astype(o.dtype)
    if f in(320,326,340,352):print(f,o.dtype,c.shape,'dif na borda (0-255):',round(float(dif),2))
    if __import__('sys').argv[1:]==['v']:
        cv2.imwrite(f'fin/{f:04d}_.jp2',o2,[cv2.IMWRITE_JPEG2000_COMPRESSION_X1000,110]);os.replace(f'fin/{f:04d}_.jp2',f'fin/{f:04d}.jp2')
    elif f in(326,340):cv2.imwrite(f'insp2/u{f}.png',np.hstack([o[1150:1500,360:720],o2[1150:1500,360:720]])/257)
