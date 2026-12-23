import cv2,os,json,sys
cv2.setNumThreads(1)
def T(i):return f'c2/{i}.mp4' if os.path.exists(f'c2/{i}.mp4') else f'clipes/{i}.mp4'
# nome, clipe, t0, t1, recorte em fração da largura/altura (x0, y0, altura)
C=[('volante','8630309',.2,2.9,(.18,0,1)),('volta','8630309',4.35,6.0,(.38,0,1)),('roda','8104040',.5,2.2,(.21,0,1)),('parte','8104040',9.4,12.2,(.20,0,1)),('atras','8102794',12.8,15.2,(.08,0,1)),('painel','9174926',.1,2.6,(.17,0,1)),('oficina','4489872',9.5,12.2,(0,0,1)),('oficina2','4489872',20.,26.,(0,0,1))]
for n,c,a,b,(fx,fy,fh) in C[int(sys.argv[1])::2]:
    os.makedirs('ex/'+n,exist_ok=True);v=cv2.VideoCapture(T(c));fp=v.get(5);W0,H0=v.get(3),v.get(4);i0=int(a*fp);v.set(1,i0);h=min(H0*fh,W0*16/9);w=int(h*9/16);h=int(h);x=min(int(fx*W0),int(W0)-w);y=int(fy*H0)
    for i in range(i0,int(b*fp)+1):
        ok,q=v.read()
        if not ok:break
        q=q[y:y+h,x:x+w];q=cv2.resize(q,(1188,2112),interpolation=cv2.INTER_AREA if w>1188 else cv2.INTER_CUBIC);cv2.imwrite(f'ex/{n}/{i-i0:04d}.jpg',q,[1,95]);k=i-i0+1
    json.dump(dict(fp=fp,n=k),open(f'ex/{n}/m.json','w'));print(n,fp,k,w)
