s=open('lugares.py').read();i=s.index("C=[('lago'");exec(s[:i])
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def primavera():
    q=corta(31418360,1450)
    x0,y0,x1,y1=(885+52,1125,918+52,1925);px=(q*255).astype('u1');M=np.zeros((H,W),'u1');cv2.line(M,(885+53,1122),(923+53,1919),255,17);q=cv2.inpaint(px,M,5,cv2.INPAINT_TELEA).astype('f4')/255 if 1 else q
    # nas flores, a textura do lado cobre melhor que o borrao
    w=cv2.GaussianBlur((M>0).astype('f4'),(0,0),3)[...,None]*r(yy,1256,1266)[...,None];fp=px.astype('f4')/255;q=q*(1-w)+np.roll(fp,34,1)*w;w=cv2.GaussianBlur(cv2.dilate(M,np.ones((7,7))).astype('f4')/255,(0,0),2)[...,None]*(1-r(yy,1256,1266))[...,None];q=q*(1-w)+np.roll(np.roll(fp,34,1),21,0)*w;L=lab(q);b=L[...,2];f=r(b,-13,-5)
    # a neve do monte nao e flor: tira o triangulo do monte e a nuvem ao lado
    P=np.zeros((H,W),'f4');k=1920/702.
    X=lambda x:(( x-996)*6000/1052.-1450)*W/2250;Y=lambda y:y*k
    pol=np.array([(X(1275),Y(450)),(X(1300),Y(400)),(X(1420),Y(396)),(X(1490),Y(368)),(X(1560),Y(368)),(X(1720),Y(478)),(X(1720),Y(500)),(X(1500),Y(486)),(X(1390),Y(478)),(X(1300),Y(452))]);cv2.fillPoly(P,[np.int32(pol)],1);P=cv2.GaussianBlur(P,(0,0),5)*(1-r(L[...,1],1.5,4.5))
    P2=np.zeros((H,W),'f4')
    for g in ([(188,1228),(430,1190),(430,1325),(250,1322),(205,1284)],[(56,1172),(100,1172),(128,1196),(90,1216),(64,1202)],[(690,1296),(738,1296),(738,1324),(702,1334)],[(140,1236),(190,1232),(190,1268),(172,1266)]):cv2.fillPoly(P2,[np.int32(g)],1)
    P=np.maximum(P,cv2.GaussianBlur(P2,(0,0),3))
    rt=suave(r(L[...,1],22,34)*r(L[...,2],14,26)*r(yy,1780,1800)*r(xx,1000,1020),2);L[...,1]*=1-rt;L[...,2]*=1-rt;L[...,0]*=1-.45*rt;f=f*(1-rt);m=suave(f*(1-P)*r(L[...,0],24,42),1.);l=L[...,0]
    d=L.copy();d[...,1]=0;d[...,2]=-9;d[...,0]=l*.94;d=L*(1-m[...,None])+d*m[...,None]
    t=L.copy();e=np.sin(np.clip(l/100,0,1)*np.pi)**.6;t[...,1]=13+25*e;t[...,2]=-5-3*e;t[...,0]=l*.93;t=L*(1-m[...,None])+t*m[...,None];return bgr(d),bgr(t)
def outono():
    q=corta(6602634,430);h,s_,v=hsv(q);L=lab(q);l=L[...,0]
    m=r(L[...,1],-3,7)*np.maximum(r(1-yy/H,.13,.20),np.maximum(r(xx/W,.72,.8),r(xx/W,.66,.70)*r(yy/H,.74,.77)*r(L[...,1],16,26)));m=suave(cv2.dilate(m.astype('f4'),np.ones((3,3))),1.);a=L.copy();a[...,0]=5+l*.40;a[...,1]=3;a[...,2]=-24-l*.10
    t=L.copy();rd=np.clip((L[...,1]-L[...,2])/40,0,1);t[...,2]=L[...,2]+14*m+20*rd*m;t[...,1]=L[...,1]-5*rd*m;t[...,0]=l+5*m;return bgr(L*(1-m[...,None])+a*m[...,None]),bgr(t)
C=[('primavera',primavera(),[('#6d93d1','Azul-frio'),('#eef2f8','Neve'),('#f07bb0','Rosa')],'#ff6fb0','#ffffff',560),('outono',outono(),[('#1f6cb8','Azul-tarde'),('#eef2f8','Neve'),('#ff6a1f','Laranja')],'#ff8a3a','#ffffff',1345)]
A,B=[],[]
for n,(d,t),cs,cor,tx,yb in C:A.append(letra(d,cs,0,cor,tx,yb));B.append(letra(t,cs,1,cor,tx,yb))
v=np.full((H,36,3),12,'u1');h=np.full((36,W*2+36,3),12,'u1');J=np.vstack([np.hstack([A[0],v,A[1]]),h,np.hstack([B[0],v,B[1]])]);cv2.imwrite('japao.jpg',J,[1,93]);cv2.imwrite('j.jpg',cv2.resize(J,None,fx=.58,fy=.58,interpolation=cv2.INTER_AREA))

z=lambda q,x,y:q[y:y+620,x:x+620]
cv2.imwrite('z.jpg',np.vstack([np.hstack([z(A[0],460,1080),z(B[0],0,1000),z(B[0],460,1000)]),np.hstack([z(A[1],460,1300),z(B[1],460,1300),z(A[1],200,400)])]))
