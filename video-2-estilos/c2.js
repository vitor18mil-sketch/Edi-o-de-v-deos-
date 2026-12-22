// ---------- 2 PIXEL ART: tudo desenhado em 216x384 e ampliado 5x sem suavizar
import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,rnd,S,layer,seal,tag}from'./base.js';import{PI,fig,saida,chegada,AR,poseSalto}from'./comum.js';
const w=216,h=384,Q=5,CH=292;
const px=(x,y,a,b,c)=>{B.g.fillStyle=c;B.g.fillRect(Math.round(x),Math.round(y),Math.round(a),Math.round(b))};
const spt=(m,p,x,y,k=1)=>{x=Math.round(x);y=Math.round(y);m.forEach((l,j)=>[...l].forEach((c,i)=>{if(p[c])px(x+i*k,y+j*k,k,k,p[c])}))};
const pt=(s,x,y,sz,c,sd='#0B0A10')=>{const g=B.g;g.font=`${sz}px PS`;g.textAlign='left';g.textBaseline='top';x=Math.round(x);y=Math.round(y);if(sd){g.fillStyle=sd;for(const[a,b]of[[-1,0],[1,0],[0,-1],[0,1],[1,2],[0,2],[2,2],[2,1]]){const q=sz>8?2:1;g.fillText(s,x+a*q,y+b*q)}}g.fillStyle=c;g.fillText(s,x,y)};
const DN=['....1111111.....','..11222222211...','.12222322222231.','.12232222223221.','1222222111222221','1232221...122231','1222221...122221','1423222111222321','1442222222232241','.14442223222441.','.14444444444441.','..114444444411..','....11111111....'],DC={1:'#2B1230',2:'#FF5FA8',3:'#FFF4D6',4:'#E8A050'};
const MO=['.1111.','122231','123241','123241','122231','.1111.'],MC={1:'#7A4A00',2:'#FFD60A',3:'#FFF6B0',4:'#C98A00'};
const hits=[1,2,3,4];
export function c2(t){const u=t-10,g0=B.g;const uq=Math.floor(u*15)/15,c=layer(()=>{const g=B.g;g.imageSmoothingEnabled=false;
 // céu em faixas com pontilhado
 const F=['#0E0A2E','#1B0F4A','#33176E','#5A1FA8','#8A35D0','#C24BC8'];const fh=52;F.forEach((c,i)=>{px(0,i*fh,w,fh+2,c);if(i)for(let y=0;y<10;y++)for(let x=(y%2);x<w;x+=y<4?4:2)if(y<7||(x+y)%4)px(x+(y%4>1?2:0),i*fh-10+y,1,1,c)});
 for(let i=0;i<46;i++){const tw=Math.floor(uq*4+i)%5;if(tw)px(rnd(i)*w,rnd(i+60)*170,1,1,tw==1?'#FFFFFF':'#A98BFF')}
 // lua em degraus
 for(let y=-19;y<20;y++){const r=Math.floor(Math.sqrt(400-y*y));px(168-r,150+y,r*2,1,'#F3E9FF');if(y>-14&&y<14)px(168-r+2,150+y,Math.max(0,r*.5),1,'#FFFFFF')}px(172,143,5,4,'#CDB8F0');px(160,157,7,4,'#CDB8F0');px(176,158,3,3,'#CDB8F0');
 // cidade em duas camadas
 for(const[v,col,bh,win,sd]of[[6,'#2A1260',60,'#6B3BD8',3],[16,'#170A3C',34,'#FF7AC8',11]]){const o=Math.floor(uq*v);for(let i=0;i<12;i++){const n=i+Math.floor(o/26),x=i*26-(o%26),b=bh+Math.floor(44*rnd(n+sd));px(x,CH-b,25,b,col);if(rnd(n+sd+5)>.6)px(x+11,CH-b-8,2,8,col);for(let a=0;a<3;a++)for(let k=0;k<b/9-1;k++)if(rnd(n*7+a*3+k*11+sd)>.55)px(x+4+a*7,CH-b+5+k*9,3,4,win)}}
 // chão de blocos
 px(0,CH,w,h-CH,'#3A1580');px(0,CH,w,5,'#8F5BFF');px(0,CH+5,w,2,'#1C0A48');{const o=Math.floor(uq*30)%24;for(let r=0;r<8;r++)for(let i=-1;i<11;i++){const x=i*24-o+(r%2)*12,y=CH+8+r*11;px(x,y,22,9,'#5A24C4');px(x,y,22,2,'#7A3BF0');px(x,y+7,22,2,'#43189A')}}
 // bloco com o play
 const hb=hits.reduce((a,H)=>a+(u>=H&&u<H+.22?Math.sin((u-H)/.22*PI):0),0),bx=98,by=122-Math.round(hb*7);const ap=spr(uq-.1,2,8);if(ap>0){const y=by-Math.round((1-ap)*150);px(bx,y,20,20,'#0B0A10');px(bx+1,y+1,18,18,'#7A36FF');px(bx+1,y+1,18,2,'#B79BFF');px(bx+1,y+1,2,18,'#B79BFF');px(bx+1,y+17,18,2,'#4A1FB0');px(bx+17,y+1,2,18,'#4A1FB0');for(let i=0;i<7;i++)px(bx+7+i,y+4+Math.ceil(i/2*1.6),1,12-2*Math.ceil(i/2*1.6),'#FFFFFF');for(const[a,b]of[[3,3],[16,3],[3,16],[16,16]])px(bx+a,y+b,1,1,'#0B0A10')}
 // moedas e donuts que saem do bloco
 hits.forEach((H,n)=>{const d=uq-H;if(d<0)return;for(let i=0;i<6;i++){const a=(i-2.5)*22,yy=by-6-120*d+190*d*d;if(yy<CH&&d<1.3){const fr=Math.floor(d*12+i)%4,cx=bx+10+a*d;fr%2?px(cx,yy-3,2,6,'#FFD60A'):spt(MO,MC,cx-3,yy-3)}}
  for(const sd of n==0?[]:[-1,1]){const T=.95,xx=(sd<0?88:98)+sd*84*Math.min(1,d/T),gx=xx;let yy=by-10-150*d+ (CH-24-by+10+150*T)/(T*T)*d*d;const base=CH-24-(n-1)*19;if(d>T){const b=d-T;yy=base-Math.max(0,Math.abs(Math.sin(b*9))*10*Math.exp(-b*5))}spt(DN,DC,gx,Math.min(yy,base),2)}});
 // personagem
 const FX=108,HF=124;let x=FX,y=CH+1,po=null,sx=1,sy=1;const e=chegada(uq,540,CH*Q,620),s=saida(u,540,CH*Q,620);
 const PE={abs:{cE:-.16,pE:-.20,cD:.16,pD:.20},mund:{peE:.42,peD:-.02},rel:{}};
 if(e){y=e.y/Q;po=poseSalto(u+.5)}
 else if(s&&s.no){y=s.y/Q;po=poseSalto(uq-5.4)}
 else{// pulo em cada batida cheia: sobe .34 s antes, bate no bloco e cai
  let alt=0,ag=0;for(const H of hits){const d=uq-H;if(d>-.30&&d<.36){alt=Math.max(alt,31*(1-Math.pow(d<0?d/.30:d/.36,2)))}if(d>=-.42&&d<=-.30)ag=1;if(d>=.36&&d<.47)ag=.8}if(s)ag=s.ag;
  if(alt>2){y-=alt;po=poseSalto(uq)}else{const b=Math.floor(uq*4)%2;po={...PE,rel:{bE1:.12-b*.12,bD1:-.12+b*.12,cabeca:b?.04:-.04}};sy=1-.10*ag-(b?.012:0);sx=1+.08*ag}}
 for(let i=0;i<3;i++)px(x-26+i*3,CH-0+i,52-i*6,1,'rgba(11,10,16,.45)');
 fig('pixel-art',HF,{x,y:Math.round(y),nearest:1,pose:po,sx,sy});
 // estrelinhas do impacto
 for(const H of hits){const d=uq-H;if(d>=0&&d<.28)for(let i=0;i<8;i++){const a=i*PI/4,r=14+d*70;px(108+Math.cos(a)*r*1.2,by+20+Math.sin(a)*r*.5,3,3,i%2?'#FFFFFF':'#58E8FF')}}
 // HUD e oferta
 if(u<3){const n=Math.floor(cl((u-.35)*22,0,15)),a='OFERTA'.slice(0,n),b='RELAMPAGO'.slice(0,Math.max(0,n-6));const bl=u>1&&Math.floor(u*8)%2;pt(a,36,68,24,bl?'#58E8FF':'#FFFFFF','#7A36FF');pt(b,36,103,16,'#FFFFFF','#7A36FF');if(b.length>3)for(const[x,y]of[[90,99],[92,97],[94,97],[96,99]])px(x-0,y,2,2,'#FFFFFF')}
 else{const d=uq-3,z=d<.1?40:32;const q=Math.floor(uq*8)%2;px(20,68,176,46,'#0B0A10');px(22,70,172,42,q?'#FF3D8B':'#7A36FF');px(22,70,172,2,'#FFFFFF');pt('-50%',108-z*2+z/16,z==40?72:76,z,'#FFFFFF')}
 const s1=Math.max(0,9-Math.floor(Math.max(0,u)*1.6));pt('00:0'+s1,20,302,8,'#FFFFFF');
 if(u>=4){const d=uq-4,yy=d<.14?298:300;px(104,yy,96,20,'#0B0A10');px(105,yy+1,94,18,'#FFD60A');pt('R$ 9,90',108+18-3,yy+6,8,'#0B0A10',null)}else{spt(MO,MC,150,303);pt('x'+String(Math.floor(cl(u,0,9))*6).padStart(2,'0'),160,302,8,'#FFFFFF')}
 },w,h);
 S(()=>{const g=B.g;g.imageSmoothingEnabled=false;const d=hits.map(H=>t-10-H).filter(d=>d>=0&&d<.25)[0];const k=d===undefined?0:Math.round(2*(1-d/.25))*(Math.floor(t*30)%2?1:-1)*Q;g.drawImage(c,-Q,k-Q,w*Q+Q*2,h*Q+Q*2)});
 seal('2','PIXEL ART',u-.2,{bg:P,fg:WH,b2:K,f2:WH});tag('Loja fictícia · exemplo de portfólio','rgba(255,255,255,.92)',pr(u,.6,.9),1638)}
