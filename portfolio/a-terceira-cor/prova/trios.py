import json,itertools,numpy as np,cv2
d=json.load(open('colors.json'));C={}
for c in d:
    for k in c['combinations']:C.setdefault(k,[]).append((c['name'],c['hex']))
def lab(h):
    v=np.float32([[[int(h[i:i+2],16)/255 for i in(5,3,1)]]]);return cv2.cvtColor(v,cv2.COLOR_BGR2LAB)[0,0]
T=[]
for k,v in C.items():
    if len(v)!=3:continue
    L=[lab(h) for _,h in v];ch=[np.hypot(l[1],l[2]) for l in L];t=int(np.argmax(ch));o=[i for i in range(3) if i!=t]
    dist=min(np.linalg.norm(L[t][1:]-L[i][1:]) for i in o);dl=abs(L[o[0]][0]-L[o[1]][0]);T.append((dist+.5*dl-.3*max(ch[i] for i in o),k,[v[i] for i in o]+[v[t]],dist,dl))
T.sort(reverse=True);print(len(T))
im=[]
for s,k,v,a,b in T[:36]:
    print(k,round(a),round(b),' | '.join(f'{n} {h}' for n,h in v));r=np.zeros((90,300,3),'u1')
    bg=lambda h:[int(h[i:i+2],16) for i in(5,3,1)]
    r[:]=bg(v[0][1]);r[:,170:]=bg(v[1][1]);cv2.circle(r,(170,45),26,bg(v[2][1]),-1);cv2.putText(r,str(k),(5,84),0,.5,(255,255,255),1);im.append(r)
cv2.imwrite('../../trios.png',np.vstack([np.hstack(im[i:i+6]) for i in range(0,36,6)]))
