# linha do tempo do 1A: 30 qps, 14 quadros por batida (128,57 BPM), 45 batidas = 630 quadros
import numpy as np
B=14; N=45*B
def rampa(n,a,b,k=0.0,p=.5):
    """n quadros de saída indo do quadro a ao b da fonte; k>0 = rápido-lento-rápido, k<0 = lento no início e no fim"""
    t=np.linspace(0,1,n); v=1+k*np.cos(2*np.pi*t); s=np.cumsum(v); s=(s-s[0])/(s[-1]-s[0]); return a+(b-a)*s
 
C=[ # nome, clipe, batida inicial, batidas, mapa de quadros da fonte, recorte (x,w) na fonte p/ ampliar
 ('fita','6159283',0,3,rampa(3*B,14,60,.5),(560,860)),
 ('risco1','6157863',3,3,rampa(3*B,0,70,.6),(520,760)),
 ('risco2','6157863',6,3,rampa(3*B,120,172,.3),(380,680)),
 ('espuma','6872477',9,3,rampa(3*B,30,92,.6),None),
 ('pincel','6872065',12,3,rampa(3*B,196,262,.5),None),
 ('pano','6872093',15,2,rampa(2*B,2,46,.3),None),
 ('poli','6157906',17,4,rampa(4*B,20,140,.7),(640,900)),
 ('dentro1','../pf/12370189',21,2,rampa(2*B,110,136,.2),(0,690)),
 ('dentro2','../pf/12370189',23,1,rampa(B,148,156,.0),(0,720)),
 ('puxa',None,24,2,None,None),
 ('revela',None,26,9,None,None),
 ('carro','6157781',35,2,rampa(2*B,150,330,.8),(330,560)),
 ('farol','6872069',37,2,rampa(2*B,290,365,.6),None),
 ('final','6873503',39,6,rampa(6*B,20,170,.0),None)]
