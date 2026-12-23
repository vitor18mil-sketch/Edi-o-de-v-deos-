from base import *
from PIL import Image,ImageDraw
GRA=np.float32([.055,.047,.129])[::-1]
GRA=np.float32([.055,.047,.13]);ASC=2.496
_lg=None
def marca(im,k):
    global _lg
    if k<=0:return im
    if _lg is None:l=np.float32(cv2.imread('../pf/txt/logo-com-nome-fundo-escuro.png',-1))/255;l[...,:3]*=l[...,3:];_lg=l
    q=sai(k/12);e=62/_lg.shape[0];lw=_lg.shape[1]*e;s=texto('edição por',30,700,arq='mon');w=larg('edição por',30,w=700,arq='mon');x=W/2-(w+18+lw)/2;pw=int(w+18+lw+72)*2;p=Image.new('L',(pw,156),0);ImageDraw.Draw(p).rounded_rectangle((0,0,pw-1,155),78,fill=255);a=np.float32(p)/255*.95;im=poe(im,np.dstack([a*GRA[0],a*GRA[1],a*GRA[2],a]),mat(W/2,1384,.5,0,pw/2,78),q)
    im=poe(im,s,mat(x,1394,.5,0,60,30*ASC),q);return poe(im,_lg,mat(x+w+18,1384,e,0,0,_lg.shape[0]/2),q)
