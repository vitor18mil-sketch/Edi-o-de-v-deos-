import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F=lambda n,t:ImageFont.truetype(f'../bm/fo/{n}.ttf',t);SE='instrument-serif-400-normal';SI='instrument-serif-400-italic';IN='inter-tight-500-normal'
h=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
# tema: titulo em 2 linhas, cor do texto antes, cor da 2a linha depois, paleta (nome,cor)x3, y do titulo
T=dict(poltrona=(('Fica mais','um pouco.'),'#6b2618','#0b46d6',(('Pêssego','#e9a878'),('Telha','#7c3022'),('Azul','#0b46d6')),250,'#6b2618'),
navio=(('Longe','daqui.'),'#12265c','#e8132f',(('Areia','#e7bd92'),('Índigo','#142a66'),('Carmim','#e8132f')),236,'#12265c'),
carro=(('Ainda não','é a hora.'),'#d9f3ee','#ff7a35',(('Petróleo','#0d7f7b'),('Marinho','#132b6e'),('Laranja','#ff5a1c')),236,'#d9f3ee'),
leao=(('Sem pedir','licença.'),'#d5e6de','#ffc247',(('Vinho','#8a1f24'),('Sálvia','#b4cdc2'),('Ouro','#ffb52e')),220,'#f3e7dc'),
marca=(('Preto e branco','resolve.'),'#f5f5f0','#f5f5f0',(('Preto','#0b0a10'),('Branco','#f5f5f0'),('Roxo','#7a36ff')),0,'#f5f5f0'))
def monta(t,k,D='fi'):
    i=cv2.cvtColor(cv2.imread(f'{D}/{t}{k}.png'),cv2.COLOR_BGR2RGB);im=Image.fromarray(i).convert('RGB').resize((1080,1920));g=ImageDraw.Draw(im);tt,c0,c1,P,y,cp=T[t]
    if t!='marca':
        f=F(SE,176);fi=F(SI,176)
        for n,(x,q) in enumerate(zip(tt,(c0,c1 if k else c0))):
            ft=fi if n else f;w=g.textlength(x,font=ft);g.text(((1080-w)/2,y+n*150+38),x,font=ft,fill=h(q))
    else:
        L=Image.open('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-escuro.png').convert('RGBA');L=L.crop((127,105,1858,315));w=560;L=L.resize((w,round(210*w/1731)),Image.LANCZOS)
        if not k:a=np.array(L);a[:,:int(w*.255),3]=0;L=Image.fromarray(a);px=int((1080-w)/2-w*.13)
        else:px=(1080-w)//2
        yl=868-L.height//2
        if k:
            gl=Image.new('RGBA',im.size,(0,0,0,0));gl.paste(L,(px,yl),L);b=np.asarray(gl.filter(ImageFilter.GaussianBlur(24)),'f4')/255;a=np.asarray(im,'f4')/255+b[...,:3]*b[...,3:]*.8;im=Image.fromarray((a.clip(0,1)*255).astype('u1'));g=ImageDraw.Draw(im)
        im.paste(L,(px,yl),L)
    # conta das cores: circulo + circulo (+ circulo)
    f=F(IN,38);n=3 if k else 2;r=30;W=[r*2+16+g.textlength(P[j][0],font=f) for j in range(3)];vao=46;tot=sum(W[:n])+vao*(n-1);x=(1080-tot)/2;yy=262 if t!='marca' else 1400
    S=4;o=Image.new('RGBA',(1080*S,120*S),(0,0,0,0));q=ImageDraw.Draw(o);xs=[]
    for j in range(n):
        q.ellipse(((x)*S,(60-r)*S,(x+2*r)*S,(60+r)*S),fill=h(P[j][1])+(255,),outline=h(cp)+(255,),width=2*S+S//2);xs.append(x);x+=W[j]+vao
    o=o.resize((1080,120),Image.LANCZOS);im.paste(o,(0,yy-60),o)
    for j in range(n):g.text((xs[j]+2*r+14,yy),P[j][0],font=f,fill=h(cp),anchor='lm')
    return im
if __name__=='__main__':
    D=sys.argv[1];ts=[t for t in T]
    par=[]
    for t in ts:
        a,b=monta(t,0,D),monta(t,1,D);a.save(f'{D}/L_{t}0.png');b.save(f'{D}/L_{t}1.png');par.append(np.hstack([np.asarray(a),np.full((1920,24,3),12,'u1'),np.asarray(b)]))
    for t,p in zip(ts,par):Image.fromarray(p).save(f'{D}/P_{t}.jpg',quality=93)
    q=[cv2.resize(p,None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA) for p in par];Image.fromarray(np.hstack(q)).save(f'{D}/T.png')
