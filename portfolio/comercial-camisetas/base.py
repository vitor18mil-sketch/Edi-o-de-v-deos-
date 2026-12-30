import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from estampa import esr,s as _s
import onnxruntime as ort
a=cv2.imread('ia.jpg');F=esr(a);B=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).astype('f4');F=F*.8+B*.2;K=4
def espelha(x0,y0,x1,y1,eixo,pen):   # copia o lado esquerdo da gola, espelhado, por cima da etiqueta de papel
    global F
    x0,y0,x1,y1=[int(v*K) for v in(x0,y0,x1,y1)];e=int(eixo*K*2);src=F[y0:y1,e-x1:e-x0][:,::-1].copy();m=np.zeros(F.shape[:2],'f4');cv2.fillPoly(m,[np.int32(np.array(pen)*K)],1);m=cv2.GaussianBlur(m,(0,0),7)[y0:y1,x0:x1,None]
    d=F[y0:y1,x0:x1];anel=(m[...,0]>.02)&(m[...,0]<.3);src=src+(np.median(d[anel],0)-np.median(src[anel],0))*.6;F[y0:y1,x0:x1]=d*(1-m)+src*m
# eixo da gola: bicos em x 362,5 e 501,5
espelha(425,192,575,384,432.2,[(462,192),(462,262),(456,294),(432.2,297),(432.2,340),(470,344),(489,366),(503,376),(556,352),(560,338),(533,262),(533,192)])
# etiqueta inventada dentro da gola
x0,y0,x1,y1=[int(v*K) for v in(411,280,450,290.8)];q=F[y0-44:y0-4,x0:x1];p=cv2.resize(q,(x1-x0,y1-y0),interpolation=3);m=np.zeros((y1-y0+40,x1-x0+40),'f4');m[20:-20,20:-20]=1;m=cv2.GaussianBlur(m,(0,0),6)
u8=F.clip(0,255).astype('u1');mm=np.zeros(u8.shape[:2],'u1');g=u8.mean(2);reg=np.zeros_like(mm);reg[y0:y1+4,x0:x1]=1;mm[(cv2.morphologyEx(u8.mean(2).astype('u1'),cv2.MORPH_TOPHAT,np.ones((25,25),'u1'))>7)&(reg>0)]=1;mm=cv2.dilate(mm,np.ones((9,9),'u1'));z=u8[y0-60:y1+60,x0-60:x1+60].copy();z=cv2.inpaint(z,mm[y0-60:y1+60,x0-60:x1+60],9,cv2.INPAINT_TELEA);w=mm[y0-60:y1+60,x0-60:x1+60,None]>0;F[y0-60:y1+60,x0-60:x1+60]=np.where(w,z,F[y0-60:y1+60,x0-60:x1+60])
# (R) refeito
cx,cy,r=457.6,482.0,5.0;c=(int(cx*K),int(cy*K));R=int(9*K);pap=np.median(F[c[1]-R-8:c[1]-R+4,c[0]-20:c[0]+20].reshape(-1,3),0);m=np.zeros(F.shape[:2],'f4');cv2.circle(m,c,int(6.6*K),1,-1);m=cv2.GaussianBlur(m,(0,0),2.5)[...,None];F=F*(1-m)+pap*m
S=4;t=Image.new('L',(R*2*S,R*2*S));d=ImageDraw.Draw(t);k=R*S;rr=r*K*S;d.ellipse((k-rr,k-rr,k+rr,k+rr),outline=255,width=int(2.6*S));f=ImageFont.truetype(FO:='../bm/fo/inter-tight-500-normal.ttf',int(rr*1.36));d.text((k+1,k),'R',255,font=f,anchor='mm',stroke_width=2);t=np.asarray(t.resize((R*2,R*2),Image.LANCZOS),'f4')/255*.95
lt=np.median(F[int(455*K):int(480*K),int(425.5*K):int(429*K)].reshape(-1,3),0);print('letra',lt,'papel',pap);v=F[c[1]-R:c[1]+R,c[0]-R:c[0]+R];F[c[1]-R:c[1]+R,c[0]-R:c[0]+R]=v*(1-t[...,None])+lt*t[...,None]
# papel: metade do tom rosado da foto real
reg=F[390*K:508*K,384*K:486*K];w=np.clip((reg.min(2)-195)/25,0,1)[...,None];reg[:]=reg*(1-w+w*np.float32([.972,.968,1.0]))
cv2.imwrite('base.png',F.clip(0,255).astype('u1'));cv2.imwrite('b1.jpg',F[190*K:530*K,300*K:565*K].clip(0,255).astype('u1'));cv2.imwrite('b2.jpg',F[850*K:970*K,170*K:420*K].clip(0,255).astype('u1'))
n=ort.InferenceSession('../pa/isnet.onnx',providers=['CPUExecutionProvider']);nm=n.get_inputs()[0].name;x=cv2.resize(F.clip(0,255),(1024,1024),interpolation=3)[...,::-1].astype('f4')/255-.5;o=n.run(None,{nm:x.transpose(2,0,1)[None]})[0].squeeze();o=(o-o.min())/(o.max()-o.min());o=cv2.resize(o,F.shape[1::-1],interpolation=2)
lum=cv2.GaussianBlur(F.mean(2),(0,0),1.5);al=np.clip((135-lum)/60,0,1);dentro=cv2.erode((o>.6).astype('u1'),np.ones((31,31),'u1'));fora=cv2.dilate((o>.4).astype('u1'),np.ones((25,25),'u1'));al=np.maximum(al*fora,dentro);cv2.imwrite('alfa.png',(al*255).astype('u1'))
v=F*al[...,None]+np.float32([40,90,235])*(1-al[...,None]);cv2.imwrite('b3.jpg',cv2.resize(v,None,fx=.3,fy=.3,interpolation=3))
