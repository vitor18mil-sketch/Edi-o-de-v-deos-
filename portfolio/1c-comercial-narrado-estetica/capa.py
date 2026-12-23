# capa: metade apagada, metade espelho
from monta import *
f=74;k=f;im,M,q=cena('rua1',k,1.06,.5,.5);im=sem_letras(im,'rua1',q,M);A=antes(fosco(im,'rua1',q,M,1.));B=depois(brilhante(im),1.1,.95,.05,1.12);d=(Xg*.95+Yg*.30)-.62;bz=(1-sm(d,-.004,.004))[...,None];im=B*bz+A*(1-bz);im=im+(np.exp(-(d/.006)**2)*.9+np.exp(-(d/.05)**2)*.30)[...,None]*np.float32([1.05,.72,.9])
im=halo(im,.2,.75);im=vinheta(im,.35);im=im*(1-.62*np.exp(-((Yg-.60)/.13)**2))[...,None]
for j,(tx,c) in enumerate((('SEU CARRO',0),('BRILHAVA ASSIM?',1))):
    t=130
    while larg(tx,t)>(900 if c==0 else 860):t-=1
    y=1090+j*150
    if c:im=poe(im,caixa(larg(tx,t)+64,t*1.5),mat(W/2,y-t*.355,.5,0,larg(tx,t)+64+4,t*1.5+4),1.)
    else:im=poe(im,sp_som_arq(tx,t),mat(W/2,y+5,.5,0,larg(tx,t)+120,t*ASC+60),1.)
    im=poe(im,texto(tx,t),mat(W/2,y,.5,0,larg(tx,t)+60,t*ASC),1.)
cv2.imwrite('entrega/capa_estetica_comercial.png',np.uint8(np.clip(aviso(grao(im,1),SIM),0,1)*255+.5))
