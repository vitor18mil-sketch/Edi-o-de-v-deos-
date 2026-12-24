from v2 import *
S0=lambda i,x,y,w:brilho(fio(np.clip(quente(jan(limpa(ler('fim',i),0,.86,1,1),x,y,w,1.,.5,.35),1.05),0,None)),1,105)
cv2.imwrite('../cp/sa.png',np.uint8(np.clip(S0(138,.0,.17,.86),0,1)*255+.5))
