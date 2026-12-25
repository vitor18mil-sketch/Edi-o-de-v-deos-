import cv2,numpy as np
# apaga a gravacao do mecanismo ("SWISS MADE" etc.): so os riscos das letras, dentro destas faixas (coordenadas da tela de 2720)
POL=[[(515,520),(548,470),(615,432),(700,408),(724,415),(722,452),(655,472),(604,494),(566,532),(532,548)],
[(795,418),(850,430),(905,472),(940,525),(962,590),(972,660),(966,735),(930,735),(931,660),(918,600),(895,546),(856,497),(796,452)],
[(305,735),(370,730),(400,840),(462,935),(425,955),(355,860)],[(1190,655),(1235,650),(1255,985),(1215,985)],[(1272,680),(1340,680),(1350,970),(1290,970)]]
def limpa(z,off=(0,0)):
    m=np.zeros(z.shape[:2],'u1')
    for p in POL:cv2.fillPoly(m,[np.int32([(2*x-off[0],2*y-off[1]) for x,y in p])],255)
    g=cv2.cvtColor(z,6);md=cv2.medianBlur(g,45);t=((np.abs(g.astype('i2')-md)>5)*255).astype('u1')&m;t=cv2.dilate(t,np.ones((7,7),'u1'))&m
    r=cv2.inpaint(z,t,5,cv2.INPAINT_TELEA);b=cv2.GaussianBlur(cv2.medianBlur(r,21),(0,0),3).astype('f4')+np.random.default_rng(1).normal(0,2.2,z.shape[:2])[...,None]
    a=cv2.GaussianBlur(cv2.dilate(t,np.ones((9,9),'u1')).astype('f4')/255,(0,0),4)[...,None];return np.clip(r*(1-a)+b*a,0,255).astype('u1')
if __name__=='__main__':
    z=cv2.imread('t2/balanco_00.jpg');r=limpa(z);o=[]
    for i in(z,r):o.append(cv2.resize(i[780:1980,560:2060],None,fx=.7,fy=.7,interpolation=3))
    cv2.imwrite('ba.jpg',np.hstack(o))
