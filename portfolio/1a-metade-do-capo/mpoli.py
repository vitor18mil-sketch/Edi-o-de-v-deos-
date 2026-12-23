import cv2,numpy as np
from extrai import mat
from tempo import C
c=[x for x in C if x[0]=='poli'][0]
for i in sorted(set(np.round(c[4]).astype(int))):
    a=cv2.imread(f'pr/poli/{i:04d}.jpg');cv2.imwrite(f'pr/poli/m{i:04d}.png',(mat(cv2.resize(a,None,fx=.6,fy=.6,interpolation=3))*255).astype('uint8'))
