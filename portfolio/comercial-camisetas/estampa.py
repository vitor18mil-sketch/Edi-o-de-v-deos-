# estampa REAL (foto do Vitor) endireitada sobre a camiseta reta; 3 cores limpas, contorno nitido
import cv2,numpy as np,onnxruntime as ort
from scipy.interpolate import RBFInterpolator
s=ort.InferenceSession('../pa/esr.onnx',providers=['CPUExecutionProvider']);nm=s.get_inputs()[0].name
def esr(c):
    o=np.zeros((c.shape[0]*4,c.shape[1]*4,3),'f4');T,P=224,16;q=cv2.copyMakeBorder(c,P,P+T,P,P+T,cv2.BORDER_REFLECT)
    for y in range(0,c.shape[0],T):
        for x in range(0,c.shape[1],T):
            t=q[y:y+T+2*P,x:x+T+2*P];r=s.run(None,{nm:t[...,::-1].astype('f4').transpose(2,0,1)[None]/255})[0][0].transpose(1,2,0)[...,::-1]*255;r=r[P*4:(P+T)*4,P*4:(P+T)*4];h=min(r.shape[0],o.shape[0]-y*4);w=min(r.shape[1],o.shape[1]-x*4);o[y*4:y*4+h,x*4:x*4+w]=r[:h,:w]
    return o.clip(0,255)
if __name__=='__main__':
    r=cv2.imread('o.png');X0,Y0=310,590;R=esr(r[Y0:1000,X0:830]);cv2.imwrite('R4.png',R)
    f=640/410
    pares=[((197,101),(1230,133)),((76,330),(1159,360)),((190,437),(1270,491)),((270,284),(1318,319)),((176,190),(1227,222)),((388,142),(1413,140)),((384,261),(1427,270)),((427,356),(1469,364)),((436,145),(1449,143)),((590,138),(1550,123)),((732,143),(1650,110)),((735,224),(1657,190)),((735,165),(1655,137)),((1056,81),(1880,52)),((900,120),(1772,92)),((733,537),(1663,496)),((735,380),(1662,345)),((776,540),(1692,494)),((765,580),(1685,533)),((430,565),(1507,572)),((470,583),(1527,584)),((478,540),(1541,540)),((427,450),(1487,468)),((330,390),(1390,440))]
    A=np.float32([p[0] for p in pares]);B=(np.float32([p[1] for p in pares])-[1120,0])/f*4
    K=RBFInterpolator(A,B,kernel='thin_plate_spline',smoothing=60);print('erro medio (px da foto)',np.abs(K(A)-B).mean()/4)
    H,W=640,1120;g=np.mgrid[0:H:16,0:W+16:16];pt=np.stack([g[1].ravel(),g[0].ravel()],1).astype('f4');m=K(pt).reshape(g.shape[1],g.shape[2],2).astype('f4');Mx=cv2.resize(m[...,0],None,fx=32,fy=32,interpolation=2);My=cv2.resize(m[...,1],None,fx=32,fy=32,interpolation=2)
    off=15.5;yy,xx=np.mgrid[0:H*2,0:W*2].astype('f4');Mx=cv2.remap(m[...,0],xx/32,yy/32,2,borderMode=1);My=cv2.remap(m[...,1],xx/32,yy/32,2,borderMode=1)
    E=cv2.remap(R.astype('f4'),Mx,My,cv2.INTER_CUBIC,borderMode=1);cv2.imwrite('E.png',E)
    cv2.imwrite('E.jpg',cv2.resize(E,None,fx=.5,fy=.5,interpolation=3))
