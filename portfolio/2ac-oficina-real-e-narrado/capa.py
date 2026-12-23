from monta import *
def capa(im,l,o,av,y=960,s=200):
    im=escurece(im,y+(len(l)-1)*s*.48-s*.3,s*1.5,.6);im=vinheta(halo(im))
    for j,(t,c) in enumerate(l):q=min(s,cabe(t,930));im=poe(im,sombra_t(t,q),mat(76,y+j*s*.97+6,.5,0,120,q*ASC+60),.9);im=poe(im,tx(t,q,c),mat(76,y+j*s*.97,.5,0,60,q*ASC))
    im=marca(im,30);cv2.imwrite(o,np.uint8(np.clip(avisa(grao(im,1),av),0,1)*255+.5))
a=tres('p1',24);im=luz(grade(fundo_of(24,120,30,.8)*(1-a[...,3:])+a[...,:3],1.35,.95,1.12),.35,.8,.18);z=1.0;im=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,-250]]),(W,H),borderMode=2)
capa(im,[('CHEGOU',BR),('ASSIM.',LA)],'entrega/capa_oficina_real.png',AV3,y=1070,s=230)
b=lin('ex/fone2/0162.jpg');b=grade(cv2.warpAffine(b,np.float32([[1.25,0,-90],[0,1.25,-560]]),(W,H),flags=2,borderMode=2),1.05,.95,1.05)
capa(b,[('VOCÊ APROVA',BR),('ANTES.',LA)],'entrega/capa_oficina_comercial.png',AV,y=1130,s=200)
