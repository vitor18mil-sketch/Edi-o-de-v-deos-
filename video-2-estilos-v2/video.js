// linha do tempo do vídeo 2 v2 (24 s, 120 BPM)
import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,rnd,S,layer,img,txt,fit,tw,box,rr,play}from'./base.js';
import*as Q from'./cenas.js';import{carro,mundo,estr,cam}from'./carro.js';
const G=()=>B.g,PI=Math.PI,VEL=1.2;
const T1=1.5,T2=5.5,T3=8.5,T4=11.5,T5=15,T6=18,T7=21;export const FIM=24;
const dentro=(t,...v)=>v.some(([a,b])=>t>=a&&t<b);
// ---- gancho
const TIT=[['JEITOS DE FAZER',K],['SEU CLIENTE PARAR',P],['NO SEU VÍDEO',K]];
const emp=(push,x0,k)=>Math.max(0,push-x0)*k;
function titulo(t,push=0){const g=G();
 // o 5 na palma da mão
 {const e=spr(t+.5,2.2,9),sh=emp(push,110,1.2);S(()=>{g.translate(292+sh,925+6*Math.sin(t*3));g.rotate(sh?.12*Math.min(1,sh/200):0);g.scale(e,e);for(let i=26;i>0;i-=2)txt('5',i*.75,i*.5,590,{c:'#3A1590'});txt('5',0,0,590,{c:WH})})}
 TIT.forEach(([s,c],i)=>{const e=spr(t+.42-i*.1,2.4,9.5);if(e<=0)return;const z=i==1?76:84,w=tw(s,z)+56,sh=emp(push,500-w/2,1.12+i*.05);S(()=>{g.translate(500+sh,1052+i*128);g.rotate(sh?.05*Math.min(1,sh/200)*(i-1.4):0);g.scale(e,e);box(-w/2,-59,w,116,20,c);txt(s,0,z*.36-2,z,{c:WH})})});
 const e=E.out(pr(t,-.1,.2));if(e>0){const s='vídeo animado para negócios • atendo online',w=tw(s,37,'IN',0,600)+56,sh=emp(push,500-w/2,1.3);S(()=>{g.globalAlpha=e;g.translate(500+sh,1432);box(-w/2,-38,w,76,38,WH);txt(s,0,13,37,{f:'IN',w:600,c:K})})}}
function gancho(t){const g=G();g.fillStyle='#1B0B45';g.fillRect(0,0,W,H);let q=g.createRadialGradient(430,760,40,540,900,1250);q.addColorStop(0,'#8A4DFF');q.addColorStop(.45,'#4A1FB0');q.addColorStop(1,'#140833');g.fillStyle=q;g.fillRect(0,0,W,H);
 for(let i=0;i<9;i++){const y=((rnd(i)*2100-t*(60+60*rnd(i+5)))%2100+2100)%2100-90;S(()=>{g.globalAlpha=.16+.14*rnd(i+2);play(rnd(i+9)*W,y,22+52*rnd(i+4),rnd(i)*6+t*.4,'#B48CFF')})}
 const z=1.05*(1+.03*t);S(()=>{g.translate(292,960);g.scale(z,z);g.translate(-120,-745);g.imageSmoothingQuality='high';g.drawImage(Q.I('d31'),0,0)});
 q=g.createLinearGradient(0,1300,0,1920);q.addColorStop(0,'rgba(20,8,51,0)');q.addColorStop(1,'rgba(20,8,51,.9)');g.fillStyle=q;g.fillRect(0,1300,W,620);titulo(t)}
function c1(t){const u=(t-T1)*VEL;carro(u);const e=1-Math.pow(1-cl(u/.86),2.3);if(t<2.2)titulo(9,540+(lerp(-1500,0,e)+1015-540)*.86);Q.chip('1','PARA VENDER SERVIÇO',t-T1-.42,P,WH,K,WH)}
// ---- passagens
const mosaico=(f,b)=>{const g=G(),c=layer(f),w=Math.round(W/b),h=Math.round(H/b),m=layer(()=>{const g=G();g.imageSmoothingQuality='high';g.drawImage(c,0,0,w,h)},w,h);g.imageSmoothingEnabled=false;g.drawImage(m,0,0,W,H);g.imageSmoothingEnabled=true};
function portal(t){const g=G(),p=pr(t,T3-.5,T3+.13),e=p*p*(1.6-.6*p),k=Math.exp(Math.log(15)*e);const ed=layer(()=>Q.editorial(t-T2+.15)),f={...Q.furo},X=lerp(f.x,540,E.sine(cl(p*1.3))),Y=lerp(f.y,960,E.sine(cl(p*1.3)));S(()=>{g.translate(X,Y);g.scale(k,k);g.translate(-f.x,-f.y);g.imageSmoothingQuality='high';g.drawImage(ed,0,0)});
 const al=E.sine(pr(t,T3-.5,T3-.33)),d=layer(()=>Q.tresD(t-T3));S(()=>{g.globalAlpha=al;g.beginPath();g.ellipse(X,Y,f.rx*k,f.ry*k,0,0,7);g.clip();g.drawImage(d,0,0)})}
function rasgo(t){const g=G();Q.tresD(t-T3);const n=Math.floor((t-T4+.25)*12+1e-6),r=[330,760,1500][n],cx=400,cy=980;const c=layer(()=>Q.gibiC(0));S(()=>{const p=q=>{g.beginPath();for(let i=0;i<30;i++){const a=i*PI/15,l=q*(i%2?.7:1+.2*rnd(i+n*9));g.lineTo(cx+Math.cos(a)*l,cy+Math.sin(a)*l*1.15)}g.closePath()};p(r);g.save();g.clip();g.drawImage(c,0,0);g.restore();g.lineJoin='miter';g.lineWidth=46;g.strokeStyle=K;g.stroke();g.lineWidth=20;g.strokeStyle=WH;g.stroke()})}
// ---- resumo: grade grande, só número e nome
const cen=(f)=>()=>{Q.op.limpo=true;try{f()}finally{Q.op.limpo=false}};
const MI=[['SERVIÇO',[215,560,650,1050],()=>{S(()=>{cam();mundo(true,0,0,0,0)});estr(330,790,60,'#fff',.2);estr(730,1200,48,'#fff',.4)}],['PREMIUM',[165,520,840,1357],cen(()=>Q.editorial(2.2))],['PRODUTO',[165,520,840,1357],cen(()=>Q.tresD(2.1))],['PROMOÇÃO',[70,390,940,1026],cen(()=>Q.gibiC(3.1))],['JOVEM',[0,668,1080,1147],null]];
const RT=[[48,440,318,514],[381,440,318,514],[714,440,318,514],[48,970,484,514],[548,970,484,514]];
const cc={};const mini=i=>{if(cc[i])return cc[i];const c=layer(MI[i][2]);return cc[i]=Q.mk(W,H,x=>x.drawImage(c,0,0))};
function fundoR(){const g=G();g.fillStyle=K;g.fillRect(0,0,W,H);const gr=g.createRadialGradient(540,1000,60,540,1000,1150);gr.addColorStop(0,'rgba(122,54,255,.5)');gr.addColorStop(1,'rgba(122,54,255,.06)');g.fillStyle=gr;g.fillRect(0,0,W,H)}
function resumo(t,sai=0,alvo){const g=G(),v=t-T6;
 const on=t>=19&&t<20.25?Math.floor((t-19)/.25+1e-6):-1;
 for(let i=0;i<5;i++){let p=1,e=1;if(i==4)p=E.io(pr(v,0,.45));else e=spr(v-.2-i*.07,2.3,9);if(e<=0)continue;const hl=on==i,[X,Y,Wt,Ht]=RT[i],C=MI[i][1],q=k=>lerp([0,0,W,H][k],C[k],p);let x=lerp(0,X,p),y=lerp(0,Y,p),w=lerp(W,Wt,p),h=lerp(H,Ht,p);
  const so=E.io(cl(sai*1.5-i*.1));let mx=x+w/2,my=y+h/2,k=e*(hl?1.045:1)*(1+.012*Math.sin(t*2.2+i));if(so>0){mx=lerp(mx,alvo[0],so);my=lerp(my,alvo[1],so)-120*Math.sin(PI*so);k*=lerp(1,.1,so)}if(so>=1)continue;
  S(()=>{g.translate(mx,my);g.scale(k,k);g.translate(-w/2,-h/2);if(p>.9){rr(-6,-6,w+12,h+12,30);g.fillStyle=hl?WH:'rgba(245,245,240,.22)';g.fill()}g.save();rr(0,0,w,h,25*p);g.clip();const im=i==4?layer(()=>Q.pix(v+3)):mini(i);g.imageSmoothingQuality='high';g.drawImage(im,q(0),q(1),q(2),q(3),0,0,w,h);
   const a=i==4?E.out(pr(v,.4,.62)):1;if(a>0){g.globalAlpha=a;g.fillStyle=hl?P:K;g.fillRect(0,h-88,w,90);box(12,h-76,64,64,14,hl?WH:P);txt(String(i+1),44,h-27,48,{c:hl?P:WH});const z=Math.min(54,fit(MI[i][0],w-104));txt(MI[i][0],90,h-44+z*.36,z,{a:'left',c:WH})}g.restore()})}
 const pu=(s,y,z,d,bx)=>{const e=spr(v-d,2.3,9)*(1-E.io(cl(sai*2.4)));if(e<=0)return;S(()=>{g.translate(540,y);g.scale(e,e);if(bx){const w=tw(s,z)+60;box(-w/2,-z*.72-22,w,z*.72+44,20,P)}txt(s,0,0,z,{c:WH})})};pu('QUAL COMBINA',300,104,.35);pu('COM O SEU NEGÓCIO?',392,66,.5,1)}
// ---- final
const TELA={x:189,y:668,w:190,h:404,k:6/404},SF=.5,OX=150,OY=650;
const masc=()=>Q.uma('masc',1600,1600,x=>{x.drawImage(Q.I('d32'),0,0);const d=x.getImageData(150,640,270,460),a=d.data;for(let i=0;i<a.length;i+=4){const f=a[i+2]>150&&a[i+3]>200?cl((a[i+2]-Math.max(a[i]*1.25,a[i+1]*1.6)-14)/24):0;a[i]=a[i+1]=a[i+2]=0;a[i+3]=255*f}x.clearRect(0,0,1600,1600);x.putImageData(d,150,640)});
function conversa(t){const g=G();g.fillStyle='#17131F';g.fillRect(0,-300,W,2700);box(0,-300,W,560,0,'#241C36');box(60,90,120,120,60,P);play(124,150,38,0,'#fff');box(220,122,420,54,27,'#8D82A8');
 const e=spr(t-T7-.65,2.4,9);if(e>0)S(()=>{g.translate(1020,560);g.scale(e,e);box(-760,-130,760,270,100,P);txt('ESTILO',-380,58,160,{c:WH})});const f=spr(t-T7-1.3,2.4,9);if(f>0)S(()=>{g.translate(60,960);g.scale(f,f);box(0,-110,640,230,90,'#332A48');for(let i=0;i<3;i++){g.beginPath();g.arc(190+i*130,5-26*Math.max(0,Math.sin(t*9-i*.9)),36,0,7);g.fillStyle='#CFC4E8';g.fill()}})}
function final(t){const g=G(),v=t-T7,sai=pr(v,-.12,.5),e=E.out(pr(v,-.05,.6)),s=SF*(1+.01*Math.max(0,v)),fl=2.5*Math.sin(v*1.9);
 const cx=TELA.x+TELA.w/2+3,cy=TELA.y+TELA.h/2,X=OX+cx*SF,Y=OY+cy*SF+(1-e)*950+fl;fundoR();
 for(let i=0;i<11;i++){const y=((rnd(i)*2000-v*(20+26*rnd(i+5)))%2000+2000)%2000;S(()=>{g.globalAlpha=(.10+.12*rnd(i+2))*e;play(rnd(i+9)*W,y,14+34*rnd(i+4),rnd(i)*6+t*.2,P)})}
 const mt=x=>{x.translate(X,Y);x.scale(s,s);x.translate(-cx,-cy)};
 S(()=>{mt(g);g.imageSmoothingQuality='high';g.drawImage(Q.uma('d32f',1600,1600,x=>{x.drawImage(Q.I('d32'),0,0);x.globalCompositeOperation='destination-out';const q=x.createLinearGradient(0,960,0,1230);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'#000');x.fillStyle=q;x.fillRect(0,960,1600,640)}),0,0)});
 const src=layer(()=>conversa(t));
 const c=layer(()=>{const g=G();S(()=>{mt(g);g.transform(1,0,TELA.k,1,-TELA.k*TELA.y,0);const z=TELA.w/W,hh=H*z,y0=cy-hh/2;g.fillStyle='#17131F';g.fillRect(TELA.x-6,TELA.y-6,TELA.w+12,TELA.h+12);g.fillStyle='#241C36';g.fillRect(TELA.x-6,TELA.y-6,TELA.w+12,y0-TELA.y+7);g.imageSmoothingQuality='high';g.drawImage(src,TELA.x,y0,TELA.w,hh)});g.globalCompositeOperation='destination-in';mt(g);g.drawImage(masc(),0,0)});g.drawImage(c,0,0);
 if(sai<1)resumo(t,sai,[OX+cx*SF,OY+cy*SF]);
 const b=spr(v-.85,2.3,8.5);if(b>0)S(()=>{g.translate(224,968+fl);g.scale(b,b);g.rotate(-.05);g.fillStyle=P;g.beginPath();g.moveTo(-10,-20);g.lineTo(60,-20);g.lineTo(46,30);g.fill();box(-150,-138,344,126,44,P);txt('ESTILO',22,-51,74,{c:WH})});
 const L1=(s,y,z,d,c,bx)=>{const e=spr(v-d,2.3,9);if(e<=0)return;S(()=>{g.translate(540,y);g.scale(e,e);if(bx){const w=tw(s,z)+76;box(-w/2,-z*.72-26,w,z*.72+52,24,P)}if(s=='ME'){const a=tw('MANDA ',z),b=tw('ESTILO',z);txt('MANDA ',-(a+b)/2,0,z,{a:'left',c:WH});txt('ESTILO',-(a+b)/2+a,0,z,{a:'left',c:WH})}else txt(s,0,0,z,{c})})};L1('ME',342,fit('MANDA ESTILO',930),.12);L1('NA DM',478,102,.24,WH,1);
 const e2=E.out(pr(v,.5,.85));['Me conta seu nicho que eu te digo qual','formato combina com seu negócio.'].forEach((s,i)=>txt(s,540,566+i*50+16*(1-e2),40,{f:'IN',w:600,c:WH,al:e2}));
 const e3=E.out(pr(v,.4,.85));if(e3>0)S(()=>{g.globalAlpha=e3;g.translate(0,30*(1-e3));const L=img('assets/logo-oficial.png'),w=580,h=w*L.height/L.width,y=1236;g.drawImage(L,540-w/2,y,w,h);txt('@vitorantonio.edita',540,y+h+52,44,{f:'IN',w:700,c:WH});txt('Atendo online • todo o Brasil',540,y+h+108,37,{f:'IN',w:600,c:WH})})}
// ---- marca d'água e aviso
function marca(t){const g=G(),a=pr(t,2.0,2.2)*(1-pr(t,T6-.1,T6));if(a<=0)return;S(()=>{g.globalAlpha=a;g.drawImage(img('assets/marca-dagua.png'),0,0);const s='exemplo fictício de portfólio',w=tw(s,33,'IN',0,600)+40,x=t>=T5?60:464-w/2;box(x,1450,w,48,24,'rgba(11,10,16,.78)');txt(s,x+w/2,1485,33,{f:'IN',w:600,c:WH})})}
function cena(t){if(t<T1)return gancho(t);if(t<T2-.15)return c1(t);if(t<T2+1.2)return Q.editorial(t-T2+.15,layer(()=>c1(Math.min(t,T2+.2))));if(t<T3-.5)return Q.editorial(t-T2+.15);if(t<T3+.16)return portal(t);if(t<T4-.25)return Q.tresD(t-T3);if(t<T4)return rasgo(t);if(t<T5-.25)return Q.gibiC(t-T4);if(t<T5)return mosaico(()=>Q.gibiC(3.2),[18,36,72][Math.min(2,Math.floor((t-T5+.25)*12+1e-6))]);if(t<T5+.25)return mosaico(()=>Q.pix(t-T5),[72,40,20][Math.min(2,Math.floor((t-T5)*12+1e-6))]);if(t<T6)return Q.pix(t-T5);fundoR();if(t<T7-.12)return resumo(t);return final(t)}
// ---- capa 1080x1350
function capa(alta){const g=G();g.fillStyle=K;g.fillRect(0,0,W,H);if(alta){fundoR();g.translate(0,285)}const gr=g.createRadialGradient(700,760,60,700,760,900);gr.addColorStop(0,'rgba(122,54,255,.75)');gr.addColorStop(1,'rgba(122,54,255,.05)');g.fillStyle=gr;g.fillRect(0,alta?-285:0,W,alta?1920:1350);
g.drawImage(Q.I('d32'),205,430,1600*.72,1600*.72);const q=g.createLinearGradient(0,1080,0,1300);q.addColorStop(0,'rgba(11,10,16,0)');q.addColorStop(1,'rgba(11,10,16,.95)');g.fillStyle=q;g.fillRect(0,1080,W,900);
 play(205+(TELA.x+98)*.72,430+(TELA.y+200)*.72,44,0,WH);
 [0,1,3].forEach((i,k)=>{const w=222,h=262,y=440+k*282;S(()=>{g.translate(54,y);rr(-6,-6,w+12,h+12,28);g.fillStyle=WH;g.fill();rr(0,0,w,h,24);g.save();g.clip();const c=[[180,600,720,850],[90,560,960,1133],[60,430,960,1133]][k];g.imageSmoothingQuality='high';g.drawImage(mini(i),...c,0,0,w,h);g.restore()})});
 const a='5 ESTILOS',b='PARA VENDER';txt(a,540,196,fit(a,960),{c:WH});const z=fit(b,900);box(50,226,980,z*.72+64,26,P);txt(b,540,226+32+z*.72,z,{c:WH});const L=img('assets/logo-oficial.png');g.drawImage(L,560,1236,470,470*L.height/L.width)}
function quadro(t){B.resetPool();const g=B.M;B.setG(g);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.filter='none';g.save();try{if(t<-.5)capa(t<-1.5);else{t=Math.max(0,t);cena(t);marca(t)}}finally{B.setG(g);g.restore()}}
const ac=Q.mk(W,H,()=>{}),ax=ac.getContext('2d');
window.jpg=async(t,q)=>{const n=q!==false&&dentro(t,[1.5,2.3],[3.1,4.95],[T3-.5,T3+.16],[T6,T6+.45],[T7-.12,T7+.6])?6:1;for(let i=0;;i++){try{if(n==1)quadro(t);else{for(let k=0;k<n;k++){quadro(t+k/n*.5/30);ax.globalAlpha=1/(k+1);ax.drawImage(B.M.canvas,0,0)}B.M.setTransform(1,0,0,1,0,0);B.M.drawImage(ac,0,0)}break}catch(e){if(e?.then&&i<30)await e;else throw e}}return new Promise(r=>document.getElementById('c').toBlob(b=>{const f=new FileReader();f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)},'image/jpeg',.94))};
await Promise.all(['100px AB','100px MO','italic 100px PF','100px BG','100px PS','600 40px IN'].map(f=>document.fonts.load(f,'Á')));window.pronto=1;
