import cena3 as c,numpy as np
c.FORTES[:]=[]
def ang(t):
    a=c.camera(t);b=c.camera((t+1/30));v=np.linalg.norm((b.o-a.o)-(c.P3 if t+1/30>=c.TT else 0));R=np.stack([a.r,a.u,a.d])@np.stack([b.r,b.u,b.d]).T;return v*30,np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))*30
T=np.arange(0,82.5,.5)
for i in range(0,len(T),12):print(' '.join(f'{t:.1f}:{ang(t)[0]:.0f}/{ang(t)[1]:.0f}' for t in T[i:i+12]))
for t in list(np.arange(80,82.6,.4))+list(np.arange(0,4,.4)):
    k=c.camera(t);o=k.o-(c.P3 if t>40 else 0);print(round(float(t),1),'el',round(float(np.degrees(np.arcsin(-k.d[2]))),1),'az',round(float(np.degrees(np.arctan2(k.d[1],k.d[0]))),1),'dist',round(float(np.linalg.norm(o)),2),o.round(2))
