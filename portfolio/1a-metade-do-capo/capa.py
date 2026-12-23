from monta import *
o,_=cena(janela(1640,1090,.90,0),luzx=.45,frente=1500.)
im=cor(o,1.12,.95);im=halo(im,.42);im=vinheta(im);im=grad(im,.45,900)
im=palavra(im,'METADE',150,84,470,40);im=palavra(im,'DO CAPÔ',150,84,622,40)
im=etiqueta(im,'ANTES',84,1010,40,-3,56,100,4);im=etiqueta(im,'DEPOIS',612,1010,40,2.5,56,100,8)
im=aviso(im,'projeto demonstrativo • antes e depois simulado')
cv2.imwrite('entrega/estetica_real_capa.png',np.clip(im*255+.5,0,255).astype('uint8'))
