// ---------- FECHO (34-40): pousa no play gigante e troca de estilo na batida
import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,rnd,S,img,box,txt,tw,fit,play}from'./base.js';import{PI,bg,fig,chegada,pouso,vivo,poseSalto,beat}from'./comum.js';import{andar}from'./boneco.js';
const EST=[['wave','VETORIAL',1],['pixel-art','PIXEL ART',1],['editorial','EDITORIAL',.97],['comic-pop','COMIC POP',.92],['3d-cinema','CINEMA 3D',.98]];
function laje(x,y,r,e,c1,c2,c3){const g=B.g,k=.40;const cam=()=>{const q=r*.16,R=r-q*1.6;g.beginPath();for(let i=0;i<3;i++){const a=i*2*PI/3;g.lineTo(Math.cos(a)*R,Math.sin(a)*R)}g.closePath();return q*2};for(let i=e;i>=0;i-=3)S(()=>{g.translate(x,y+i);g.scale(1,k);const w=cam();g.lineJoin='round';g.lineWidth=w;g.fillStyle=g.strokeStyle=i>=3?c2:c1;g.fill();g.stroke()});S(()=>{g.translate(x,y);g.scale(.80,k*.80);const w=cam();g.lineJoin='round';g.lineWidth=5;g.strokeStyle=c3;g.stroke()})}
export function fim(t){const g=B.g,u=t-34;bg(K);const PO=.38;
 const G=g.createRadialGradient(540,1000,40,540,1000,900);G.addColorStop(0,'rgba(122,54,255,.42)');G.addColorStop(1,'rgba(122,54,255,0)');g.fillStyle=G;g.fillRect(0,0,W,H);
 for(let i=0;i<14;i++){const y=((rnd(i)*1900-u*(24+30*rnd(i+5)))%1900+1900)%1900;S(()=>{g.globalAlpha=.10+.12*rnd(i+2);play(rnd(i+9)*W,y,14+34*rnd(i+4),rnd(i)*6+u*.2,P)})}
 const F=1030,q=pouso(u-PO,1),af=u>PO?26*Math.exp(-(u-PO)*7)*Math.cos((u-PO)*22):0,LY=1004+af+4*beat(t)*(u>1?1:0);
 const apar=E.out(pr(u,-.15,.2));
 S(()=>{g.translate(540,LY+40);g.scale(apar,apar);g.translate(-540,-LY-40);laje(505,LY+18,390,46,P,'#4315A8','rgba(245,245,240,.55)')});
 if(u>PO){const p=pr(u,PO,PO+.6);S(()=>{g.translate(540,LY+20);g.scale(1,.4);for(const k of[0,.18]){const z=E.out(cl(p-k));g.globalAlpha=(1-p)*.9;g.strokeStyle=k?WH:P;g.lineWidth=20*(1-p);g.beginPath();g.arc(0,0,200+z*620,0,7);g.stroke()}})}
 // troca de estilo: 1.5 a 4.0, a cada meia batida
 const T0=1.5,DT=.5,i=Math.floor((u-T0)/DT),HH=560,h0=u<T0?0:i;const d=u<T0?u-PO:(u-T0)-Math.min(i,5)*DT;
 const e=chegada(u,540,F,HH*.96,PO);
 if(e)fig('jump',e.h,{x:e.x,y:e.y,pose:poseSalto(u+.5)});
 else{const n=u<T0||i>4?0:i,[a,,k]=EST[n];const z=pouso(d,.11);g.fillStyle='rgba(11,10,16,.45)';g.beginPath();g.ellipse(540,F+af,150,26,0,0,7);g.fill();
  let po=vivo(t);if(n==0){po.rel.bD2=.26*Math.sin(t*12.566);po.rel.mD=.2*Math.sin(t*12.566-.7)}if(n==2){po=andar('editorial',.5+t*2,{A:.30});po.rel.bD1=-.1}if(n==3)po=andar('comic-pop',t*9,{corre:1,A:.8});if(n==4)po.rel.bE2=.24*Math.sin(t*12.566);
  fig(a,HH*k,{x:540+(n==3?-30:n==2?-20:0),y:F+af-(n==1?18+14*Math.abs(Math.sin(t*6.28)):0),nearest:n==1,pose:po,sx:1+z,sy:1-z});
  if(u>=T0&&i<=5&&d<.28){const p=d/.28;S(()=>{g.globalAlpha=1-p;for(let j=0;j<10;j++){const a=j*PI/5+.3,r=230+190*E.out(p);play(540+Math.cos(a)*r,800+Math.sin(a)*r*.95,22*(1-p*.6),a,j%2?P:WH)}})}}
 // pergunta
 const pu=(s,y,sz,T,o={})=>{const e=spr(u-T,2.8,10);if(e<=0)return;txt(s,540,y+(1-e)*46,sz,{...o,sc:lerp(1.35,1,cl(e)),al:cl((u-T)*20)})};
 const s1=fit('QUAL ESTILO COMBINA',944),s2=fit('COM SEU NEGÓCIO?',944);pu('QUAL ESTILO COMBINA',232+s1*.73,s1,.5);
 const y2=232+s1*.73+26;const pb=E.expo(pr(u,1.25,1.6));if(pb>0)S(()=>{const h=s2*.73+44,w=952;g.beginPath();g.roundRect(64,y2,w*pb,h,22);g.fillStyle=P;g.fill();g.clip();const z=fit('COM SEU NEGÓCIO?',w-60);txt('COM SEU NEGÓCIO?',540,y2+h/2+z*.36,z)});
 // números para comentar
 EST.forEach(([,n],j)=>{const e=spr(u-.95-j*.07,2.6,9);if(e<=0)return;const on=u>=T0&&i==j,x=64+j*193.2,y=1200,w=179;S(()=>{g.translate(x+w/2,y+48);const z=e*(on?1.07:1);g.scale(z,z);box(-w/2,-48,w,96,20,on?P:'#2A2A30');txt(String(j+1),0,0,46,{c:WH});txt(n,0,33,25,{f:'MO',c:on?WH:'#CFCBDD'})})});
 const cm=E.out(pr(u,1.9,2.3));if(cm>0)txt('Comente o número do seu estilo',540,1342+(1-cm)*24,32,{f:'IN',w:600,c:WH,al:cm});
 // assinatura
 const L=img('assets/logo-oficial.png'),l=E.out(pr(u,2.0,2.5));if(l>0)S(()=>{g.globalAlpha=l;const w=620,h=w*L.height/L.width;g.drawImage(L,540-w/2,1368+(1-l)*50,w,h);txt('@vitorantonio.edita',540,1368+h+58+(1-l)*50,38,{f:'IN',w:600,c:WH})});
 const c=spr(u-3.5,2.5,9);if(c>0)S(()=>{g.translate(540,1640);const z=c*(1+.03*beat(t));g.scale(z,z);const w=tw('Orçamento na DM',50)+140;box(-w/2,-52,w,104,52,WH);txt('Orçamento na DM',22,18,50,{c:K});g.fillStyle=A;g.beginPath();g.arc(-w/2+52,0,15,0,7);g.fill()})}
