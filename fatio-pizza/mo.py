import skia,math,random,cv2,numpy as np,os,sys,functools
B=os.path.dirname(os.path.abspath(__file__))+'/';W,H,FPS,DUR=1080,1920,30,23.7
RED,YEL,CRE,GRE,WIN,ORA=0xFFD8261C,0xFFFFBE2B,0xFFFFF1DA,0xFF0B6B3E,0xFF330A0E,0xFFFF6A1F
DK={RED:0xFFA8130F,YEL:0xFFF59A0A,CRE:0xFFF3DCB6,GRE:0xFF054A2A,WIN:0xFF1B0407,ORA:0xFFD94A08}
CX,CY=540,905
TF=skia.Typeface.MakeFromFile(B+'fonts/titan-one-400.ttf');TP=skia.Typeface.MakeFromFile(B+'fonts/poppins-800.ttf')
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def eo(x,p=4):return 1-(1-cl(x))**p
def ei(x,p=3):return cl(x)**p
def eio(x,p=3):x=cl(x);return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def back(x,s=1.9):x=cl(x)-1;return 1+(s+1)*x**3+s*x*x
def pr(t,a,b):return cl((t-a)/(b-a))
def lerp(a,b,k):return a+(b-a)*k
def P(col,a=1.,**k):
  p=skia.Paint(AntiAlias=True,Color=col);p.setAlphaf(cl(a)*(col>>24)/255)
  if k.get('stroke'):p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(k['stroke']);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
  if k.get('blur'):p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,k['blur']))
  return p
SM=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def raw(a):
  a=np.ascontiguousarray(a);return skia.Image.MakeRasterCopy(skia.Pixmap(skia.ImageInfo.Make(a.shape[1],a.shape[0],skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),a,a.strides[0]))
def real(p):return p[:-3]+'webp' if p.endswith('.png') and not os.path.exists(B+p) else p   # quadros 3D salvos em webp
@functools.lru_cache(40)
def img(p):
  p=real(p)
  if not os.path.exists(B+p):raise FileNotFoundError(p)
  if '/pepp/' in p or 'pepphi' in p or 's_pepp' in p: # realce: queijo mais dourado, pepperoni mais vivo
    a=cv2.imread(B+p,-1);
    if a is None:raise FileNotFoundError(p)
    f=(a[...,:3]/255.)**.80;l=f.mean(2,keepdims=True);f=np.clip(l+(f-l)*1.28,0,1);f=np.clip(.5+(f-.5)*1.12,0,1)*[.94,1.02,1.10];m=a[...,3:]/255.;a[...,:3]=(f.clip(0,1)*m*255).astype(np.uint8);i=raw(a)
  else:i=skia.Image.open(B+p)
  if i is None:raise FileNotFoundError(p)
  return i.withDefaultMipmaps() if hasattr(i,'withDefaultMipmaps') else i
def seq(d,i,n):
  i=int(cl(round(i),0,n-1))
  while i>0 and not any(os.path.exists(f'{B}r3/{d}/{i:03d}.{x}') for x in('png','webp')):i-=1   # rascunho: usa o mais próximo pronto
  while True:
    try:return img(f'r3/{d}/{i:03d}.png')
    except Exception:
      if i<=0:raise
      i-=1
def pic(c,im,x,y,s=1.,rot=0,a=1.,tint=None,ta=1.,sx=1.,sy=1.,sil=False):
  c.save();c.translate(x,y);c.rotate(rot);c.scale(s*sx,s*sy);p=P(0xFF000000,a)
  if tint is not None and int(255*cl(ta))>0:p.setColorFilter(skia.ColorFilters.Blend(skia.ColorSetA(tint,int(255*cl(ta))),skia.BlendMode.kSrcIn if sil else skia.BlendMode.kSrcATop))
  c.drawImage(im,-im.width()/2,-im.height()/2,SM,p);c.restore()
def shadow(c,x,y,rx,ry,a=.3,col=0xFF200000,b=38):
  c.drawOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),P(col,a,blur=b))
def bg(c,col):
  p=skia.Paint(Dither=True,Shader=skia.GradientShader.MakeRadial((CX,CY),1250,[col,col,DK[col]],[0,.32,1]));c.drawRect(skia.Rect.MakeWH(W,H),p)
# ---------- tipografia
@functools.lru_cache(999)
def font(s,tf=0):f=skia.Font([TF,TP][tf],s);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);return f
def tw(s,z,tf=0):return font(z,tf).measureText(s)
def text(c,s,x,y,z,paint,tf=0,al=.5):c.drawString(s,x-tw(s,z,tf)*al,y,font(z,tf),paint)
def fit(s,mx=960,big=212):return min(big,big*mx/tw(s,big))
def rows(c,t,t0,t1,top,bot,col,out=None,mid=None,only=None,low=False):
  """letreiro: frase inteira legível no pouso, repetida para fora da tela; contorno nas linhas entre elas"""
  if t<t0-.01 or t>t1+.22:return
  out=out if out is not None else col;mid=mid or (top+' '+bot)
  L=[(150,mid,0,-1,.10),(395,top,1,1,0),(640,mid,0,-1,.13),(CY+62,mid,2,1,.05),(1215,mid,0,1,.15),(1500,bot,1,-1,.07),(1745,mid,0,1,.18)]
  if low:L=[(1290,top,1,1,0),(1500,bot,1,-1,.06),(1690,mid,0,1,.12),(1840,mid,0,-1,.16)]
  for y,s,k,d,dl in L:
    if only=='bot' and y!=1500 or only=='top' and y==1500:continue
    x=t-t0-dl
    if x<=0:continue
    e=eo(x/.42,4);o=ei(pr(t,t1-.02,t1+.2),2);a=cl(x/.13)*(1-pr(t,t1+.02,t1+.2))
    z=fit(s) if k==1 else 150;unit=tw(s+'  •  ',z);off=d*(-(1-e)*900+o*700)+d*(x*16)
    if k==1:off-=d*8
    p=P(col,a) if k else P(out,a*.42,stroke=2.6)
    if k==1 and y>1000:yy=y+z*.12
    else:yy=y+z*.36-(z*.0)
    w=tw(s,z);x0=CX-w/2+off;n0=-int((x0+unit)//unit)-1
    for i in range(n0,n0+int(W/unit)+4):
      X=x0+i*unit
      if X>W or X+unit<0:continue
      c.drawString(s+'  •',X,yy,font(z),p)
def pill(c,t,t0,t1,x,y,s,icon=None,bgc=CRE,fg=WIN,z=50):
  if t<t0 or t>t1+.15:return
  k=back((t-t0)/.32)*(1-ei(pr(t,t1,t1+.14)));w=tw(s,z,1)+ (150 if icon else 90);h=z*2.0;r=h/2
  if k<=0.02:return
  c.save();c.translate(x,y);c.scale(k,k);rr=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),r,r)
  c.save();c.translate(0,10);c.drawRRect(rr,P(0xFF200000,.28,blur=14));c.restore();c.drawRRect(rr,P(bgc))
  if icon:
    c.save();c.clipPath(skia.Path().addCircle(-w/2+r,0,r-9),True);c.drawColor(YEL);im,sc,ro=icon;pic(c,im,-w/2+r,0,sc,ro+20*math.sin(t*2));c.restore();text(c,s,-w/2+2*r+10,z*.36,z,P(fg),1,0)
  else:text(c,s,0,z*.36,z,P(fg),1)
  c.restore()
def burst(c,t,t0,x,y,cols,R=520,n=16,seed=1,sz=1.,life=.95):
  """pétalas que viram respingos"""
  u=t-t0
  if u<0 or u>life:return
  g=random.Random(seed)
  for i in range(n*2):
    a=2*math.pi*(i+g.uniform(-.25,.25))/(n*2);v=g.uniform(.55,1.15);d=R*v*eo(u/.55,3.2);ln=(1-eo(u/.4,2))*230*v*sz+16*sz*g.uniform(.6,1.5);wd=(30*(1-eo(u/.5,2))+13*g.uniform(.6,1.4))*sz*cl(u/.05)
    k=1-ei(pr(u,life*.5,life),2);px=x+math.cos(a)*d;py=y+math.sin(a)*d+520*u*u*.55
    c.save();c.translate(px,py);c.rotate(math.degrees(a)+u*60*(i%3-1));c.drawOval(skia.Rect.MakeLTRB(-ln/2*k,-wd/2*k,ln/2*k,wd/2*k),P(cols[i%len(cols)]));c.restore()
@functools.lru_cache(20)
def outline(p):
  a=cv2.imread(B+real(p),-1)[...,3];a=cv2.GaussianBlur(a,(0,0),5);cs,_=cv2.findContours((a>120).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);k=max(cs,key=cv2.contourArea)[::6,0].astype(float)-[a.shape[1]/2,a.shape[0]/2]
  q=skia.Path();q.addPoly([skia.Point(*map(float,v)) for v in k],True);return q
def echo(c,t,t0,path,x,y,s,cols,dur=.42,mid=None):
  """silhueta em eco: cada cor cresce atrás da outra; a última vira o fundo novo"""
  for i,col in enumerate(cols):
    u=(t-t0-i*.055)/dur
    if u<=0:continue
    k=s*(1+3.6*ei(u,2.1)+.10*cl(u*6))
    if u>=1:bg(c,col);continue
    c.save();c.translate(x,y);c.scale(k,k);q=skia.Path(path);c.clipPath(q,True);c.scale(1/k,1/k);c.translate(-x,-y);bg(c,col);c.restore()
def wipe(c,t,t0,cols,x=CX,y=CY,dur=.34,gap=.07):
  for i,col in enumerate(cols):
    u=(t-t0-i*gap)/dur
    if u<=0:continue
    if u>=1:bg(c,col);continue
    c.save();c.clipPath(skia.Path().addCircle(x,y,1130*ei(u,1.8)),True);bg(c,col);c.restore()
def wdone(t,t0,n,dur=.34,gap=.07):return t>=t0+(n-1)*gap+dur
# ---------- pizza em camadas
LY=['dough','sauce','cheese','pepl','basil'];Z=[0,.035,.055,.10,.115]
def lay(c,t,idx,x,y,s,gap,dy=(0,)*5,tint=None,ta=(0,)*5,sx=1.,a=(1,)*5,dim=None):
  for i,k in enumerate(LY):
    if a[i]<=0:continue
    yy=y+((2-i)*gap-Z[i]*377)*s+dy[i];im=seq(k,idx,168)
    if tint:
      if ta[i]<1:pic(c,im,x,yy,s*(1+.05*(1-dim[i]*2.2) if dim and max(dim)>.02 else 1),a=a[i],sx=sx,tint=0xFFB81A12,ta=dim[i] if dim else 0)
      if ta[i]>0:pic(c,im,x,yy,s,a=a[i]*ta[i],tint=tint[i],sil=True,sx=sx)
    else:pic(c,im,x,yy,s,a=a[i],sx=sx)
SC=[YEL,RED,CRE,RED,GRE]
BC=[GRE,YEL,RED,CRE,WIN,YEL,RED,GRE,YEL,WIN,RED]
def bands(c,t,tin,tout,mode='txt'):
  """camadas esticam e viram faixas da marca; depois deslizam alternadas revelando a próxima cena"""
  if t<tin or t>tout+.42:return
  g=eo((t-tin)/.2,3);bh=196;fg={GRE:YEL,YEL:RED,RED:YEL,CRE:RED,WIN:YEL}
  c.save();c.translate(CX,H/2);c.rotate(-7)
  for i,b in enumerate(BC):
    y=(i-5)*bh;d=1 if i%2 else -1;o=ei((t-tout-.018*abs(i-5))/.3,2.4)*1700*d;h=bh*g+2
    if abs(o)>1650:continue
    c.save();c.translate(o,y);c.clipRect(skia.Rect.MakeLTRB(-820,-h/2,820,h/2),True);c.drawColor(b);mv=d*(t-tin)*130-d*(1-g)*500
    if mode=='txt':
      s='FATIÔ  •  ';u=tw(s,142);[c.drawString(s,-900+j*u+(mv+i*170)%u-u,52,font(142),P(fg[b])) for j in range(6)]
    else:
      for j in range(13):slice_ic(c,-1000+j*165+(mv+i*60)%165,4,62,fg[b],b,18*math.sin(t*7+j+i))
    c.restore()
  c.restore()
def slp(r):
  q=skia.Path();q.moveTo(0,r);q.lineTo(-r*.82,-r*.55);q.quadTo(0,-r*1.12,r*.82,-r*.55);q.close();return q
def slice_ic(c,x,y,r,col,hole,rot=0):
  c.save();c.translate(x,y);c.rotate(rot);c.drawPath(slp(r),P(col));c.drawPath(slp(r),P(col,1,stroke=r*.16))
  q=skia.Path();q.moveTo(-r*.74,-r*.40);q.quadTo(0,-r*.86,r*.74,-r*.40);c.drawPath(q,P(hole,1,stroke=r*.12))
  for a,b,k in((-.22,-.22,.15),(.26,-.12,.14),(-.0,.32,.13)):c.drawCircle(a*r,b*r,k*r,P(hole))
  c.restore()
# ---------- detalhes
def spark(c,x,y,r,col,a=1,rot=0):
  c.save();c.translate(x,y);c.rotate(rot);q=skia.Path();q.moveTo(0,-r)
  for i in range(4):q.quadTo(0,0,*[(r,0),(0,r),(-r,0),(0,-r)][i])
  c.drawPath(q,P(col,a));c.restore()
def flame(c,x,y,r,col,a=1,rot=0):
  c.save();c.translate(x,y);c.rotate(rot);q=skia.Path();q.moveTo(0,-r*1.2);q.cubicTo(r*.2,-r*.5,r*.95,-r*.2,r*.8,r*.4);q.cubicTo(r*.7,r*1.1,-r*.7,r*1.1,-r*.8,r*.4);q.cubicTo(-r*.85,0,-r*.5,-r*.2,-r*.45,-r*.55);q.cubicTo(-r*.2,-r*.4,-r*.05,-r*.7,0,-r*1.2);q.close();c.drawPath(q,P(col,a,stroke=r*.2));c.restore()
def wave(c,x,y,r,col,a=1,rot=0):
  c.save();c.translate(x,y);c.rotate(rot)
  for j in(-.45,.0,.45):
    q=skia.Path();q.moveTo(-r,j*r*1.3);[q.quadTo(-r+r*(k+.25)*.66+.0,j*r*1.3+(-1)**k*r*.32,-r+r*(k+.75)*.66,j*r*1.3) for k in range(3)];c.drawPath(q,P(col,a,stroke=r*.17))
  c.restore()
def icons(c,t,t0,t1,col,L):
  for i,(f,x,y,r) in enumerate(L):
    k=back((t-t0-i*.07)/.3)*(1-pr(t,t1,t1+.12))
    if t>t0+i*.07 and k>0:f(c,x,y+7*math.sin(t*3+i),r*k,col,1,12*math.sin(t*4+i*2))
def fly(c,t,t0,t1,items):
  """ingredientes reais voando em profundidade (frente desfocada)"""
  for i,(p,x,y,s,rot,vx,vy,bl) in enumerate(items):
    u=t-t0-i*.03
    if u<0 or t>t1+.3:continue
    e=eo(u/.6,4);o=ei(pr(t,t1,t1+.3),2);X=lerp(CX,x,e)+vx*u+(x-CX)*1.2*o;Y=lerp(CY,y,e)+vy*u+(y-CY)*1.2*o;im=bimg(p,bl);pic(c,im,X,Y,s*back(u/.35),rot+u*40*(1 if i%2 else -1))
@functools.lru_cache(40)
def bimg(p,b):
  a=cv2.imread(B+p,-1).astype(np.float32)
  if a.shape[2]==3:
    h,w=a.shape[:2];yy,xx=np.mgrid[0:h,0:w];d=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2));a=np.dstack([a,255*np.clip((.93-d)*60,0,1)])
  if 'tom.png' in p:f=(a[...,:3]/255)**.95;l=f.mean(2,keepdims=True);a[...,:3]=np.clip(l+(f-l)*1.45,0,1)*[185,205,265]
  k=420/max(a.shape[:2]);a[...,:3]*=a[...,3:]/255;a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);a=cv2.copyMakeBorder(a,60,60,60,60,cv2.BORDER_CONSTANT)
  if b:a=cv2.GaussianBlur(a,(0,0),b)
  a[...,:3]=np.minimum(a[...,:3]*np.array([.95,1.03,1.05]),a[...,3:]);a=np.ascontiguousarray(a.clip(0,255).astype(np.uint8));return skia.Image.fromarray(a,colorType=skia.kBGRA_8888_ColorType,copy=True) if 0 else skia.Image.MakeRasterCopy(skia.Pixmap(skia.ImageInfo.Make(a.shape[1],a.shape[0],skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),a,a.strides[0]))
def ring(c,s,r,z,rot,col,a=1.,tf=0):
  f=font(z,tf);one=s+'  •  ';n=max(1,round(2*math.pi*r/f.measureText(one)));full=one*n;ws=f.getWidths(f.textToGlyphs(full));k=2*math.pi*r/sum(ws);x=0;p=P(col,a)
  for ch,w in zip(full,ws):
    c.save();c.translate(CX,CY);c.rotate(rot+math.degrees((x+w/2)*k/r));c.drawString(ch,-w/2,-r,f,p);c.restore();x+=w
