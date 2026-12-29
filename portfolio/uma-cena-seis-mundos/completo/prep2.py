import cv2,numpy as np,sys
def fum():
    c=cv2.VideoCapture('fu.mp4')
    for i in range(0,112):
        q=c.read()[1]
        if i>=70:q=q[:,700:1915];cv2.imwrite(f'el/f{i}.jpg',cv2.resize(cv2.cvtColor(q,6),(810,1440),interpolation=3))
def mas():
    g=lambda i:cv2.GaussianBlur(cv2.cvtColor(cv2.resize(cv2.imread(f'fr/{i}.png'),(720,1280),interpolation=3),6),(0,0),1).astype('f4')
    r=g(400);R=(slice(560,1050),slice(150,640));O=[]
    for i in range(330,420):
        q=g(i);(dx,dy),_=cv2.phaseCorrelate(r[R],q[R],cv2.createHanningWindow((490,490),cv2.CV_32F));O.append((dx,dy))
    np.save('of.npy',np.array(O));print('desloc',np.round(np.array(O)[::12],1).tolist())
    s=cv2.resize(cv2.imread('fr/400.png'),(720,1280),interpolation=3);d=cv2.phaseCorrelate(g(300)[R],r[R])[0];dx,dy=d;print('300->400',d)
    m=np.full((1280,720),2,'u1');E=lambda c,a:cv2.ellipse2Poly((int(c[0]+dx),int(c[1]+dy)),a,0,0,360,4)
    cv2.fillPoly(m,[E((422,870),(312,168))],3);cv2.fillPoly(m,[E((432,656),(214,74))],3);cv2.fillPoly(m,[E((432,656),(195,60))],1);cv2.fillPoly(m,[(np.array([(235,690),(630,690),(540,890),(470,945),(390,945),(310,870)])+[dx,dy]).astype(int)],1);cv2.fillPoly(m,[E((410,985),(200,28))],1);m[:int(570+dy)]=0;m[int(1048+dy):]=0
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,1);o=((m==1)|(m==3)).astype('u1');n,l,st,_=cv2.connectedComponentsWithStats(o);o=(l==1+st[1:,4].argmax()).astype('u1');o=cv2.morphologyEx(o,3,np.ones((5,5),'u1'));M=cv2.GaussianBlur(cv2.resize(o*255,(1440,2560),interpolation=2),(0,0),2.2);cv2.imwrite('ma.png',M)
    v=s*.3+s*.7*(cv2.resize(M,(720,1280))/255.)[...,None];cv2.imwrite('ma.jpg',cv2.resize(v,(360,640)))
def log():
    L=cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-escuro.png',-1);y,x=np.where(L[...,3]>10);print('logo',L.shape,x.min(),x.max(),y.min(),y.max())
def fin():
    import librosa
    for f in('f0','f2'):
        y,sr=librosa.load(f'so/{f}.mp3',sr=22050);e=librosa.onset.onset_strength(y=y,sr=sr,hop_length=110);p=librosa.util.peak_pick(e,pre_max=20,post_max=20,pre_avg=60,post_avg=60,delta=.8,wait=30);print(f,[(round(i*110/sr,2),round(float(e[i]),1)) for i in p if i*110/sr>8]);r=librosa.feature.rms(y=y,frame_length=6615,hop_length=6615,center=False)[0];print(np.round(20*np.log10(r+1e-5)).astype(int))
dict(f=fum,m=mas,l=log,n=fin)[sys.argv[1]]()
