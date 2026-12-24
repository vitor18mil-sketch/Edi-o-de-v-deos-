import sys,os;os.chdir('/tmp/claude-0/s/699197924864/scratchpad/pc');sys.path.insert(0,'.')
from monta import *
f=74;im,M,q=cena('rua1',f,1.06,.5,.5);im=sem_letras(im,'rua1',q,M);A=antes(fosco(im,'rua1',q,M,1.));B=depois(brilhante(im),1.15,.95,.05,1.12)
for n,i in(('A',A),('B',B)):cv2.imwrite(f'../cp/pc_{n}.png',np.uint8(np.clip(i,0,1)*255+.5))
