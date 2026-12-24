# capas da grade: assunto grande e claro, palavra gigante, sem logo; tudo que importa entre y 260 e 1660 (recorte 3:4)
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D='/tmp/claude-0/s/699197924864/scratchpad/';W,H=1080,1920;yy,xx=np.mgrid[0:H,0:W].astype('f4')
F=lambda a,s,w=None:_f(a,s,w)
def _f(a,s,w):
    f=ImageFont.truetype(a,s)
    if w:
        try:f.set_variation_by_axes(w if isinstance(w,list) else [w])
        except Exception as e:print('fonte',a,f.get_variation_axes(),e)
    return f
def le(p,x=0,y=0,z=1.):      # z=zoom, x/y deslocamento em pixels do resultado
    q=cv2.imread(D+'cp/'+p);s=H/q.shape[0]*z;return cv2.warpAffine(q,np.float32([[s,0,x],[0,s,y]]),(W,H),flags=cv2.INTER_LANCZOS4 if s>1 else 3,borderMode=1).astype('f4')/255
def tom(im,g=1.,gm=1.,sat=1.,nit=0.):
    im=np.clip(im,0,1)**gm*g;Y=(im@np.float32([.114,.587,.299]))[...,None];im=Y+(im-Y)*sat
    if nit:im=im+(im-cv2.GaussianBlur(im,(0,0),2.2))*nit
    return np.where(im>.85,.85+.15*np.tanh((im-.85)/.15),im)
def esc(im,y0,y1,a):return im*(1-a*np.clip((yy-y0)/(y1-y0),0,1)**1.3)[...,None]
def cabe(t,f,L,w=None,mx=900):
    s=mx
    while s>20:
        b=_f(f,s,w).getbbox(t)
        if b[2]-b[0]<=L:return s
        s-=2
def txt(im,t,f,s,x,y,c,w=None,al='e',som=.75,caixa=None,pad=(34,24)):   # y = linha de base
    ft=_f(f,s,w);b=ft.getbbox(t,anchor='ls');x0=x-b[0] if al=='e' else x-(b[0]+b[2])/2
    A=Image.new('L',(W,H),0);ImageDraw.Draw(A).text((x0,y),t,font=ft,fill=255,anchor='ls');a=np.asarray(A,'f4')[...,None]/255
    if caixa:
        B=Image.new('L',(W*2,H*2),0);ImageDraw.Draw(B).rounded_rectangle([2*(x0+b[0]-pad[0]),2*(y+b[1]-pad[1]),2*(x0+b[2]+pad[0]),2*(y+b[3]+pad[1])],28,fill=255);B=np.asarray(B.resize((W,H),3),'f4')[...,None]/255
        so=cv2.GaussianBlur(B,(0,0),18)[...,None];im=im*(1-so*.45);im=im*(1-B)+hx(caixa)*B
    elif som:so=np.clip(cv2.GaussianBlur(a[...,0],(0,0),16)*1.5,0,1)[...,None];im=im*(1-som*so);so=cv2.GaussianBlur(np.roll(a[...,0],5,0),(0,0),4)[...,None];im=im*(1-.45*so)
    return im*(1-a)+hx(c)*a
def hx(c):return np.float32([int(c[i:i+2],16) for i in (5,3,1)])/255
def selo(im,t,y=1570):
    ft=_f(D+'of/mon.ttf',30,700);b=ft.getbbox(t,anchor='ls');l=b[2]-b[0];B=Image.new('L',(W,H),0);ImageDraw.Draw(B).rounded_rectangle([W/2-l/2-24,y-38,W/2+l/2+24,y+18],28,fill=255);B=np.asarray(B,'f4')[...,None]/255
    return txt(im*(1-B*.72),t,D+'of/mon.ttf',30,W/2,y,'#FFFFFF',700,'c',0)
def sai(im,n):im=im+np.random.default_rng(1).normal(0,.006,(H,W,1)).astype('f4');cv2.imwrite(D+'cp/s_'+n+'.png',np.uint8(np.clip(im,0,1)*255+.5))
AR=D+'of/arq.ttf';AN=D+'cp/anton.ttf';PF=D+'sc/pf.ttf';PI=D+'sc/pfi.ttf'
if __name__=='__main__':
    print(ImageFont.truetype(AR,50).get_variation_axes())
    # 1 oficina
    im=tom(le('of_300.png',-40,-60,1.10),1.42,.66,1.15,.4);im=esc(im,1000,1420,.55)
    im=txt(im,'DÁ PRA',AR,150,76,1215,'#F5F5F0',[900,72]);s=cabe('CONFIAR?',AR,930,[900,72]);im=txt(im,'CONFIAR?',AR,s,76,1235+int(s*.70),'#FF5A1F',[900,72]);sai(selo(im,'projeto demonstrativo • marca fictícia'),'oficina_a')
    im=tom(le('of_425.png',-70,-10,1.12),1.2,.80,1.1,.3);im=txt(im,'DÁ PRA',AR,130,76,395,'#F5F5F0',[900,72]);im=txt(im,'CONFIAR?',AR,int(s*.86),76,410+int(s*.86*.70),'#FF5A1F',[900,72]);sai(selo(im,'projeto demonstrativo • marca fictícia'),'oficina_b')
    # 2 estética
    A=tom(le('pc_A.png'),.92,1.,.8,.2);B=tom(le('pc_B.png'),1.12,.88,1.15,.4);d=(xx*.97+yy*.24)-690;m=np.clip(d/3+.5,0,1)[...,None];im=A*(1-m)+B*m;im=im+(np.exp(-(d/7)**2)*.9+np.exp(-(d/50)**2)*.30)[...,None]*np.float32([1.05,.72,.9])
    im=esc(im,1020,1420,.62);s=cabe('BRILHO',AR,930,[900,100]);im=txt(im,'ANTES',AR,64,76,372,'#FFFFFF',[800,100],caixa='#0B0A10');im=txt(im,'DEPOIS',AR,64,1004-_f(AR,64,[800,100]).getlength('DEPOIS'),372,'#FFFFFF',[800,100],caixa='#7A36FF')
    im=txt(im,'BRILHO',AR,s,76,1470,'#FFFFFF',[900,100]);sai(selo(im,'projeto demonstrativo • antes e depois simulado'),'estetica')
    # 3 barbearia
    q=cv2.imread(D+'cp/ba.png');r=q[1022:1060];mk=np.uint8((r.max(2).astype(int)-cv2.medianBlur(r,15).max(2)>14)*255);mk=cv2.dilate(mk,np.ones((5,5)));mk[:,:130]=0;mk[:,590:]=0;q[1022:1060]=cv2.inpaint(r,mk,5,cv2.INPAINT_TELEA);cv2.imwrite(D+'cp/ba2.png',q)
    im=tom(le('ba2.png',0,-190,1.0),1.25,.68,1.02,.35);Y=(im@np.float32([.114,.587,.299]))[...,None];k_=np.clip(1.5-Y/.42,0,1);im=im*(1-k_*.92)+Y*np.float32([.93,.98,1.05])*k_*.92;im=esc(im,1080,1330,.80);im=esc(im,1600,1740,.97);im=txt(im,'BARBA',AN,300,68,1452,'#F5F5F0');im=txt(im,'SEXTA, 18H.',AN,92,72,1572,'#FFBF5E');sai(selo(im,'projeto demonstrativo',1640),'barbearia')
    # 4 salão
    im=tom(le('sa.png',0,-125,1.0),1.0,.95,1.,.25);im=esc(im,1000,1320,.72);im=esc(im,1640,1790,.95);im=txt(im,'De volta à sua',PF,92,76,1218,'#FBF3E8',700);im=txt(im,'luz.',PI,370,64,1536,'#F6C47F',800);sai(selo(im,'projeto demonstrativo • marca fictícia',1606),'salao')
