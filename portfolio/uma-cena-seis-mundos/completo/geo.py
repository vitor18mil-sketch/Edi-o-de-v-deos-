import cv2,numpy as np
from scipy.interpolate import PchipInterpolator as PC
from scipy.signal import savgol_filter as sg
from scipy.interpolate import griddata
K=[224,230,236,242,250,260,270,300]
CX=PC(K,[489,448,426,417,415,423,430,431]);TO=PC(K,[137,285,394,470,508,543,575.5,583]);FR=PC(K,[171,367,512,607,656,696,735,731])
C2=np.load('cam2.npy');R=[]
for i in range(218,301):
    f=cv2.resize(cv2.imread(f'fr/{i}.png'),(720,1280),interpolation=3);g=cv2.GaussianBlur(cv2.cvtColor(f,6),(5,3),0).astype('f4')
    m=cv2.resize(cv2.imread(f'mf/{i}.png'),(720,1280),interpolation=3)[...,0]>127
    if i<224:cx,to,fr=[float(p(224))+ (C2[i-213]-C2[11])[k,2]*1. for p,k in((CX,0),(TO,1),(FR,1))]
    else:cx,to,fr=float(CX(i)),float(TO(i)),float(FR(i))
    if i>=228:
        x=int(cx);a=int(to)
        # borda da frente: escuro (cafe/parede) para branco
        p=g[:,x-45:x+46].mean(1);d=np.gradient(p);w=slice(int(fr)-12,int(fr)+13);
        if d[w].max()>1.2:fr=w.start+float((np.arange(25)*np.maximum(d[w],0)**2).sum()/(np.maximum(d[w],0)**2).sum())
        q=[np.where(m[:,xx])[0] for xx in range(x-40,x+41,8)];t=[v[0]+((xx-x)/214)**2*.5*(fr-to)/2 for v,xx in zip(q,range(x-40,x+41,8)) if len(v)];t=np.median(t) if t else to
        if abs(t-to)<14:to=t-0
        cyy=(to+fr)/2;e=[np.where(m[int(cyy)+dy,x+120:])[0] for dy in(10,20,30)];e=[x+120+v[np.where(np.diff(v)>1)[0][0]] if len(np.where(np.diff(v)>1)[0]) else x+120+v[-1] for v in e if len(v)]
        if i>240 and e and abs(np.median(e)-214-cx)<12:cx=np.median(e)-213
    R.append((cx,to,fr))
R=np.array(R);S=R.copy()
for k in range(3):S[8:,k]=sg(R[8:,k],7,2)
print(np.round(R[[0,6,12,18,24,32,42,52,57,62,72,82]],1));print('residuo',np.abs(R-S).max(0))
np.save('geo.npy',S)
PR=PC([0,40,80,120,150,180,210,240,265,285,300,306],[214.5,215,213,208,201,188,169,145,122,102,82,66])
RB=80.
def malha(k):
    """para inclinacao k: mapa (x-cx, y-cy) -> (angulo, altura); -1 fora"""
    h=np.linspace(0,306,240)[:,None];r=PR(h);D=306-k*RB;dr=PR(h,1);lim=np.arccos(np.clip(-k*dr/(D/306)*1.0,0,.98))   # so o lado que a camera ve
    t=lim*np.linspace(-1,1,241)[None]
    x=r*np.sin(t);y=h/306*D+k*r*np.cos(t);x,y,tt,hh=[np.broadcast_to(a,(240,241)).ravel() for a in(x,y,t,h)]
    gx,gy=np.meshgrid(np.arange(-220,221),np.arange(0,341));z=griddata((x,y),np.c_[tt,hh],(gx,gy),method='linear',fill_value=-9);return z.astype('f4')
if __name__=='__main__':
    KS=np.array([.03,.10,.18,.25,.31,.34,.38]);np.savez('malha.npz',KS=KS,M=np.stack([malha(k) for k in KS]))
    M=np.load('malha.npz');O=[]
    for i in(224,230,238,250,262,270,285,300):
        cx,to,fr=S[i-218];cy=(to+fr)/2;k=(fr-to)/428;j=int(np.clip(np.searchsorted(KS,k)-1,0,5));u=np.clip((k-KS[j])/(KS[j+1]-KS[j]),0,1);z=M['M'][j]*(1-u)+M['M'][j+1]*u
        f=cv2.resize(cv2.imread(f'fr/{i}.png'),(720,1280),interpolation=3);Z=cv2.warpAffine(z,np.float32([[1,0,cx-220],[0,1,cy]]),(720,1280),flags=1,borderValue=(-9,-9))
        ok=(Z[...,0]>-1.6)&(Z[...,1]>=0);ln=ok&((abs(Z[...,1]%40-20)>18.7)|(abs((np.degrees(Z[...,0])+90)%20-10)>9.3));f[ln]=(0,0,230)
        y0=int(np.clip(cy-120,0,740));O.append(f[y0:y0+500,190:690])
    cv2.imwrite('ge.jpg',np.vstack([np.hstack(O[:4]),np.hstack(O[4:])]))
