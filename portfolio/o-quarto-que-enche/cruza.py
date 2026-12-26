# cruza.py PASTA_seco_b PASTA_b : a linha d'agua varre a lente de baixo para cima (grava em PASTA_b, guarda o original em _antes)
import cv2,numpy as np,sys,glob,os,shutil
from scipy.ndimage import map_coordinates
A,B=sys.argv[1:3];fs=sorted(glob.glob(A+'/????.png'));os.makedirs(B+'/_antes',exist_ok=True);n=len(fs);ANT=cv2.imread(f'{B}/{int(os.path.basename(fs[0])[:4])-1:04d}.png').astype(np.float32)      # quadro anterior: costura a entrada
for i,f in enumerate(fs):
    b=B+'/'+os.path.basename(f);o=B+'/_antes/'+os.path.basename(f)
    if not os.path.exists(o):shutil.copy(b,o)
    S=cv2.imread(f).astype(np.float32);M=cv2.imread(o).astype(np.float32);H,W=S.shape[:2];x=np.arange(W,dtype=np.float32);y=np.arange(H,dtype=np.float32)[:,None]
    pos=lambda k:H*(.46-.60*((k+.6)/n)**1.35);L=pos(i)+34*np.sin(x/W*5.2+i*.8)+15*np.sin(x/W*13-i*1.1)+6*np.sin(x/W*29+i*1.7);bl=max(pos(i)-pos(i+1),20)*.5
    d=y-L;m=np.clip(d/bl+.5,0,1);m=m*m*(3-2*m)
    # perto da linha a agua entorta o que esta atras
    k=np.exp(-np.clip(d,0,None)/110);yy=np.clip(y+k*min(1,(i+1)/4)*(30*np.sin(x/60+i*.9)+40),0,H-1)*np.ones(W,np.float32);xx=np.clip(x+k*min(1,(i+1)/4)*22*np.sin(y/38+x/90),0,W-1);N=cv2.remap(M,xx.astype(np.float32),yy.astype(np.float32),cv2.INTER_LINEAR)
    R=S*(1-m[...,None])+N*m[...,None];br=np.exp(-(d/(bl*.62))**2)*(.50+.22*np.sin(x/170+i*.9)+.12*np.sin(x/71-i*.6));esc=np.exp(-((d-bl*.9)/(bl*.8))**2)*.10
    R=R*(1-esc[...,None])+br[...,None]*np.array([190,150,60],np.float32)*.55;R=R if i>2 else R*(1-(.75,.5,.25)[i])+ANT*(.75,.5,.25)[i];cv2.imwrite(b,np.clip(R,0,255).astype(np.uint8))
print('cruza',n)
