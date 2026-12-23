from mo import *
SRC='src/cut'
T0='r3/s_';M=[330,360]
def pz(k,v=0):return img(f'r3/s_{k}/{v:03d}.png')
OUT={k:f'r3/s_{k}/000.png' for k in('pepp','oliv','burr','toma')}
LEAF=[('tex/leaf1.png',150,560,.62,20,-20,-26,0),('tex/leaf2.png',935,610,.55,-40,18,-20,0),('tex/leaf3.png',975,1330,.6,70,20,20,5),('tex/leaf1.png',120,1240,.70,150,-24,18,3),('tex/leaf2.png',560,470,.42,200,0,-24,2),('tex/leaf3.png',1000,960,.45,10,26,0,2)]
TOM=[('tex/tom.png',175,1190,.62,20,-22,16,0),('tex/tom.png',925,560,.56,-30,18,-24,0),('tex/tom.png',1050,1165,.85,60,22,22,7),('tex/tom.png',90,620,.42,10,-22,-14,2)]
PEP=[('tex/pp0.png',150,600,.55,20,-20,-24,0),('tex/pp4.png',940,1230,.66,80,22,20,3),('tex/pp0.png',950,560,.42,40,20,-22,2),('tex/pp4.png',110,1260,.86,10,-26,24,7)]
def pop_pizza(c,im,t,t0,x,y,s,rot=0,tint=None,sh=.34):
  k=back((t-t0)/.34,1.4)
  if t<t0:return
  shadow(c,x,y+200*s,430*s*k,250*s*k,sh);pic(c,im,x,y,s*lerp(.72,1,k),rot,tint=tint,ta=(1-pr(t,t0+.02,t0+.17)) if tint else 0)
def frame(c,t):
  # ============ 1 · SAIU DO FORNO / HOJE TEM PIZZA
  if t<2.72:
    if t<2.3:
      bg(c,RED);rows(c,t,-.95,1.0,'SAIU DO','FORNO!',YEL);rows(c,t,1.04,2.2,'HOJE TEM','PIZZA!',CRE,YEL)
      if t<1.62:
        gap=158*(1-eio(pr(t,.10,.44),3));q=pr(t,.44,.80);sq=1-.09*math.sin(q*math.pi*2)*(1-q);gap+=9*math.sin(q*math.pi*2)*(1-q);x=CX;s=lerp(.84,.93,eio(pr(t,.10,.44)))+.02*t
        shadow(c,x,CY+230+gap*1.6,390,170,.36*(1-gap/300));burst(c,t,.43,x,CY,[YEL,CRE,GRE,ORA],620,15,3,1.15)
        lay(c,t,t*30,x,CY,s*(2-sq),gap,(0,)*5);burst(c,t,1.05,x,CY-20,[CRE,YEL,GRE],560,11,8,.8);icons(c,t,.62,1.5,CRE,[(flame,150,1120,44),(spark,945,700,52),(wave,935,1130,46)])
      else:
        u=pr(t,1.62,2.02);g=235*eo(u/.7,3);k=ei(pr(t,1.86,2.06),2);cu=pr(t,1.74,1.86);lay(c,t,t*30,CX,CY,.95*(1+.12*k),g*(1+.5*k),tint=SC,ta=[cu]*5,sx=1+2.4*k)
    bands(c,t,1.96,2.30)
  # ============ 2 · QUAL E A SUA?  (troca rapida de sabores)
  E1,E2,E3=2.72,3.02,3.32
  if 2.3<=t<3.80:
    c.save()
    if t<2.75:
      # por baixo das faixas
      c.saveLayer(None,None);bg(c,WIN);rows(c,t,2.28,3.35,'QUAL É','A SUA?',YEL);pop_pizza(c,pz('pepp'),t,2.36,CX,CY,.98,-18+40*(t-2.36));c.restore();bands(c,t,1.96,2.30)
    else:
      bg(c,WIN)
    for E,cols,k,tn,r in((E1,[RED,YEL,GRE],'oliv',YEL,10),(E2,[CRE,WIN,RED],'burr',CRE,-14)):
      if t>=E:
        echo(c,t,E,outline(OUT['pepp']),CX,CY,.98,cols,.30)
    if t>=E3:echo(c,t,E3,outline(OUT['pepp']),CX,CY,.98,[YEL,GRE,CRE],.34)
    if t>=E1-.03:
      rows(c,t,2.28,3.35,'QUAL É','A SUA?',YEL)
      if t<E1:pop_pizza(c,pz('pepp'),t,2.36,CX,CY,.98,-18+40*(t-2.36))
      elif t<E2:pop_pizza(c,pz('oliv'),t,E1,CX,CY,.98,10+40*(t-E1),GRE)
      elif t<E3:pop_pizza(c,pz('burr'),t,E2,CX,CY,.98,-14+40*(t-E2),RED)
      if E1<=t<E2+.3:burst(c,t,E1,CX,CY,[YEL,CRE,RED],560,10,5,.9,.6)
      if E2<=t:burst(c,t,E2,CX,CY,[CRE,YEL,GRE],560,10,6,.9,.6)
    c.restore()
  # ============ 3 · CLASSICO / MARGUERITA
  if 3.32<=t<7.05:
    if t>=3.80:bg(c,CRE)
    rows(c,t,3.44,4.60,'PRA QUEM AMA','UM CLÁSSICO',RED);rows(c,t,4.64,6.92,'MARGUERITA','MARGUERITA',GRE,RED,'MARGUERITA',only='top');rows(c,t,4.64,5.38,'MARGUERITA','MARGUERITA',GRE,only='bot');rows(c,t,5.42,6.04,'','TOMATE',RED,only='bot');rows(c,t,6.08,6.92,'','MANJERICÃO',GRE,only='bot')
    i=(t-3.32)*30;im=seq('marg',i,118);e=eo((t-3.32)/.5,3);p=1+.07*math.exp(-9*max(0,t-4.68))*(t>4.68)+.03*eo(pr(t,5.4,6.9),1);s=lerp(.55,1.0,e)*p
    shadow(c,CX,CY+215,400*e,190,.30,0xFF5A3A10);burst(c,t,3.36,CX,CY,[RED,GRE,YEL],600,12,9,1);burst(c,t,4.68,CX,CY,[GRE,RED,YEL],640,13,4,1.05)
    fly(c,t,6.12,6.88,[f for f in LEAF if f[7]>=2]);fly(c,t,5.46,6.88,[f for f in TOM if f[7]==2])
    pic(c,im,CX,CY,s,tint=RED,ta=1-pr(t,3.34,3.5))
    fly(c,t,5.46,6.88,[f for f in TOM if f[7]!=2]);fly(c,t,6.12,6.88,[f for f in LEAF if f[7]<2])
    burst(c,t,5.46,CX,CY,[RED,YEL],600,9,2,.9,.7);burst(c,t,6.12,CX,CY,[GRE,YEL],600,9,3,.9,.7)
    icons(c,t,4.85,5.45,RED,[(spark,930,690,52),(flame,150,1130,42)])
  # ============ 4 · QUEIJO PUXANDO (video real em mascara)
  if 6.90<=t<8.62:
    wipe_in=eo((t-6.90)/.32,3)
    if t<7.05:
      c.save();c.clipPath(skia.Path().addCircle(CX,CY,1130*ei((t-6.90)/.15,1.5)),True);bg(c,YEL);c.restore()
    else:bg(c,YEL)
    f=ei(pr(t,7.72,7.98),2.2);R=385*back((t-6.92)/.38,1.3)+900*f;a=pr(t,7.02,7.2)*(1-pr(t,7.72,7.86));zz=1+1.3*f
    c.save();c.translate(CX,CY);c.scale(zz,zz);c.translate(-CX,-CY);sp=(1-eo((t-7.0)/.7,3))
    if a>0:ring(c,'QUEIJO PUXANDO',412,58,-14*(t-7)*2-150*sp+4,RED,a,0);ring(c,'QUEIJO DE VERDADE',498,38,16*(t-7)*2+120*sp,WIN,a,1);ring(c,'QUEIJO PUXANDO',566,96,-10*(t-7)*2-100*sp+60,RED,a);ring(c,'QUEIJO DE VERDADE',700,42,12*(t-7)*2+90*sp,WIN,a,1);ring(c,'QUEIJO PUXANDO',775,96,-8*(t-7)*2-80*sp+20,RED,a);ring(c,'QUEIJO DE VERDADE',905,42,12*(t-7)*2+90*sp,WIN,a,1)
    c.restore();c.save();c.clipPath(skia.Path().addCircle(CX,CY,R),True);v=img(f'r3/pull_{int(cl((t-6.9)*30*1.02+3,0,57)):03d}.jpg');z=1.04+.05*pr(t,6.9,8.3);z*=1.0;c.translate(CX,CY);c.scale(z,z);c.translate(-lerp(650,540,f),-lerp(1010,905,f));c.drawImage(v,0,0,SM);c.restore()
    if f<.98:c.drawCircle(CX,CY,R,P(CRE,1,stroke=14))
    wipe(c,t,8.16,[RED,YEL,WIN],dur=.30)
  # ============ 5 · INTENSO / PEPPERONI
  if t>=8.60 and t<11.80:bg(c,WIN)
  if 8.36<=t<11.80:
    if t<11.34:
      z0=eio(pr(t,10.22,10.62),3);shadow(c,CX,lerp(CY+225,1080,z0),lerp(410,620,z0),lerp(190,120,z0),.5*eo((t-8.36)/.5,3),0xFFE0481A,70)
      rows(c,t,8.42,9.50,'PRA QUEM GOSTA','INTENSO',YEL);rows(c,t,9.52,10.26,'PEPPERONI','PEPPERONI',ORA,YEL);rows(c,t,10.30,11.36,'CROCANTE','NA BORDA',CRE,YEL,low=True)
      e=eo((t-8.36)/.5,3);z=eio(pr(t,10.22,10.62),3);o=pr(t,8.36,8.5);s=lerp(.5,1.0,e)*(1+.07*math.exp(-9*max(0,t-9.6))*(t>9.6))*lerp(1,1.62,z);y=lerp(CY,CY-215,z)
      fly(c,t,9.58,10.22,[f for f in PEP if f[7]>=2]);burst(c,t,9.58,CX,CY,[ORA,YEL,RED],660,14,12,1.1)
      if z>.01:
        im=img('r3/pepphi/000.png');yy=lerp(CY,335,z);ss=lerp(1.0,1.78,z);
        pic(c,im,CX,yy,ss*1000/im.width(),lerp(-60,-12,eo(pr(t,10.22,10.9),3))+(t-10.2)*9)
      else:pic(c,seq('pepp',(t-8.36)*30,100),CX,y,s,a=o,tint=ORA,ta=1-pr(t,8.4,8.6))
      fly(c,t,9.58,10.22,[f for f in PEP if f[7]<2])
      burst(c,t,10.46,CX,1090,[YEL,ORA,CRE],560,12,21,.6,.8);icons(c,t,8.75,10.15,YEL,[(flame,150,1135,46),(wave,940,690,46),(flame,945,1120,36)])
    else:pass
  # derretendo no meio: video dentro da fatia
  if 11.22<=t<12.95:
    if t>=11.82:bg(c,YEL)
    elif t<11.36:pass
    echo(c,t,11.28,outline(OUT['pepp']),CX,CY-120*0,1.2,[ORA,RED,YEL],.36)
    if t>=11.36:
      rows(c,t,11.34,12.62,'DERRETENDO','NO MEIO',RED,WIN);k=back((t-11.36)/.4,1.5);w=3*math.sin(t*2.2)
      if t<12.62:
        burst(c,t,11.42,CX,CY,[RED,WIN,CRE],620,12,14,1);c.save();c.translate(CX,CY-10);c.rotate(-8+w+30*(1-k));c.scale(k,k);q=skia.Path();q.moveTo(0,440);q.cubicTo(-22,440,-40,415,-52,390);q.lineTo(-352,-215);q.cubicTo(-400,-330,-330,-345,-300,-352);q.cubicTo(-120,-440,120,-440,300,-352);q.cubicTo(330,-345,400,-330,352,-215);q.lineTo(52,390);q.cubicTo(40,415,22,440,0,440);q.close()
        c.save();c.translate(0,26);c.drawPath(q,P(0xFF7A2A00,.4,blur=26));c.restore();c.save();c.clipPath(q,True);v=img(f'r3/mid_{int(cl((t-11.3)*30,0,93)):03d}.jpg');c.rotate(8);c.scale(1.36,1.36);c.drawImage(v,-690,-385,SM);c.restore();c.drawPath(q,P(CRE,1,stroke=20));c.restore();icons(c,t,11.7,12.5,RED,[(spark,930,640,54),(flame,160,1150,42),(spark,905,1190,34)])
    wipe(c,t,12.52,[CRE,GRE,RED],dur=.30)
  # ============ 6 · FATIO COMPLETA (camadas)
  if 12.86<=t<18.42:
    if t>=12.96:bg(c,RED)
    wipe(c,t,14.98,[YEL,GRE],dur=.30);wipe(c,t,15.94,[RED,YEL,CRE],dur=.30,gap=.055);wipe(c,t,16.90,[GRE,YEL,RED],dur=.30,gap=.055)
    rows(c,t,12.80,13.72,'PRA QUEM','QUER TUDO?',YEL);rows(c,t,13.80,14.98,'FATIÔ','COMPLETA!',CRE,YEL);rows(c,t,15.06,15.94,'MASSA','ARTESANAL',CRE,YEL);rows(c,t,15.98,16.88,'MOLHO','DA CASA',RED);rows(c,t,16.96,17.94,'MUITO','QUEIJO!',YEL)
    if t<18.1:
      fl=[eo((t-12.84-.05*j)/.42,3) for j in(2,1,0,1,2)];dy=[(1-fl[0])*1500,(1-fl[1])*1500,-(1-fl[2])*1500,-(1-fl[3])*1500,-(1-fl[4])*1500];ta=[1-pr(t,13.16+.05*j,13.32+.05*j) for j in(0,1,2,3,4)]
      g1=1-eio(pr(t,13.42,13.78),3);g2=eio(pr(t,14.62,15.12),3);g3=1-eio(pr(t,17.80,18.04),3);gap=185*g1+152*g2*g3;q=pr(t,13.78,14.2);gap+=10*math.sin(q*math.pi*2)*(1-q)
      z=eio(pr(t,14.75,15.2),3)*(1-eio(pr(t,17.78,18.0),3));foc=lerp(lerp(0,1,eio(pr(t,15.92,16.22))),2,eio(pr(t,16.88,17.18)));s=.95*(1+.06*math.exp(-9*max(0,t-13.84))*(t>13.84))*lerp(1,.84,z);yc=CY+22*z;dm=None;ex=58*z;dy=[dy[j]+(ex*cl(foc-j,-1,1)*(1 if 1 else 0)) for j in range(5)]
      if gap<60:shadow(c,CX,CY+235,390,170,.36)
      burst(c,t,13.80,CX,CY,[YEL,CRE,GRE,ORA],700,17,31,1.25)
      ks=[1.]*5
      lay(c,t,(t-12.8)*30,CX,yc,s,gap,dy,SC,ta,dim=dm)
      icons(c,t,14.05,14.7,CRE,[(spark,940,690,54),(flame,150,1130,46),(wave,935,1140,44)])
    if t>18.0:
      pass
    if 18.02<=t:burst(c,t,18.0,CX,CY,[YEL,CRE,GRE],560,12,33,1)
    bands(c,t,18.02,18.24,'ic')
  # ============ 7 · REFRI
  if 18.24<=t<20.05:
    c.save()
    if t<18.42:pass
    bg(c,YEL);rows(c,t,18.22,19.62,'E UM REFRI','BEM GELADO!',RED,WIN);k=back((t-18.3)/.36,1.4)
    shadow(c,430,CY+215,370*k,170,.35,0xFF7A3000);pic(c,pz('toma'),425,CY-5,.90*k,18*(t-18.3)+8-30*(1-k));burst(c,t,18.62,765,CY,[CRE,RED,WIN],520,13,41,1)
    kk=back((t-18.64)/.36,2.2)
    if kk>0 and t>18.64:
      shadow(c,770,CY+335,150*kk,46,.45,0xFF5A2000,22);pic(c,img('cut/glass.png'),775,CY+365-348*kk,.92*kk,3*math.sin(t*3)+14*(1-kk));icons(c,t,18.95,19.6,CRE,[(spark,960,640,58),(spark,610,600,34),(spark,985,1100,34)])
    c.restore();bands(c,t,18.02,18.24,'ic')
  # ============ 8 · GRADE + ESCOLHEU?
  if 19.58<=t<20.72:
    sh=ei(pr(t,20.30,20.52),2)
    if t>19.98:bg(c,RED)
    c.save()
    if sh>0:
      w=lerp(1080,540,sh);h=lerp(1920,540,sh);r=lerp(10,270,sh);c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(CX-w/2,lerp(960,CY,sh)-h/2,w,h),r,r),True)
    Q=[(CRE,GRE,'marg','MARGUERITA',-1,0),(WIN,YEL,'pepp','PEPPERONI',0,-1),(GRE,YEL,'comp','COMPLETA',0,1),(YEL,RED,'toma','DA CASA',1,0)]
    for j,(b,f,kx,nm,dx,dyy) in enumerate(Q):
      e=eo((t-19.58-.035*j)/.36,3);x0=(j%2)*540;y0=(j//2)*960;ox=dx*(1-e)*620;oy=dyy*(1-e)*1100;c.save();c.translate(x0+ox,y0+oy);c.clipRect(skia.Rect.MakeWH(540,960));p=skia.Paint(Shader=skia.GradientShader.MakeRadial((270,480),620,[b,b,DK[b]],[0,.35,1]));c.drawRect(skia.Rect.MakeWH(540,960),p)
      z=min(92,470*92/tw(nm,92));u=tw(nm+'  •  ',z);yp=[430,430,560,560][j]
      for q,(yy,d) in enumerate(((yp-235,1),(yp+300,-1))):
        for m in range(-2,3):c.drawString(nm+'  •',270-tw(nm,z)/2+m*u+d*(t-19.6)*22-d*(1-e)*500,yy,font(z),P(f))
      kk=back((t-19.66-.05*j)/.34,1.6);shadow(c,270,yp+110*kk,195*kk,90*kk,.35)
      if kx=='comp':lay(c,t,40,270,yp+10,.52*kk,0)
      else:pic(c,seq('marg',90,118) if kx=='marg' else pz(kx),270,yp,.47*kk,10*(t-19.6)*(1 if j%2 else -1))
      c.restore()
    if sh>0:c.drawColor(skia.ColorSetA(YEL,int(255*cl(sh*1.5-.1))))
    c.restore();kk=back((t-19.76)/.34,1.8)*(1-ei(pr(t,20.28,20.4)))
    if t>19.76 and kk>.02:
      c.save();c.translate(CX,960);c.rotate(-5+4*(1-kk));c.scale(kk,kk);rr=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-445,-118,445,118),118,118);c.save();c.translate(0,18);c.drawRRect(rr,P(0xFF200000,.4,blur=24));c.restore();c.drawRRect(rr,P(RED));c.drawRRect(rr,P(CRE,1,stroke=12));text(c,'ESCOLHEU?',0,48,132,P(CRE));c.restore();burst(c,t,19.80,CX,960,[YEL,CRE,RED],620,14,51,1)
  # ============ 9 · ENTAO, PEDE
  if 20.50<=t<21.30:
    bg(c,RED);rows(c,t,20.46,21.4,'ENTÃO,','PEDE!',YEL);k=1-ei(pr(t,21.0,21.14));r=270*k*(1+.05*math.sin(pr(t,20.5,20.8)*math.pi))
    if k>.02:c.drawCircle(CX,CY,r,P(YEL));kk=back((t-20.54)/.36,2.2);slice_ic(c,CX,CY+12,165*kk*k,RED,YEL,-14+10*math.sin(t*6)+160*(1-kk)) if t>20.54 else None
    wipe(c,t,20.98,[GRE,YEL,CRE],dur=.26,gap=.05)
  # ============ 10 · LOGO
  if t>=21.30:bg(c,CRE)
  if t>=21.06:logo(c,t)
def logo(c,t):
  k=back((t-21.12)/.5,1.0) if t>21.12 else 0
  if k>0:
    y=lerp(2700,1830,eo((t-21.12)/.6,3));shadow(c,CX,y+20,640,640,.28,0xFF7A4A10,50);pic(c,pz('burr',1),CX,y,1.52,-70*(1-eo((t-21.12)/.9,3))+9*(t-21.12))
  z=300;s='FATIO';w=tw(s,z);x=CX-w/2;yb=770
  for i,ch in enumerate(s):
    u=(t-21.10-i*.045)/.36;e=back(u,2.0);cw=tw(ch,z)
    if u>0:
      c.save();c.translate(x+cw/2,yb-105);c.scale(e,e);c.rotate(18*(1-e));c.drawString(ch,-cw/2,105,font(z),P(RED));c.restore()
    if ch=='O':ox=x+cw/2
    x+=cw
  u=(t-21.40)/.34
  if u>0:
    e=ei(u,2) if u<1 else 1;b=0 if u<1 else -26*math.sin(cl((u-1)/.8)*math.pi)*(1-cl((u-1)/.8));y=lerp(-200,yb-318,e)+b;c.save();c.translate(ox,y);c.rotate(180+(1-e)*200+6*math.sin(t*2.4)*(u>1.8));slice_ic(c,0,0,94,GRE,CRE);c.restore();burst(c,t,21.73,ox,yb-300,[YEL,RED,GRE],330,10,61,.7,.8)
  a=eo((t-21.75)/.4,3)
  if t>21.75:
    m='PIZZA ARTESANAL';zz=54;f=font(zz,1);sp=8;tot=sum(f.measureText(h)+sp for h in m)-sp;xx=CX-tot/2
    c.save();c.clipRect(skia.Rect.MakeLTRB(0,yb+30,W,yb+118));
    for h in m:c.drawString(h,xx,yb+98+90*(1-a),f,P(WIN));xx+=f.measureText(h)+sp
    c.restore()
  kk=back((t-21.98)/.4,1.9)
  if t>21.98:
    pu=1+.035*math.sin((t-22.3)*2*math.pi*1.05)*(t>22.3);c.save();c.translate(CX,yb+225);c.scale(kk*pu,kk*pu);rr=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-265,-62,265,62),62,62);c.save();c.translate(0,12);c.drawRRect(rr,P(0xFF7A2000,.35,blur=16));c.restore();c.drawRRect(rr,P(RED));text(c,'PEÇA AGORA',0,20,56,P(CRE),1)
    g=pr(t,22.7,23.15)
    if 0<g<1:c.clipRRect(rr,True);c.rotate(20);c.drawRect(skia.Rect.MakeXYWH(-420+840*g,-200,60,400),P(0xFFFFFFFF,.35))
    c.restore()
def render(t,sub=6,sc=1.):
  w,h=int(W*sc),int(H*sc);acc=np.zeros((h,w,3),np.float32)
  for j in range(sub):
    sf=skia.Surface.MakeRaster(skia.ImageInfo.Make(w,h,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType));c=sf.getCanvas();c.scale(sc,sc);c.clear(0xFF000000);frame(c,t+(j/sub)*.55/FPS);a=np.asarray(sf.toarray(colorType=skia.kBGRA_8888_ColorType))[...,:3];acc+=a
  return (acc/sub+.5).clip(0,255).astype(np.uint8)
if __name__=='__main__':
  if sys.argv[1]=='sheet':
    ts=np.arange(float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]));o=[]
    for t in ts:
      a=render(float(t),3,.25);cv2.putText(a,f'{t:.2f}',(4,474),0,.6,(0,0,0),4);cv2.putText(a,f'{t:.2f}',(4,474),0,.6,(255,255,255),1);o.append(a)
    while len(o)%7:o.append(o[0]*0)
    cv2.imwrite(B+sys.argv[5],np.vstack([np.hstack(o[i:i+7]) for i in range(0,len(o),7)]))
