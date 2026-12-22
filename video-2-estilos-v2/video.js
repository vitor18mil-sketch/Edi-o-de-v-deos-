// linha do tempo do vídeo 2 v2 (27 s, 120 BPM)
import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,rnd,S,layer,img,txt,fit,tw,box,rr,play}from'./base.js';
import*as Q from'./cenas.js';import{carro,mundo,estr}from'./carro.js';
const G=()=>B.g,PI=Math.PI,VEL=1.2;
const T1=1.5,T2=5.5,T3=9.5,T4=13.5,T5=17.5,T6=21,T7=24;export const FIM=27;
const dentro=(t,...v)=>v.some(([a,b])=>t>=a&&t<b);
// ---- gancho
const TIT=[['5 JEITOS DE FAZER',K],['SEU CLIENTE PARAR',P],['NO SEU VÍDEO',K]];
function titulo(t,push=0){const g=G();TIT.forEach(([s,c],i)=>{const e=spr(t+.42-i*.14,2.4,9.5);if(e<=0)return;const z=i==2?96:84,w=tw(s,z)+60,x0=540-w/2,sh=Math.max(0,push-x0)*(1.12+i*.05);S(()=>{g.translate(540+sh,1120+i*134);g.rotate(sh?.05*Math.min(1,sh/200)*(i-1.4):0);g.scale(e,e);box(-w/2,-64,w,124,20,c);txt(s,0,z*.36-2,z,{c:WH})})});
 const e=E.out(pr(t,.3,.6));if(e>0){const s='animação para comércio local',w=tw(s,40,'IN',0,600)+56,sh=Math.max(0,push-(540-w/2))*1.3;S(()=>{g.globalAlpha=e;g.translate(540+sh,1500);box(-w/2,-36,w,72,36,WH);txt(s,0,14,40,{f:'IN',w:600,c:K})})}}
const lo=Q.mk(135,240,()=>{}),L=lo.getContext('2d');
function gancho(t){const g=G(),i=Math.min(5,Math.floor(t/.25+1e-6)),v=t-i*.25,z=1.12-.12*E.out(cl(v/.25));S(()=>{g.translate(540,620);g.scale(z,z);g.translate(-540,-620);
 if(i<2){S(()=>{g.fillStyle=i?'#B99FF1':'#978B92';g.fillRect(-90,1000,1300,1100);g.translate(540,620);g.scale(1.16,1.16);g.translate(-540,-1064);mundo(!!i,0,0,i?v*1.6:0,0)});if(i)[[300,420,80],[800,760,64],[720,330,56]].forEach(([x,y,r],k)=>estr(x,y,r*Math.sin(PI*cl(v/.25+.12*k)),'#fff',v))}
 if(i==2){g.drawImage(Q.fundoE(),-60,-60,1200,2133);S(()=>{g.translate(540,610);g.rotate(-.1+v*.5);g.drawImage(Q.anel(),-330,-377,660,754)});[[250,330,70],[830,480,54],[790,860,46]].forEach(([x,y,r],k)=>estr(x,y,r*Math.sin(PI*cl(v/.25+.12*k)),'#fff',v))}
 if(i==3)S(()=>{g.fillStyle='#0B0A10';g.fillRect(-90,-90,1300,2100);const c=layer(()=>Q.tresD(v*2.2,1));g.drawImage(c,-60,-60,1200,2133)});
 if(i==4){const n=Math.floor(t*8);g.drawImage(Q.ret('#5A1FD6',P,46),-60,-60,1200,2133);Q.raiosG(540,620,'#F5F5F0',n);[-250,250,0].forEach((x,k)=>Q.lata(540+x,630+Math.abs(x)*.12,2.05,x*.0005))}});
 if(i==5){L.imageSmoothingEnabled=false;L.fillStyle='#2B1B63';L.fillRect(0,0,135,240);L.fillStyle='#33216F';for(let y=0;y<240;y+=8)for(let x=0;x<144;x+=16)L.fillRect(x+((y/8)%2)*8-8,y,15,7);const k=Math.floor(v*12);Q.brinde(L,68-32,38-[6,0,2][k%3],4);for(let a=0;a<8;a++){L.fillStyle=a%2?'#fff':'#F2B632';const r=46+k*6;L.fillRect(Math.round(66+Math.cos(a*PI/4)*r*.95),Math.round(76+Math.sin(a*PI/4)*r),3,3)}g.imageSmoothingEnabled=false;g.drawImage(lo,0,0,W,H);g.imageSmoothingEnabled=true}
 titulo(t)}
function c1(t){const u=(t-T1)*VEL;carro(u);const e=1-Math.pow(1-cl(u/.86),2.3);if(t<2.2)titulo(9,lerp(-1500,0,e)+1015);Q.chip('1','PARA VENDER SERVIÇO',t-T1-.42,P,WH,K,WH)}
// ---- passagens
const mosaico=(f,b)=>{const g=G(),c=layer(f),w=Math.round(W/b),h=Math.round(H/b),m=layer(()=>{const g=G();g.imageSmoothingQuality='high';g.drawImage(c,0,0,w,h)},w,h);g.imageSmoothingEnabled=false;g.drawImage(m,0,0,W,H);g.imageSmoothingEnabled=true};
function portal(t){const g=G(),p=pr(t,8.95,9.62),e=p*p*(1.6-.6*p),k=Math.exp(Math.log(15)*e);const ed=layer(()=>Q.editorial(t-T2)),f={...Q.furo},X=lerp(f.x,540,E.sine(cl(p*1.3))),Y=lerp(f.y,960,E.sine(cl(p*1.3)));S(()=>{g.translate(X,Y);g.scale(k,k);g.translate(-f.x,-f.y);g.imageSmoothingQuality='high';g.drawImage(ed,0,0)});
 const al=E.sine(pr(t,8.95,9.12)),d=layer(()=>Q.tresD(t-T3));S(()=>{g.globalAlpha=al;g.beginPath();g.ellipse(X,Y,f.rx*k,f.ry*k,0,0,7);g.clip();g.drawImage(d,0,0)})}
function rasgo(t){const g=G();Q.tresD(t-T3);const n=Math.floor((t-13.25)*12+1e-6),r=[330,760,1500][n],cx=400,cy=980;const c=layer(()=>Q.gibiC(0));S(()=>{const p=q=>{g.beginPath();for(let i=0;i<30;i++){const a=i*PI/15,l=q*(i%2?.7:1+.2*rnd(i+n*9));g.lineTo(cx+Math.cos(a)*l,cy+Math.sin(a)*l*1.15)}g.closePath()};p(r);g.save();g.clip();g.drawImage(c,0,0);g.restore();g.lineJoin='miter';g.lineWidth=46;g.strokeStyle=K;g.stroke();g.lineWidth=20;g.strokeStyle=WH;g.stroke()})}
// ---- resumo
const MI=[['SERVIÇO',T2-.35,()=>carro((T2-.35-T1)*VEL)],['PREMIUM',0,()=>Q.editorial(3.1)],['PRODUTO',0,()=>Q.tresD(2.9)],['PROMOÇÃO',0,()=>Q.gibiC(3.4)],['JOVEM',0,null]];
const TW=300,TH=392,TX=[60,390,720,225,555],TY=[556,556,556,980,980],CORTE=325,ZT=TW/W;
const cc={};const mini=i=>{if(cc[i])return cc[i];const c=layer(MI[i][2]);return cc[i]=Q.mk(W,H,x=>x.drawImage(c,0,0))};
function resumo(t){const g=G(),v=t-T6;g.fillStyle=K;g.fillRect(0,0,W,H);const gr=g.createRadialGradient(540,1000,60,540,1000,950);gr.addColorStop(0,'rgba(122,54,255,.38)');gr.addColorStop(1,'rgba(122,54,255,0)');g.fillStyle=gr;g.fillRect(0,0,W,H);
 const on=t>=22&&t<23.25?Math.floor((t-22)/.25+1e-6):-1;
 for(let i=0;i<5;i++){let p=1,e=1;if(i==4)p=E.io(pr(v,0,.5));else e=spr(v-.22-i*.08,2.3,9);if(e<=0)continue;const hl=on==i?1:on<0&&t>=23.25?0:0,z=lerp(1,ZT,p),w=W*z,h=lerp(H,TH,p),x=lerp(0,TX[i],p),y=lerp(0,TY[i],p);
  S(()=>{g.translate(x+w/2,y+h/2);const k=e*(1+.06*hl);g.scale(k,k);g.translate(-w/2,-h/2);if(p>.9){rr(-7,-7,w+14,h+14,30);g.fillStyle=hl?P:'rgba(245,245,240,.16)';g.fill()}g.save();rr(0,0,w,h,24*p);g.clip();const im=i==4?layer(()=>Q.pix(Math.min(v+3.5,99))):mini(i);g.imageSmoothingQuality='high';g.drawImage(im,0,-CORTE*z*p,w,H*z);g.restore();
   const q=i==4?E.out(pr(v,.45,.7)):1;if(q>0){S(()=>{g.globalAlpha=q;rr(0,h-66,w,66,[0,0,24,24]);g.beginPath();g.roundRect(0,h-66,w,66,[0,0,24,24]);g.fillStyle=hl?P:K;g.fill();box(10,h-59,52,52,12,hl?WH:P);txt(String(i+1),36,h-20,38,{c:hl?P:WH});txt(MI[i][0],74,h-22,31,{a:'left',c:WH})})}})}
 const pu=(s,y,z,d,bx)=>{const e=spr(v-d,2.3,9);if(e<=0)return;S(()=>{g.translate(540,y);g.scale(e,e);if(bx){const w=tw(s,z)+64;box(-w/2,-z*.72-24,w,z*.72+48,20,P)}txt(s,0,0,z,{c:WH})})};pu('QUAL COMBINA',352,112,.4);pu('COM O SEU NEGÓCIO?',474,74,.6,1);
 const e=E.out(pr(v,1.0,1.4));txt('Estética • oficina • salão • loja • alimentação',540,1462+20*(1-e),40,{f:'IN',w:600,c:WH,al:e})}
// ---- final: o vídeo encolhe para dentro do celular
const TELA={x:189,y:668,w:190,h:404,k:6/404},SF=.56,OX=114,OY=600;
const masc=()=>Q.uma('masc',1600,1600,x=>{x.drawImage(Q.I('d32'),0,0);const d=x.getImageData(150,640,270,460),a=d.data;for(let i=0;i<a.length;i+=4){const f=a[i+2]>150&&a[i+3]>200?cl((a[i+2]-Math.max(a[i]*1.25,a[i+1]*1.6)-14)/24):0;a[i]=a[i+1]=a[i+2]=0;a[i+3]=255*f}x.clearRect(0,0,1600,1600);x.putImageData(d,150,640)});
function conversa(t){const g=G();// 1080 de largura
 g.fillStyle='#17131F';g.fillRect(0,-300,W,2600);box(0,-300,W,540,0,'#241C36');box(60,80,120,120,60,P);play(124,140,38,0,'#fff');box(220,112,420,54,27,'#8D82A8');box(60,420,620,150,60,'#332A48');box(110,470,420,48,24,'#A79CC2');const e=spr(t-24.75,2.4,9);if(e>0)S(()=>{g.translate(1020,760);g.scale(e,e);box(-680,-110,680,230,90,P);txt('ESTILO',-340,50,140,{c:WH})});const f=spr(t-25.5,2.4,9);if(f>0)S(()=>{g.translate(60,1080);g.scale(f,f);box(0,-90,560,190,80,'#332A48');for(let i=0;i<3;i++){g.beginPath();g.arc(170+i*110,5-22*Math.max(0,Math.sin(t*9-i*.9)),30,0,7);g.fillStyle='#CFC4E8';g.fill()}})}
function final(t){const g=G(),p=pr(t,23.7,24.4),e=E.io(p),s0=W/TELA.w,s=Math.exp(lerp(Math.log(s0),Math.log(SF),e))*(1+.012*Math.max(0,t-24.4)*.6);
 const cx=TELA.x+TELA.w/2+TELA.k*TELA.h/2,cy=TELA.y+TELA.h/2,fx=OX+cx*SF,fy=OY+cy*SF,q=1-(Math.log(s)-Math.log(SF))/(Math.log(s0)-Math.log(SF)),qq=cl(q),X=lerp(540,fx,Math.pow(qq,1.6)),Y=lerp(960,fy,Math.pow(qq,1.6))+(t>24.4?2.5*Math.sin((t-24.4)*1.9):0);
 g.fillStyle=K;g.fillRect(0,0,W,H);const gr=g.createRadialGradient(540,900,60,540,900,900);gr.addColorStop(0,'rgba(122,54,255,.55)');gr.addColorStop(1,'rgba(122,54,255,0)');g.fillStyle=gr;g.fillRect(0,0,W,H);
 for(let i=0;i<10;i++){const y=((rnd(i)*1500-(t-24)*(20+26*rnd(i+5)))%1500+1500)%1500;S(()=>{g.globalAlpha=(.10+.12*rnd(i+2))*e;play(rnd(i+9)*W,y,14+34*rnd(i+4),rnd(i)*6+t*.2,P)})}
 const mt=x=>{x.translate(X,Y);x.transform(1,0,-TELA.k*(1-e),1,0,0);x.scale(s,s);x.translate(-cx,-cy)};
 S(()=>{mt(g);g.imageSmoothingQuality='high';g.drawImage(Q.uma('d32f',1600,1600,x=>{x.drawImage(Q.I('d32'),0,0);x.globalCompositeOperation='destination-out';const q=x.createLinearGradient(0,1300,0,1590);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'#000');x.fillStyle=q;x.fillRect(0,1300,1600,300)}),0,0)});
 const src=layer(()=>{const g=G(),tr=E.io(pr(t,24.35,24.6));if(tr<1)resumo(Math.min(t,24.4));if(tr>0)S(()=>{g.translate(0,(1-tr)*H*1.15);g.fillStyle='#17131F';g.fillRect(0,0,W,H);conversa(t)})});
 const c=layer(()=>{const g=G();S(()=>{mt(g);g.transform(1,0,TELA.k,1,-TELA.k*TELA.y,0);const z=TELA.w/W,hh=H*z,y0=cy-hh/2;g.fillStyle=t<24.45?K:'#17131F';g.fillRect(TELA.x-6,TELA.y-6,TELA.w+12,TELA.h+12);if(t>=24.45){g.fillStyle='#241C36';g.fillRect(TELA.x-6,TELA.y-6,TELA.w+12,y0-TELA.y+7)}g.imageSmoothingQuality='high';g.drawImage(src,TELA.x,y0,TELA.w,hh)});if(p>.02){g.globalCompositeOperation='destination-in';mt(g);g.drawImage(masc(),0,0)}});g.drawImage(c,0,0);
 let v=t-24.15;let q2=g.createLinearGradient(0,1225,0,1350);q2.addColorStop(0,'rgba(11,10,16,0)');q2.addColorStop(1,K);S(()=>{g.globalAlpha=E.sine(cl(p*2-1));g.fillStyle=q2;g.fillRect(0,1225,W,695)});
 // mensagem sai do celular
 const b=spr(t-24.95,2.3,8.5);if(b>0)S(()=>{g.translate(200,955);g.scale(b,b);g.rotate(-.05);g.fillStyle=P;g.beginPath();g.moveTo(-10,-20);g.lineTo(60,-20);g.lineTo(46,30);g.fill();box(-150,-138,344,126,44,P);txt('ESTILO',22,-51,74,{c:WH})});
 const L1=(s,y,z,d,c,bx)=>{const e=spr(v-d,2.3,9);if(e<=0)return;S(()=>{g.translate(540,y);g.scale(e,e);if(bx){const w=tw(s,z)+76;box(-w/2,-z*.72-26,w,z*.72+52,24,P)}if(s=='ME'){const a=tw('MANDA ',z),b=tw('ESTILO',z);txt('MANDA ',-(a+b)/2,0,z,{a:'left',c:WH});txt('ESTILO',-(a+b)/2+a,0,z,{a:'left',c:P})}else txt(s,0,0,z,{c})})};L1('ME',346,fit('MANDA ESTILO',936),0);L1('NA DM',486,104,.14,WH,1);
 const e2=E.out(pr(v,.45,.8));txt('Eu te digo qual formato combina com seu comércio.',540,578+16*(1-e2),37,{f:'IN',w:600,c:WH,al:e2});
 const e3=E.out(pr(v,.35,.8));if(e3>0)S(()=>{g.globalAlpha=e3;g.translate(0,30*(1-e3));const L=img('assets/logo-oficial.png'),w=580,h=w*L.height/L.width;g.drawImage(L,540-w/2,1326,w,h);txt('@vitorantonio.edita',540,1326+h+48,42,{f:'IN',w:700,c:WH});txt('São José dos Pinhais • Curitiba',540,1326+h+98,32,{f:'IN',w:500,c:'#CFC8E0'})})}
// ---- marca d'água e aviso
function marca(t){const g=G(),a=pr(t,2.0,2.2)*(1-pr(t,20.9,21));if(a<=0)return;S(()=>{g.globalAlpha=a;g.drawImage(img('assets/marca-dagua.png'),0,0);const s='exemplo fictício de portfólio',w=tw(s,27,'IN',0,500)+36;box(540-w/2,1640,w,46,23,'rgba(11,10,16,.62)');txt(s,540,1672,27,{f:'IN',w:500,c:WH})})}
function cena(t){if(t<T1)return gancho(t);if(t<T2-.15)return c1(t);if(t<T2+1.35){const f=layer(()=>c1(Math.min(t,T2+.2)));return Q.editorial(t-T2+.15,f)}if(t<8.95)return Q.editorial(t-T2);if(t<9.66)return portal(t);if(t<13.25)return Q.tresD(t-T3);if(t<T4)return rasgo(t);if(t<17.25)return Q.gibiC(t-T4);if(t<T5)return mosaico(()=>Q.gibiC(3.7),[18,36,72][Math.min(2,Math.floor((t-17.25)*12+1e-6))]);if(t<T5+.25)return mosaico(()=>Q.pix(t-T5),[72,40,20][Math.min(2,Math.floor((t-T5)*12+1e-6))]);if(t<T6)return Q.pix(t-T5);if(t<23.7)return resumo(t);return final(t)}
// ---- capa 1080x1350
function capa(){const g=G();g.fillStyle=K;g.fillRect(0,0,W,H);const gr=g.createRadialGradient(700,760,60,700,760,900);gr.addColorStop(0,'rgba(122,54,255,.75)');gr.addColorStop(1,'rgba(122,54,255,.05)');g.fillStyle=gr;g.fillRect(0,0,W,1350);
 const s=.93;g.drawImage(Q.I('d32'),205,430,1600*.72,1600*.72);const q=g.createLinearGradient(0,1080,0,1300);q.addColorStop(0,'rgba(11,10,16,0)');q.addColorStop(1,'rgba(11,10,16,.95)');g.fillStyle=q;g.fillRect(0,1080,W,270);
 play(205+(TELA.x+98)*.72,430+(TELA.y+200)*.72,44,0,WH);
 [0,1,3].forEach((i,k)=>{const w=222,h=262,y=440+k*282;S(()=>{g.translate(54,y);rr(-6,-6,w+12,h+12,28);g.fillStyle=WH;g.fill();rr(0,0,w,h,24);g.save();g.clip();const z=w/W*1.12;g.imageSmoothingQuality='high';g.drawImage(mini(i),-w*.06,-[604,640,560][k]*z,W*z,H*z);g.restore()})});
 const a='5 ESTILOS',b='PARA VENDER';txt(a,540,196,fit(a,960),{c:WH});const z=fit(b,900);box(50,226,980,z*.72+64,26,P);txt(b,540,226+32+z*.72,z,{c:WH});const L=img('assets/logo-oficial.png');g.drawImage(L,560,1236,470,470*L.height/L.width)}
function quadro(t){B.resetPool();const g=B.M;B.setG(g);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.filter='none';g.save();try{if(t<-.5)capa();else{t=Math.max(0,t);cena(t);marca(t)}}finally{B.setG(g);g.restore()}}
const ac=Q.mk(W,H,()=>{}),ax=ac.getContext('2d');
window.jpg=async(t,q)=>{const n=q!==false&&dentro(t,[1.51,2.3],[3.1,4.95],[8.98,9.66],[21,21.5],[23.72,24.45])?4:1;for(let i=0;;i++){try{if(n==1)quadro(t);else{for(let k=0;k<n;k++){quadro(t+(k/n-.375)/60*.7);ax.globalAlpha=1/(k+1);ax.drawImage(B.M.canvas,0,0)}B.M.setTransform(1,0,0,1,0,0);B.M.drawImage(ac,0,0)}break}catch(e){if(e?.then&&i<30)await e;else throw e}}return new Promise(r=>document.getElementById('c').toBlob(b=>{const f=new FileReader();f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)},'image/jpeg',.94))};
await Promise.all(['100px AB','100px MO','italic 100px PF','100px BG','100px PS','600 40px IN'].map(f=>document.fonts.load(f,'Á')));window.pronto=1;
