import cv2,numpy as np,re
src=open('preparar_arte.py').read();a=src.index('def fill');b=src.index('C=fill');exec(src[a:b])
I=cv2.imread('hero.png').astype(np.float32);H,W=I.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
# pêssego recortado
g=np.full((H,W),cv2.GC_BGD,np.uint8);g[1150:1480,612:900]=cv2.GC_PR_BGD
e=((xx-770)/146.)**2+((yy-1330)/137.)**2<1;g[e]=cv2.GC_PR_FGD
cv2.fillPoly(g,[np.array([[718,1185],[760,1160],[830,1172],[899,1212],[899,1240],[800,1205]])],cv2.GC_PR_FGD)
g[((xx-770)/125.)**2+((yy-1332)/118.)**2<1]=cv2.GC_FGD
cv2.grabCut(I.astype(np.uint8),g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
pm=((g==1)|(g==3)).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(pm);pm=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
pm=cv2.GaussianBlur(cv2.erode(pm,np.ones((3,3))).astype(np.float32),(0,0),1.0)
cv2.imwrite('peach.png',np.dstack([I,pm*255])[1140:1490,600:900].astype(np.uint8))

bm=cv2.dilate(cv2.imread('mask.png',0),np.ones((21,21)))>0
B,G_,R=I[...,0],I[...,1],I[...,2]
gr=(xx<225)&(yy<640)&(G_>R*.90)&(B<G_*.86)
gr=cv2.morphologyEx(gr.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
pot=np.zeros((H,W),np.uint8);cv2.fillPoly(pot,[np.array([[0,603],[118,606],[112,850],[70,980],[40,1002],[0,1003]])],1)
obj=((gr>0)|(pot>0))&~bm
tw=np.zeros((H,W),np.uint8);cv2.fillPoly(tw,[np.array([[572,1105],[640,1040],[760,1000],[899,965],[899,1160],[760,1150],[700,1175],[665,1205],[610,1190],[580,1160]])],1)
M=(bm|(cv2.dilate(obj.astype(np.uint8),np.ones((37,37)))>0)|(yy>955)|((xx<230)&(yy>330))).astype(np.uint8)
wall=cv2.GaussianBlur(fill(I,M),(0,0),14)
S=1.3;CW,CH=1300,2200;OX,OY=65,60
def up(a): return cv2.warpAffine(a.astype(np.float32),np.float32([[S,0,OX],[0,S,OY]]),(CW,CH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
Y,X=np.mgrid[0:CH,0:CW].astype(np.float32)
w=up(wall)*1.06
# feixes de luz suaves da janela
d=X*.62+Y*.5;beam=np.exp(-((d-760)/120)**2)*.55+np.exp(-((d-1080)/70)**2)*.4
beam=cv2.GaussianBlur(beam,(0,0),20)*np.clip(1.15-Y/1500,0,1)
w+=(np.float32([190,222,255])-w)*(beam*.42)[...,None]
# mesa
h=1235.;t=np.clip((Y-h)/(CH-h),0,1)[...,None]
tab=np.float32([128,160,222])*(1-t)+np.float32([150,182,236])*t
tab+=(np.float32([205,228,255])-tab)*(.34*np.exp(-((X-720)/330)**2-((Y-1620)/260)**2))[...,None]
k=np.clip((Y-h)/10+.5,0,1)[...,None];bg=w*(1-k)+tab*k
sh=np.exp(-np.abs(Y-h)/45)*.16;bg*=1-(sh*(Y>h))[...,None]
def over(bg,im,a,dx=0,dy=0,blur=9):
    im=up(im);a=up(a);Mv=np.float32([[1,0,dx],[0,1,dy]]);im=cv2.warpAffine(im,Mv,(CW,CH),borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(np.clip(a,0,1),Mv,(CW,CH))
    pm=cv2.GaussianBlur(im*a[...,None],(0,0),blur);a=cv2.GaussianBlur(a,(0,0),blur)[...,None];return bg*(1-a)+pm
# sombra + vaso + toalha
s1=np.exp(-((X-90)/190)**2-((Y-1392)/26)**2)*.42;bg*=1-s1[...,None]
bg=over(bg,I,obj.astype(np.float32),-68,20,8)
s2=np.exp(-((X-1110)/250)**2-((Y-1612)/26)**2)*.34;bg*=1-s2[...,None]
bg=over(bg,I,tw.astype(np.float32),68,20,9)
bg=cv2.GaussianBlur(bg,(0,0),2)
cv2.imwrite('bg.png',np.clip(bg,0,255).astype(np.uint8))
