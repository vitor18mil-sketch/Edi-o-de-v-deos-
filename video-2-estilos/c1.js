// ---------- HOOK (0-4) e capítulo 1, vetorial (4-10)
import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,mix,rnd,S,rr,box,txt,tw,fit,play,cursor,seal,tag}from'./base.js';import{PI,beat,bg,fig,pouso,vivo,poseSalto,nuvem,estrela,saida}from'./comum.js';
const CZ='#4A4468';
function feed(des,vel){const g=B.g;S(()=>{g.translate(540,960);g.transform(1,-.10,.05,1,0,0);g.scale(1.18,1.18);const hs=[560,430,640,500];for(let c=0;c<2;c++){let y=-1700-(((des*(c?1.15:1))%2210)+2210)%2210;for(let i=0;i<9;i++){const h=hs[(i+c*2)%4],x=c?14:-474;if(y>-1000&&y<1000){const k=(i*3+c*5)%7;S(()=>{box(x,y,460,h,30,'#25213A');box(x+22,y+22,54,54,27,k==2?P:CZ);box(x+92,y+28,150+40*(k%3),16,8,CZ);box(x+92,y+54,96,12,6,'#322D4A');box(x+22,y+98,416,h-190,18,k==2?'#4A1FB0':k==5?'#221A3A':'#322D4A');play(x+230,y+98+(h-190)/2,42,0,k==2?P:'#5A5478');box(x+22,y+h-66,120,16,8,CZ);box(x+22,y+h-38,220,12,6,'#322D4A')})}y+=h+28}}if(vel>60)0})}
const punch=(s,x,y,sz,d,o={})=>{if(d<-.02)return;const e=spr(d+.02,3,11);txt(s,x,y+(1-e)*70,sz,{...o,sc:Math.max(.01,lerp(1.5,1,cl(e,0,1.08))),al:cl((d+.02)*25)})};
export function hook(t){const g=B.g;bg(K);
 // feed passando rápido; a mão freia
 const v=t<1.02?t*3900:1.02*3900+520*(1-Math.exp(-(t-1.02)*9))*(1);feed(v,0);g.fillStyle='rgba(11,10,16,.38)';g.fillRect(0,0,W,H);
 let G=g.createLinearGradient(0,150,0,820);G.addColorStop(0,'rgba(11,10,16,.95)');G.addColorStop(1,'rgba(11,10,16,.0)');g.fillStyle=G;g.fillRect(0,0,W,820);
 // luz roxa atrás dele
 G=g.createRadialGradient(540,1230,40,540,1230,720);G.addColorStop(0,'rgba(122,54,255,.62)');G.addColorStop(1,'rgba(122,54,255,0)');g.globalAlpha=E.out(pr(t,.2,1.1));g.fillStyle=G;g.fillRect(0,400,W,1520);g.globalAlpha=1;
 const sair=pr(t,3.34,3.98);
 // figura
 const chao=1590,HT=900;
 if(t<1.0){const k=Math.pow(pr(t,-.12,1),1.7),h=lerp(290,HT*1.02,k),f=t*2*PI*2.6,y=lerp(1080,chao,k)-Math.abs(Math.sin(f))*h*.045;sombra(540,lerp(1080,chao,k),h*.30);const s=Math.sin(f);
  fig('front',h,{x:540+s*h*.02,y,rot:s*.03,pose:{rel:{bE1:.34+.10*s,bE2:-1.25-.75*s,mE:-.2*s,bD1:-.34+.10*s,bD2:1.25-.75*s,mD:-.2*s,cabeca:-.05*s,tronco:.03*s},est:{bE2:.82+.12*s,bD2:.82-.12*s,cE:1-.24*Math.max(0,s),pE:1-.34*Math.max(0,s),cD:1-.24*Math.max(0,-s),pD:1-.34*Math.max(0,-s)}}})}
 else if(t<3.34){const d=t-1.0,F=[['pixel-art',.0],['editorial',0],['comic-pop',0],['3d-cinema',0]];sombra(540,chao,290);
  // no "cinco estilos", ele pisca pelos cinco
  const T0=1.52,DT=.135,i=Math.floor((t-T0)/DT);
  if(t>=T0&&i<4){const C=['#160B3D','#F1E1D6','#FF3D8B','#1B0F33'][i];g.save();g.globalAlpha=.94;const q=(t-T0)%DT/DT;g.fillStyle=C;g.beginPath();g.arc(540,1160,lerp(430,480,q),0,7);g.fill();g.restore();const n=F[i][0];fig(n,[830,890,820,890][i],{x:[540,520,470,560][i],y:chao-(i==0?40:0),nearest:i==0,pose:vivo(t),sx:1+.05*(1-q),sy:1+.05*(1-q)})}
  else{const w=t<T0?d:t-(T0+4*DT);const q=pouso(w,.12);const h=t<T0?0:0;fig('wave',HT,{x:520,y:chao,sx:1+q,sy:1-q,pose:{rel:{tronco:.02*Math.sin(t*4),cabeca:.05*Math.sin(t*4+1)+(t<T0?.06*Math.exp(-d*6):0),bD2:.26*Math.sin(t*12.566)*(t>T0?1:Math.exp(-d*5)),mD:.22*Math.sin(t*12.566-.7)*(t>T0?1:.4),bE1:.06*Math.sin(t*4)}}});
   if(d<.55&&t<T0){const p=pr(d,0,.5);for(const k of[0,.12]){const r=E.out(cl(p-k));g.strokeStyle=k?WH:P;g.globalAlpha=1-p;g.lineWidth=18*(1-p);g.beginPath();g.arc(745,845,40+r*560,0,7);g.stroke()}g.globalAlpha=1}}}
 else{const u=t-3.34;// agacha e pula
  if(u<.2){const c=E.io(pr(u,0,.17));sombra(540,chao,300);fig('front',HT,{x:540,y:chao,sx:1+.14*c,sy:1-.2*c,pose:{rel:{bE1:.15*c,bD1:-.15*c,cabeca:0}}})}
  else{const p=pr(u,.2,.66),y=lerp(chao,1330,E.out(p));sombra(540,chao,300*(1-p*.6));fig('jump',860,{x:540,y,sx:1-.1*(1-p),sy:1+.14*(1-p),pose:poseSalto(u)})}}
 // texto
 const x=68,a=fit('SEU NEGÓCIO EM',944),b=fit('5 ESTILOS',944),c=fit('DE ANIMAÇÃO',944);const y1=250+a*.7,y2=y1+b*.7+34,y3=y2+c*.7+34;
 S(()=>{const o=E.in(pr(t,3.5,3.85));g.translate(0,-o*900);
  punch('SEU',x+tw('SEU',a)/2,y1,a,t-.22);punch('NEGÓCIO',x+tw('SEU ',a)+tw('NEGÓCIO',a)/2,y1,a,t-.46);punch('EM',x+tw('SEU NEGÓCIO ',a)+tw('EM',a)/2,y1,a,t-1.2);
  const z=1+.05*beat(t)*(t>2?1:0);if(t>1.36){const q=spr(t-1.38,3,9);S(()=>{g.translate(x+tw('5',b)/2,y2-b*.35);g.scale(q*z,q*z);g.rotate((1-q)*-.6);box(-tw('5',b)*.62,-b*.45,tw('5',b)*1.24,b*.9,26,P);txt('5',0,b*.35,b*.96)})}
  punch('ESTILOS',x+tw('5 ',b)+tw('ESTILOS',b)/2+8,y2,b,t-1.72);punch('DE ANIMAÇÃO',x+472,y3,c,t-2.12)})}
export const sombra=(x,y,r,c='rgba(0,0,0,.42)')=>{const g=B.g;g.fillStyle=c;g.beginPath();g.ellipse(x,y+4,Math.max(1,r),Math.max(1,r*.13),0,0,7);g.fill()};

// ---------- 1 VETORIAL
const CL='#9560FF',ES='#5A1FD6',EE='#3A0FA0';
function hamb(x,y,s,u,t){const g=B.g;// camadas caem uma a uma, no tempo
 const L=[['pao1',.5],['alface',.75],['carne',1],['queijo',1.25],['tomate',1.5],['pao2',1.75]];const Y={pao1:0,alface:-52,carne:-92,queijo:-146,tomate:-166,pao2:-198};
 S(()=>{g.translate(x,y);const ap=L.reduce((a,[n,T])=>a+pouso(u-T-.16,.10),0)+(u>2.4?.05*beat(t):0);g.scale(s*(1+ap),s*(1-ap));
  for(const[n,T]of L){const d=u-T+.02;if(d<0)continue;const q=pr(d,0,.18),yy=Y[n]-(1-q*q)*900;S(()=>{g.translate(0,yy);const st=q<1?1.12:1;g.scale(1/st,st);
   if(n=='pao1'){box(-190,-60,380,70,30,'#E39A45');box(-190,-60,380,26,12,'#F6C27A')}
   if(n=='alface'){g.fillStyle='#46C46A';g.beginPath();g.moveTo(-212,-26);for(let i=0;i<=10;i++)g.quadraticCurveTo(-212+i*42.4-21,i%2?26:14,-212+i*42.4,-4);g.lineTo(212,-30);g.closePath();g.fill();box(-206,-34,412,20,10,'#6BE08B')}
   if(n=='carne'){box(-196,-46,392,64,30,'#6B2F1D');box(-196,-46,392,22,11,'#8A4129');for(let i=0;i<9;i++)box(-160+i*38,-14+(i%3)*7,14,7,4,'#4C1F12')}
   if(n=='queijo'){g.fillStyle='#FFB52E';g.beginPath();g.moveTo(-200,-14);g.lineTo(200,-14);g.lineTo(176,10);g.lineTo(96,10);g.lineTo(60,56);g.lineTo(22,10);g.lineTo(-120,10);g.lineTo(-146,34);g.lineTo(-172,10);g.closePath();g.fill()}
   if(n=='tomate'){for(const k of[-98,98]){box(k-92,-30,184,28,14,'#FF4B3E');box(k-80,-26,160,8,4,'#FF8A7A')}}
   if(n=='pao2'){g.fillStyle='#E39A45';g.beginPath();g.moveTo(-196,-14);g.bezierCurveTo(-200,-190,200,-190,196,-14);g.quadraticCurveTo(196,6,170,6);g.lineTo(-170,6);g.quadraticCurveTo(-196,6,-196,-14);g.fill();g.save();g.clip();g.fillStyle='#F6C27A';g.beginPath();g.ellipse(-50,-112,150,46,-.12,0,7);g.fill();g.restore();for(const[a,b,r]of[[-110,-88,.5],[-50,-116,-.3],[10,-98,.4],[70,-112,-.5],[120,-78,.7],[-20,-70,.1],[60,-66,-.2]])S(()=>{g.translate(a,b);g.rotate(r);g.fillStyle='#FFF1D2';g.beginPath();g.ellipse(0,0,12,7,0,0,7);g.fill()})}})}})}
function batata(x,y,s){const g=B.g;S(()=>{g.translate(x,y);g.scale(s,s);for(let i=0;i<8;i++)S(()=>{g.translate(-62+i*18,-120);g.rotate((i-3.5)*.06);box(-9,-70-(i*37%40),18,130,5,i%2?'#FFCB5C':'#F7B23C')});g.fillStyle=WH;g.beginPath();g.moveTo(-86,-110);g.quadraticCurveTo(0,-70,86,-110);g.lineTo(66,20);g.lineTo(-66,20);g.closePath();g.fill();play(4,-32,34,0,P)})}
function copo(x,y,s){const g=B.g;S(()=>{g.translate(x,y);g.scale(s,s);S(()=>{g.translate(18,-190);g.rotate(.16);box(-7,-90,14,130,6,WH)});box(-74,-196,148,26,12,WH);g.fillStyle=K;g.beginPath();g.moveTo(-66,-170);g.lineTo(66,-170);g.lineTo(50,20);g.lineTo(-50,20);g.closePath();g.fill();g.fillStyle=P;g.beginPath();g.moveTo(-61,-116);g.lineTo(61,-116);g.lineTo(54,-34);g.lineTo(-54,-34);g.closePath();g.fill();play(3,-75,26,0,WH)})}
export function c1(t){const g=B.g,u=t-4;bg(P);
 S(()=>{const cam=E.out(pr(u,-.3,1.2));g.translate(540,1400);const z=lerp(1.16,1,cam);g.scale(z,z);g.translate(-540,-1400);
 // sol e raios
 S(()=>{g.translate(700,900);g.rotate(u*.12);g.fillStyle='#8445FF';for(let i=0;i<14;i++){g.rotate(PI/7);g.beginPath();g.moveTo(0,0);g.lineTo(1700,-150);g.lineTo(1700,150);g.fill()}});g.fillStyle=CL;g.beginPath();g.arc(700,960,430+8*beat(t),0,7);g.fill();
 for(const[x,y,s,v]of[[120,560,1.1,14],[760,470,.8,22],[-300,700,.9,18],[1150,620,1.2,12]])nuvem(((x+u*v*3+400)%1700)-300,y,s,'#A67BFF');
 // cidade em duas camadas
 for(const[dx,c,hh,sd]of[[-u*10,'#6726EA',330,2],[-u*22,ES,210,7]])for(let i=-1;i<11;i++){const x=i*130+dx,h=hh+150*rnd(i+sd+20),e=spr(u+.15-i*.02,1.8,6);g.fillStyle=c;g.fillRect(x,1400-h*e,132,h*e+10);for(let a=0;a<3;a++)for(let b=0;b<4;b++)if(rnd(i*13+a*5+b*3+sd)>.45)box(x+20+a*34,1400-h*e+28+b*44,18,24,3,c==ES?'#7437F2':'#7A3BFA')}
 g.fillStyle=EE;g.fillRect(-200,1392,1500,700);g.fillStyle='#2C0A80';g.fillRect(-200,1392,1500,14);
 // balcão com toldo
 const e=spr(u-.12,1.9,7);S(()=>{g.translate(0,(1-e)*500);box(430,1180,570,226,18,WH);box(430,1180,570,34,12,'#DAD6E6');box(462,1240,506,140,14,'#ECE9F4');play(715,1310,46,0,P);
  });
 });
 hamb(715,1186,1.18,u,t);
 const b1=spr(u-2,2.6,8),b2=spr(u-2.25,2.6,8);if(b1>0)batata(920,1172,b1*.92);if(b2>0)copo(505,1172,b2*.80);
 // ele
 const F=1560;let x=235,HH=760,salta=null;
 if(u<.34){const p=pr(u,-.3,.34);const y=lerp(1310,F,E.in(p));fig('jump',lerp(860,730,p),{x:lerp(540,x,E.out(p)),y,pose:poseSalto(u+.6)})}
 else if(u<5.3){const q=pouso(u-.34,.2);sombra(x,F,190,'rgba(11,10,16,.35)');
  if(u<4.0){const hit=[.5,.75,1,1.25,1.5,1.75].reduce((a,T)=>a+(u>T+.14?Math.exp(-(u-T-.14)*12):0),0);const v=vivo(t);v.rel.bD1=-.16+.20*hit*-1+.05*Math.sin(t*3);v.rel.bD2=-.10*hit;v.rel.cabeca=.04*Math.sin(t*3)+.05*hit;v.rel.tronco=.03*hit;fig('point',HH,{x,y:F,sx:1+q,sy:1-q,pose:v})}
  else{const w=u-4,q2=pouso(w,.12),v=vivo(t);v.rel.bD2=.26*Math.sin(t*12.566);v.rel.mD=.2*Math.sin(t*12.566-.7);fig('wave',HH,{x,y:F,sx:1+q2,sy:1-q2,pose:v})}}
 else{const o=saida(u,x,F,HH,5.3);if(!o){sombra(x,F,190,'rgba(11,10,16,.35)');fig('front',HH,{x,y:F,pose:vivo(t)})}else if(!o.no){sombra(x,F,190,'rgba(11,10,16,.35)');fig('front',HH,{x,y:F,sx:1+.12*o.ag,sy:1-.18*o.ag,pose:{rel:{bE1:.15*o.ag,bD1:-.15*o.ag}}})}else{sombra(o.x,F,190*(1-o.q*.5),'rgba(11,10,16,.3)');salta=()=>fig('jump',o.h,{x:o.x,y:o.y,pose:poseSalto(u-5.44)})}}
 // textos da oferta
 const s1=fit('COMBO',944),s2=fit('DO DIA',620);const ty=378;
 [...'COMBO'].reduce((X,ch,i)=>{const w=tw(ch,s1),d=u-.42-i*.045,q=spr(d,2.6,8);if(d>0)txt(ch,X+w/2,ty+s1*.7-10*Math.max(0,Math.sin(t*12.566-i*.6))*(u>1?1:0),s1,{sy:Math.max(.01,q),sx:lerp(1.4,1,cl(q))});return X+w},68);
 const p2=E.expo(pr(u,.75,1.1));if(p2>0)S(()=>{const w=tw('DO DIA',118)+56;rr(68,ty+s1*.7+26,w*p2,122,20);g.fillStyle=K;g.fill();g.clip();txt('DO DIA',68+28,ty+s1*.7+26+103,118,{a:'left'})});
 const pr1=spr(u-2.5,2.5,8);if(pr1>0)S(()=>{g.translate(800,735);g.rotate(.07+.02*Math.sin(t*4));const z=pr1*(1+.05*beat(t));g.scale(z,z);S(()=>{g.translate(8,10);box(-205,-74,410,148,28,'rgba(11,10,16,.35)')});box(-205,-74,410,148,28,A);txt('R$ 29,90',0,32,86,{c:K})});
 const bt=spr(u-3.25,2.5,8);if(bt>0){const pc=u>3.95?Math.exp(-(u-3.95)*9):0;S(()=>{g.translate(700,1487);const z=bt*(1-.09*pc+.02*beat(t));g.scale(z,z);S(()=>{g.translate(0,10);box(-290,-64,580,128,64,'rgba(11,10,16,.45)')});box(-290,-64,580,128,64,WH);txt('PEÇA AGORA',26,24,64,{c:K});play(-236,0,26,0,P)});
  if(u>3.5&&u<4.9){const k=E.io(pr(u,3.5,3.9));S(()=>{g.globalAlpha=1-pr(u,4.6,4.9);cursor(lerp(1120,850,k),lerp(1640,1500,k),1.1,pc)});if(u>3.95){const r=pr(u,3.95,4.4);g.strokeStyle=WH;g.globalAlpha=1-r;g.lineWidth=10*(1-r);g.beginPath();g.arc(850,1500,20+150*E.out(r),0,7);g.stroke();g.globalAlpha=1}
   }
  if(u>3.95)for(let i=0;i<30;i++){const d=u-3.95;if(d>1.3)break;const a=-PI/2+(rnd(i)-.5)*2.6,v=700+900*rnd(i+40),k=(1-Math.exp(-2.6*d))/2.6;S(()=>{g.translate(715+Math.cos(a)*v*k,1150+Math.sin(a)*v*k+620*d*d);g.rotate(d*9*(rnd(i+7)-.5));const s=(16+22*rnd(i+9))*(1-pr(d,.7,1.3)),c=[WH,K,'#B79BFF',A][i%8==7?3:i%3];i%3?box(-s/2,-s/2,s,s*.6,s*.15,c):play(0,0,s*.7,0,c)})}}
 if(salta)salta();
 seal('1','ANIMAÇÃO PARA COMÉRCIO',u-.3,{bg:WH,fg:P,b2:K,f2:WH});tag('Hamburgueria fictícia · exemplo de portfólio','rgba(255,255,255,.9)',pr(u,.6,.9),1600)}
