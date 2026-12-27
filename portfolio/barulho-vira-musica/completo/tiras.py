import cv2,sys,numpy as np
d,o=sys.argv[1:];I=[cv2.imread(f'{d}/{k}_remix.png') for k in 'HRSE'];h,w=I[0].shape[:2];x=[0,.27,.46,.735,1];r=np.zeros_like(I[0])
for i in range(4):a,b=int(x[i]*w),int(x[i+1]*w);r[:,a:b]=I[i][:,a:b]
cv2.imwrite(o,r)
