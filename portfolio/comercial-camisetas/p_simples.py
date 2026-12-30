from limpa import *
F=L_('nk');F=fill(F,glifo(F,410,257,452,288,9),(0,62),10);cv2.imwrite('nk_l.png',F.clip(0,255).astype('u1'))
G=L_('ve');G=fill(G,pol(G,[(422,269),(444,269),(444,283),(422,283)],.8),(0,62),10);G=fill(G,ret(G,322,347,347,438,1.5),(-32,0),30);cv2.imwrite('ve_l.png',G.clip(0,255).astype('u1'))
H=L_('hb');H=fill(H,pol(H,[(408,266.4),(456,265.8),(456,271.6),(446,274.6),(424,274.8),(408,272.4)],.9),(0,50),6);cv2.imwrite('hb_l.png',H.clip(0,255).astype('u1'))
c=lambda q,g=1:cv2.resize((q[195*4:445*4,310*4:560*4]*g).clip(0,255).astype('u1'),(660,660),interpolation=3)
cv2.imwrite('g3.jpg',np.hstack([c(F),c(G),c(H,1.9)]))
