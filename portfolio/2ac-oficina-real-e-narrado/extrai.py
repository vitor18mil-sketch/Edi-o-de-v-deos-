import cv2,os,json,sys
cv2.setNumThreads(1)
# nome, clipe, t0, t1, recorte (x0,y0,larg)
C=[('lanterna','8470304',16.6,19.,(1150,0,1215)),('embaixo','8987301',7.6,9.6,(130,60,1040)),('mec','7564880',.5,5.6,(1740,0,1215)),('fundo','4489872',0,.2,(0,0,2160))]
for n,c,a,b,(x,y,w) in C:
    os.makedirs('ex/'+n,exist_ok=True);v=cv2.VideoCapture(f'clipes/{c}.mp4');fp=v.get(5);i0=int(a*fp);v.set(1,i0);h=int(w*16/9)
    for i in range(i0,int(b*fp)+1):
        ok,q=v.read();q=q[y:y+h,x:x+w];q=cv2.resize(q,(1188,2112),interpolation=cv2.INTER_AREA if w>1188 else cv2.INTER_CUBIC);cv2.imwrite(f'ex/{n}/{i-i0:04d}.jpg',q,[1,95])
    json.dump(dict(fp=fp,n=i-i0+1),open(f'ex/{n}/m.json','w'));print(n,fp,i-i0+1)
