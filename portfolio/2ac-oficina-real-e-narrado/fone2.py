# conversa da oficina na tela do celular (mesma mão do 1C, rastreada)
import sys;a_=sys.argv;sys.argv=['x','x','0'];from monta import *;import monta;sys.argv=a_
_f=monta._f;F_=Image.open('../of/peca.jpg').convert('RGB');OR=(255,74,28);PT=(22,24,29);CZ=(120,116,110)
def tela2(f):
    k=f-935;w,h=600,1480;im=Image.new('RGB',(w,h),(238,233,225));d=ImageDraw.Draw(im);sc=int(150*sai((k-65)/12))
    def bal(x0,y0,x1,y1,k,c=(255,255,255),ld=0):
        y0-=sc;y1-=sc;q=max(0,mola(k/9,2.,6) if k<14 else 1);ax=x1 if ld else x0;r=(ax+(x0-ax)*q,y1+(y0-y1)*q,ax+(x1-ax)*q,y1);d.rounded_rectangle(r,26*q,fill=c);return r,q
    if k>=12:
        r,q=bal(28,206,470,276,k-12)
        if q>.8:d.text((54,241-sc),'Diagnóstico do freio:',PT,font=_f(33,700),anchor='lm')
    if k>=47:
        r,q=bal(28,290,470,620,k-47)
        if r[2]-r[0]>60:g=F_.resize((max(1,int(r[2]-r[0]-18*q)),max(1,int((r[3]-r[1])*.80-10))));mk=Image.new('L',g.size,0);ImageDraw.Draw(mk).rounded_rectangle((0,0,*g.size),18,fill=255);im.paste(g,(int(r[0]+9*q),int(r[1]+9*q)),mk)
        if q>.8:d.text((54,588-sc),'Pastilha no fim',PT,font=_f(33,800),anchor='lm')
    if k>=66:
        r,q=bal(28,636,540,936,k-66)
        if q>.8:
            d.text((56,676-sc),'ORÇAMENTO',OR,font=_f(34,800),anchor='lm')
            for i,t in enumerate(('Jogo de pastilhas','Mão de obra')):
                Y=728+i*48-sc;d.ellipse((56,Y-9,74,Y+9),fill=PT);d.text((90,Y),t,PT,font=_f(32,600),anchor='lm')
            ap=k>=148;pr=.94 if 144<=k<149 else 1.;bw,bh=440*pr,86*pr;cx,cy=284,858-sc;d.rounded_rectangle((cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2),24,fill=(28,150,84) if ap else OR);d.text((cx+(20 if ap else 0),cy),'APROVADO' if ap else 'APROVAR',(255,255,255),font=_f(38,800),anchor='mm')
            if ap:x=cx-142;d.line([(x-16,cy),(x-5,cy+13),(x+17,cy-15)],fill=(255,255,255),width=8,joint='curve')
            u=(k-148)/14
            if 0<=u<1:R=40+u*150;d.ellipse((cx+60-R,cy-R,cx+60+R,cy+R),outline=(255,255,255),width=int(7*(1-u))+1)
    d.rectangle((0,0,w,176),fill=(250,248,245));d.line((0,176,w,176),fill=(222,215,205),width=2);d.regular_polygon((66,124,40),6,rotation=30,fill=OR);d.ellipse((54,112,78,136),fill=(255,255,255));d.text((122,110),'Oficina Ponto Certo',PT,font=_f(31,800),anchor='lm');d.text((122,146),'online',OR,font=_f(24,600),anchor='lm')
    d.rounded_rectangle((24,1330,576,1404),37,fill=(255,255,255));return np.float32(np.asarray(im)[...,::-1])/255
monta.tela=tela2;_c=monta.cena
def cena_(n,k,z=1.,cx=.5,cy=.5,*a,**w):return _c(n,k,z*(1.12+.26*sai((k-4)/40)+.05*k/170),.455,.288,*a,**w)
monta.cena=cena_
if __name__=='__main__':
    os.makedirs('../of/ex/fone2',exist_ok=True)
    for k in([int(x) for x in sys.argv[1:]] if sys.argv[1]!='p' else range(int(sys.argv[2]),171,int(sys.argv[3]))):
        o=f'../of/ex/fone2/{k:04d}.jpg'
        if not(sys.argv[1]=='p' and os.path.exists(o)):cv2.imwrite(o,np.uint8(np.clip(fone(935+k)[0],0,1)*255),[1,96])
