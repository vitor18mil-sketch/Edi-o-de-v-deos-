// ---------- 4 COMIC POP: painéis, retícula, onomatopeia
import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,rnd,S,txt,tw,fit,seal,tag,play}from'./base.js';import{PI,bg,fig,saida,chegada,pouso,estrela,beat}from'./comum.js';import{andar}from'./boneco.js';
const RS='#FF3D8B',CI='#35D6F2';
const poly=(p,c,lw=14)=>{const g=B.g;g.beginPath();p.forEach(q=>g.lineTo(...q));g.closePath();if(c){g.fillStyle=c;g.fill()}if(lw){g.lineJoin='miter';g.lineWidth=lw;g.strokeStyle=K;g.stroke()}};
const ret=(x0,y0,x1,y1,st,f,c)=>{const g=B.g;g.fillStyle=c;g.beginPath();let r=0;for(let y=y0;y<y1;y+=st*.866,r++)for(let x=x0+(r%2)*st/2;x<x1;x+=st){const q=f(x,y)*st*.62;if(q>1){g.moveTo(x+q,y);g.arc(x,y,q,0,7)}}g.fill()};
const gib=(s,x,y,sz,o={})=>{const g=B.g,{c=WH,rot=0,sc=1,e=K,lw=.17,pr3=.07}=o;if(sc<=0)return;S(()=>{g.translate(x,y);g.rotate(rot);g.scale(sc,sc);g.transform(1,0,-.08,1,0,0);g.font=`${sz}px BG`;g.textAlign='center';g.lineJoin='round';g.strokeStyle=e;g.lineWidth=sz*lw;for(let i=6;i>=0;i--){g.strokeText(s,i*sz*pr3/6,i*sz*pr3/6)}g.fillStyle=c;g.fillText(s,0,0)})};
const lata=(x,y,s,c)=>{const g=B.g;S(()=>{g.translate(x,y);g.scale(s,s);g.lineWidth=9;g.strokeStyle=K;g.lineJoin='round';g.fillStyle=c;g.beginPath();g.moveTo(-66,-210);g.lineTo(66,-210);g.lineTo(80,-186);g.lineTo(80,-24);g.lineTo(64,0);g.lineTo(-64,0);g.lineTo(-80,-24);g.lineTo(-80,-186);g.closePath();g.fill();S(()=>{g.clip();g.fillStyle='rgba(255,255,255,.55)';g.fillRect(-60,-210,20,220);g.fillStyle='rgba(11,10,16,.28)';g.fillRect(44,-210,50,220)});g.stroke();g.fillStyle='#D8D8E2';g.beginPath();g.ellipse(0,-210,66,14,0,0,7);g.fill();g.stroke();g.fillStyle=WH;g.beginPath();g.arc(0,-106,48,0,7);g.fill();g.stroke();play(4,-106,34,0,P)})};
export function c4(t){const g=B.g,u=t-22;bg(P);
 ret(0,0,W,H,34,(x,y)=>cl((y-900)/1500+.16,0,.75),'#5316CC');
 S(()=>{g.translate(540,860);g.rotate(Math.floor(t*12)*.07);g.fillStyle='rgba(255,255,255,.12)';for(let i=0;i<18;i++){g.rotate(PI/9);g.beginPath();g.moveTo(0,0);g.lineTo(1700,-70);g.lineTo(1700,90);g.fill()}});
 const slam=(T,dx,dy,fn)=>{const d=u-T;if(d<0)return;const e=E.out(pr(d,0,.16));S(()=>{g.translate(dx*(1-e),dy*(1-e));fn(d)})};
 // painel 1: corrida
 const p1=[[40,352],[1040,382],[1040,1128],[40,1088]];
 slam(-.1,0,0,()=>{poly(p1,CI,0);S(()=>{g.beginPath();p1.forEach(q=>g.lineTo(...q));g.clip();
   let G=g.createLinearGradient(0,350,0,1100);G.addColorStop(0,'#1FB9E8');G.addColorStop(1,'#A9F0FF');g.fillStyle=G;g.fillRect(0,300,W,900);ret(20,340,1070,800,26,(x,y)=>cl((760-y)/900,0,.6),'#0F93D0');
   // prédios em velocidade
   for(let i=0;i<9;i++){const x=((i*190-u*620)%1710+1710)%1710-250,h=150+170*rnd(i);g.fillStyle='#FFFFFF';g.strokeStyle=K;g.lineWidth=7;g.beginPath();g.moveTo(x,1010);g.lineTo(x+34,1010-h);g.lineTo(x+180,1010-h);g.lineTo(x+146,1010);g.closePath();g.fill();g.stroke();for(let k=0;k<4;k++)for(let j=0;j<2;j++){if(k*46+70>h)continue;g.fillStyle=(i+k+j)%3?'#BFE9F6':RS;g.fillRect(x+46+j*48-(k*46)/h*30,1010-h+28+k*46,26,26)}}
   g.fillStyle='#FFFFFF';g.fillRect(0,1004,W,300);g.fillStyle=K;g.fillRect(0,1000,W,9);
   g.fillStyle=K;for(let i=0;i<22;i++){const v=2300+900*rnd(i+4),L=200+330*rnd(i+2),x=W+200-((u*v+rnd(i)*2600)%2600),y=400+rnd(i+8)*690;g.beginPath();g.moveTo(x,y);g.lineTo(x+L,y-3-5*rnd(i));g.lineTo(x+L,y+3+5*rnd(i));g.fill()}});poly(p1,null,16)});
 // painel 2: oferta
 const p2=[[40,1122],[1040,1162],[1040,1572],[40,1572]];
 slam(1.0,0,900,()=>{poly(p2,RS,0);S(()=>{g.beginPath();p2.forEach(q=>g.lineTo(...q));g.clip();ret(20,1110,1070,1600,28,(x,y)=>cl((x-300)/1100,0,.66),'#D81B6A')});poly(p2,null,16)});
 // balão
 const b=spr(u-.55,2.8,8)*(1-pr(u,5.35,5.5));if(b>0)S(()=>{g.translate(214,462);g.scale(b*.84,b*.84);g.rotate(-.05+.02*Math.sin(t*9));g.fillStyle=WH;g.strokeStyle=K;g.lineWidth=11;g.lineJoin='round';g.beginPath();g.ellipse(0,0,176,96,0,.42,PI*2+.12);g.lineTo(252,62);g.closePath();g.fill();g.stroke();gib('CORRE!',-2,36,104,{c:RS,lw:.09,pr3:.03})});
 // ele
 const F=1088,HH=720,X=455;const e=chegada(u,X,F,HH,.36),s=saida(u,X,F,HH),f=t*2*PI*1.9;let po=andar('comic-pop',f,{corre:1,A:.84,K:1.1});po.rel.bE1=.35*Math.cos(f);po.rel.bE2=.2*Math.cos(f);const hit=u>2?Math.exp(-(u-2)*6):0;po.rel.bD1=.07*Math.sin(f)-.1*hit;po.rel.cabeca=.03*Math.sin(f*2);
 const o=e||s;if(o&&(o.no||e))fig('comic-pop',o.h,{x:o.x,y:o.y,pose:po});else{const b=s?s.ag:0;const y=F-Math.abs(Math.sin(f))*16;g.fillStyle='rgba(11,10,16,.9)';g.beginPath();g.ellipse(X,F+4,190,15,0,0,7);g.fill();fig('comic-pop',HH,{x:X,y,pose:po,perna:585,suav:.8*pr(u,.36,.7)*(1-pr(u,5.0,5.4)),sx:1+.03*Math.cos(f*2)+.05*b,sy:1-.03*Math.cos(f*2)-.1*b});
  // poeirinha
  for(let i=0;i<5;i++){const q=((u*3+i*.2)%1);g.fillStyle=WH;g.strokeStyle=K;g.lineWidth=5;g.beginPath();g.arc(X-150-q*260-i*8,F-14-q*36,(34-10*rnd(i))*Math.sin(Math.min(1,q+.2)*PI),0,7);g.fill();g.stroke()}}
 // POW na ponta do dedo
 const w=u-2;if(w>0&&w<1.25){const q=spr(w,3,8)*(1-pr(w,1.05,1.25));S(()=>{g.translate(880,640);g.scale(q,q);g.rotate(.12);estrela(10,14,190,112,12,.1+w*.2,K);estrela(0,0,186,108,12,.1+w*.2,A);estrela(0,0,146,92,12,.2+w*.2,WH);gib('POW!',0,40,120,{c:RS})})}
 // latas: leve 3, pague 2
 const L=[2.5,2.75,3];L.forEach((T,i)=>{const d=u-T;if(d<0)return;const q=pr(d,0,.12),z=pouso(d-.12,.16);S(()=>{const x=632+i*140,y=1548;g.translate(x,y-(1-q*q)*760);g.scale(1+z,1-z);g.rotate((i-1)*.03);lata(0,0,1.0,[WH,WH,'#B79BFF'][i])});if(d>.1&&d<.35){const r=pr(d,.1,.35);S(()=>{g.globalAlpha=1-r;g.strokeStyle=WH;g.lineWidth=9;for(let k=0;k<8;k++){const a=PI+k*PI/7,x=632+i*140;g.beginPath();g.moveTo(x+Math.cos(a)*(80+60*r),1550+Math.sin(a)*(60+50*r));g.lineTo(x+Math.cos(a)*(110+110*r),1550+Math.sin(a)*(90+90*r));g.stroke()}})}});
 const a1=spr(u-1.65,2.6,9),a2=spr(u-3.25,2.6,9);if(a1>0)gib('LEVE 3',286,1322,164,{sc:a1,rot:-.05});if(a2>0)gib('PAGUE 2',282,1504,134,{sc:a2*(1+.04*beat(t)),rot:-.05,c:WH});
 const gr=u-3.6;if(gr>0){const q=lerp(2.4,1,E.out(pr(gr,0,.14)));S(()=>{g.globalAlpha=pr(gr,0,.06);g.translate(890,1240);g.scale(q,q);g.rotate(.13);estrela(6,8,138,106,16,0,K);estrela(0,0,134,102,16,0,P);gib('GRÁTIS!',-2,21,60,{lw:.2})})}
 seal('4','COMIC POP',u-.2,{bg:WH,fg:P,b2:K,f2:WH});tag('Loja fictícia · exemplo de portfólio','rgba(255,255,255,.95)',pr(u,.6,.9),1628)}
