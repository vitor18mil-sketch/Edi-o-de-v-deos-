import sys,os;os.chdir('/tmp/claude-0/s/699197924864/scratchpad/of');sys.path.insert(0,'.')
import cv2,numpy as np,monta2 as m
m.legenda=lambda im,f:im;m.avisa=lambda im,t:im;m.luzletra=lambda im,*a,**k:im
m.po and None if hasattr(m,'po') else None
for n in dir(m):
    if n in('simbolo','porca'):setattr(m,n,lambda im,*a,**k:im)
for f in (300,425):
    cv2.imwrite(f'../cp/of_{f}.png',m.quadro2(f))
