from monta import *
a,J=peca(188);im=fun(CRE)
for i,y in enumerate((900,1290,1680)):im=faixa(im,'FREIO FREIO FREIO',430,y,-330 if i%2 else -60,'#DDD5C7')
M=np.float32([[.86,0,540-.86*560],[0,.86,1100-.86*830]]);a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA)
im=bota(im,a,.42);im=poe(im,sp:=tx('QUE BARULHO',150,'#16181D'),mat(W/2,418,.5,0,sp.shape[1]/2,150*ASC));im=poe(im,sp:=tx('É ESSE?',150,'#FF4A1C'),mat(W/2,560,.5,0,sp.shape[1]/2,150*ASC))
im=aviso(im,0);cv2.imwrite('entrega/capa_oficina_animado.png',np.clip(im*255+.5,0,255).astype('uint8'))
