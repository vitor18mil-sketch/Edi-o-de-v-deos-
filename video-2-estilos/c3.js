// ---------- 3 EDITORIAL: creme, rosé e ouro; linhas que se desenham
import*as B from'./base.js';import{W,H,P,K,WH,cl,lerp,pr,E,spr,rnd,S,rr,box,txt,tw,seal,tag}from'./base.js';import{PI,bg,fig,saida,chegada,pouso,chispa}from'./comum.js';import{andar}from'./boneco.js';import{sombra}from'./c1.js';
const OU='#B8864B',TX='#2A1F1C',RO='#EBCFC4',CR='#F7EEE6';
const ouro=(x0,y0,x1,y1,t)=>{const G=B.g.createLinearGradient(x0,y0,x1,y1),s=((t*.35)%1.6)-.3;G.addColorStop(0,'#A8763C');for(const[k,c]of[[-.14,'#B8864B'],[0,'#FFF1CF'],[.14,'#C2925A']])if(s+k>0.01&&s+k<.99)G.addColorStop(s+k,c);G.addColorStop(1,'#9C6B34');return G};
const tr=(len,p,fn)=>{if(p<=0)return;const g=B.g;S(()=>{if(p<1)g.setLineDash([len*p,len*2]);g.beginPath();fn();g.stroke()})};
export function c3(t){const g=B.g,u=t-16;bg(CR);
 // câmera acompanha a caminhada; tudo passa em camadas
 const an=u<.4?0:lerp(0,1,(u-.4)/3.3),z=u<3.7?an:1+.0*(u-3.7),fr=E.out(pr(u,3.3,4.1));const ciclos=2.75,V=1;const dist=1500*Math.min(1,cl((u-.4)/3.35));
 S(()=>{// parede com arcos
  for(let i=-1;i<6;i++){const x=i*470+60-dist*.42;const G=g.createLinearGradient(0,420,0,1500);G.addColorStop(0,i%2?'#E9C9BC':'#F1DDD2');G.addColorStop(1,i%2?'#F3DED4':'#F8EBE2');g.fillStyle=G;g.beginPath();g.moveTo(x,1500);g.lineTo(x,835);g.arc(x+180,835,180,PI,0);g.lineTo(x+360,1500);g.fill();g.lineWidth=2.5;g.strokeStyle=OU;g.globalAlpha=.55;g.beginPath();g.moveTo(x-16,1500);g.lineTo(x-16,835);g.arc(x+180,835,196,PI,0);g.lineTo(x+376,1500);g.stroke();g.globalAlpha=1}});
 // piso
 let G=g.createLinearGradient(0,1500,0,1920);G.addColorStop(0,'#E6C8BB');G.addColorStop(1,'#F3E2D8');g.fillStyle=G;g.fillRect(0,1500,W,420);g.fillStyle=OU;g.fillRect(0,1498,W,3);g.strokeStyle='rgba(184,134,75,.35)';g.lineWidth=2;for(let i=-8;i<30;i++){const x=i*200-dist*.95+200;g.beginPath();g.moveTo(x,1501);g.lineTo(540+(x-540)*1.9,1920);g.stroke()}
 // folhas de linha
 S(()=>{g.lineWidth=3;g.strokeStyle=OU;for(const[bx,k,h]of[[1130,.8,560],[2060,.8,470]]){const x=bx-dist*.86;if(x<-200||x>W+200)continue;for(let j=-2;j<3;j++){g.beginPath();g.moveTo(x,1500);const a=j*.20+.03*Math.sin(t*1.6+j),L=h*(1-.1*Math.abs(j)),ex=x+Math.sin(a)*L,ey=1500-Math.cos(a)*L;g.quadraticCurveTo(x,1500-L*.5,ex,ey);g.stroke();for(let s=.3;s<1;s+=.12)for(const sd of[-1,1]){const px=lerp(x,ex,s*s*.6+s*.4),py=lerp(1500,ey,s);g.beginPath();g.moveTo(px,py);g.quadraticCurveTo(px+sd*30,py-34,px+sd*46*(1.2-s*.5),py-62);g.quadraticCurveTo(px+sd*10,py-44,px,py);g.stroke()}}}});
 // pedestal e anel chegam com a câmera
 const PX=835+1500-dist;if(PX<W+300){const g2=g.createLinearGradient(PX-120,0,PX+120,0);g2.addColorStop(0,'#FFFDF9');g2.addColorStop(.5,'#F6E9E0');g2.addColorStop(1,'#D9B7A8');sombra(PX,1500,165,'rgba(120,70,50,.22)');g.fillStyle=g2;g.fillRect(PX-104,1130,208,370);g.fillStyle='#FFFDFA';g.fillRect(PX-126,1104,252,30);g.fillStyle=OU;g.fillRect(PX-126,1134,252,3);
  const d=pr(u,2.7,4.1),fl=Math.sin(t*2)*8,cy=955+fl;S(()=>{g.translate(PX,cy);const gi=Math.sin(t*1.3)*.10;g.rotate(gi);g.strokeStyle=ouro(-130,-130,130,130,t);g.lineCap='round';g.lineWidth=15;tr(740,d,()=>g.arc(0,24,112,-PI/2+.22,PI*1.5-.22));g.lineWidth=4;tr(600,d,()=>g.arc(0,24,90,-PI/2+.1,PI*1.5-.1));
   const e=pr(u,3.3,3.95);g.lineWidth=5;g.lineJoin='round';if(e>0){g.fillStyle=`rgba(255,255,255,${.85*e})`;g.beginPath();g.moveTo(-62,-140);g.lineTo(-36,-176);g.lineTo(36,-176);g.lineTo(62,-140);g.lineTo(0,-74);g.fill()}
   tr(380,e,()=>{g.moveTo(0,-74);g.lineTo(-62,-140);g.lineTo(-36,-176);g.lineTo(36,-176);g.lineTo(62,-140);g.closePath()});g.lineWidth=3;tr(420,e,()=>{g.moveTo(-62,-140);g.lineTo(62,-140);g.moveTo(-36,-176);g.lineTo(-20,-140);g.lineTo(0,-74);g.lineTo(20,-140);g.lineTo(36,-176);g.moveTo(-20,-140);g.lineTo(0,-176);g.lineTo(20,-140)})});
  if(u>3.8)for(let i=0;i<7;i++){const q=(t*.9+rnd(i)*3)%1.2;if(q<1)chispa(PX+(rnd(i+3)-.5)*330,cy-60+(rnd(i+9)-.5)*330,(16+30*rnd(i+5))*Math.sin(q*PI),i%3?'#FFFFFF':OU)}}
 // ele
 const F=1500,HH=800,X=330;const e=chegada(u,X,F,HH,.4),s=saida(u,X,F,HH);const fase=lerp(PI*.0,ciclos*2*PI,cl((u-.4)/3.35));let po=andar('editorial',fase,{A:.42*lerp(1,.62,fr)});po.rel.bE1=.38*Math.cos(fase)*(1-fr*.7);po.rel.bD1=-.42*(1-fr)+.05*Math.sin(t*2)-.05*fr;po.rel.bD2=-.5*(1-fr);po.rel.mD=.2*(1-fr)+.06*Math.sin(t*3)*fr;po.rel.cabeca=-.02*Math.sin(fase*2)+.03*Math.sin(t*2)*fr;
 const o=e||s;if(o){if(o.no||e){const m=e?1:o.q;po=andar('editorial',e?.0:fase,{A:.42+.28*m});po.rel.bE1=.5+.3*m;po.rel.bD1=-.5*m;po.abs.pE-=.5*m;po.rel.cabeca=0}sombra(o.x,F,210*(1-.4*(o.no?o.q:1-(o.p||0))),'rgba(120,70,50,.22)');fig('editorial',o.h,{x:o.x,y:o.y,pose:po,sy:1-.12*(o.ag||0),sx:1+.07*(o.ag||0)})}
 else{const q=pouso(u-.4,.10);sombra(X,F,210,'rgba(120,70,50,.22)');fig('editorial',HH,{x:X,y:F,pose:po,sx:1+q,sy:1-q})}
 // tipografia
 const lin=(st,x,y,sz,d,o)=>{const p=E.out(pr(d,0,.7));if(p<=0)return;S(()=>{g.beginPath();g.rect(0,y-sz*1.02,W,sz*1.34);g.clip();txt(st,x,y+(1-p)*sz*1.2,sz,o)})};
 lin('Brilho',64,498,178,u-.5,{f:'PF',st:'italic',c:TX,a:'left'});lin('que conta histórias',70,580,68,u-.8,{f:'PF',st:'italic',c:OU,a:'left'});
 const pl=E.out(pr(u,1.1,1.8));g.fillStyle=OU;g.fillRect(70,614,430*pl,3);
 const p2=pr(u,4.0,4.5);if(p2>0){lin('Anel Aurora',PX,1236,36,u-4,{f:'PF',st:'italic',c:TX});lin('R$ 189',PX,1310,62,u-4.15,{f:'PF',w:600,c:TX});S(()=>{g.globalAlpha=pr(u,4.4,4.7);g.fillStyle=P;rr(PX-86,1346,172,50,25);g.fill();txt('COMPRAR',PX,1379,23,{f:'MO',c:WH,ls:2})})}
 seal('3','EDITORIAL PREMIUM',u-.2,{bg:P,fg:WH,b2:TX,f2:CR});tag('Joalheria fictícia · exemplo de portfólio','rgba(42,31,28,.82)',pr(u,.6,.9),1580)}
