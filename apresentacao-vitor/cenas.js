import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,mix,rnd,S,img,clip,rr,box,txt,tw,fit,play,cursor,handles,seal,tag,rise,layer}from'./base.js';
import{cine}from'./cinema.js';
const beat=t=>Math.exp(-((t%.5+.5)%.5)*9);const PI=Math.PI;const VIT='assets/vitor.png',LOGO='assets/logo-va.png';
const grid=(al=.05,ox=0,oy=0)=>S(()=>{B.g.strokeStyle=`rgba(255,255,255,${al})`;B.g.lineWidth=2;B.g.beginPath();for(let x=ox%108;x<W;x+=108){B.g.moveTo(x,0);B.g.lineTo(x,H)}for(let y=oy%108;y<H;y+=108){B.g.moveTo(0,y);B.g.lineTo(W,y)}B.g.stroke()});
const bg=c=>{B.g.fillStyle=c;B.g.fillRect(-2,-2,W+4,H+4)};
const tc=t=>{const f=Math.floor(t*60);const z=n=>String(n).padStart(2,'0');return`00:${z(Math.floor(f/3600))}:${z(Math.floor(f/60)%60)}:${z(f%60)}`};

const A3=await(await fetch('assets/fonts/montserrat3d.json')).json();const HOLE=(()=>{const cs=[];let k=[];const o=A3.glyphs.A.o.split(' ');for(let i=0;i<o.length;){const c=o[i];if(c=='m'){k=[];cs.push(k);k.push([+o[i+1],+o[i+2]]);i+=3}else if(c=='l'){k.push([+o[i+1],+o[i+2]]);i+=3}else{k.push([+o[i+1],+o[i+2]]);i+=5}}const ar=k=>{const x=k.map(p=>p[0]),y=k.map(p=>p[1]);return(Math.max(...x)-Math.min(...x))*(Math.max(...y)-Math.min(...y))};return cs.sort((a,b)=>ar(a)-ar(b))[0]})();
// ---------- 0-2 HOOK
function hookText(t){
 const g=B.g,L=[['SEU',.0,64,560,170,WH,'left'],['VÍDEO',.25,0,560,170,WH,'left'],['PARA',.5,W/2,0,0,P,'center'],['O DEDO?',1,W/2,0,0,WH,'center']];
 const s1=fit('SEU VÍDEO',930),wS=tw('SEU ',s1),sP=fit('PARA',944),sD=fit('O DEDO?',930);
 const y1=690,yP=y1+sP*.73+44,yD=yP+sD*.73+44;
 const pun=(a,k=.5)=>1+k*Math.exp(-(t-a)*13);
 if(t>=-.02)S(()=>{const s=t<.0?1:pun(-.1);g.translate(75+wS/2,y1-60);g.scale(s,s);txt('SEU',-wS/2,60,s1,{a:'left'})});
 if(t>=.25)S(()=>{const s=pun(.25);g.translate(75+wS+300,y1-60);g.scale(s,s);txt('VÍDEO',-300,60,s1,{a:'left'})});
 if(t>=.5)S(()=>{const k=pun(.5,.7);g.translate(W/2,yP-sP*.36);g.scale(k,k);txt('PARA',0,sP*.36,sP,{c:P})});
 if(t>=1)txt('O DEDO?',W/2,yD-sD*.36,sD,{sc:pun(1,.4),b:'middle'});
 return{yP,sP}}
function hook(t){const g=B.g;
 // câmera: soco a cada palavra
 let z=1+.02*t;for(const a of[.25,.5,1])if(t>=a)z+=.05*Math.exp(-(t-a)*10);
 const q=E.in(pr(t,1.72,2.22)),sP=fit('PARA',944),yP=690+sP*.73+44;
 // miolo do último A de PARA (triângulo) = porta para a próxima cena
 const x0=W/2+tw('PARA',sP)/2-tw('A',sP),ks=sP/A3.resolution,HO=HOLE.map(p=>[x0+p[0]*ks,yP-p[1]*ks]),ax=HO.reduce((a,p)=>a+p[0],0)/HO.length,ay=HO.reduce((a,p)=>a+p[1],0)/HO.length,zz=z*Math.pow(110,q);
 const L=layer(()=>{const g=B.g;S(()=>{const cx=lerp(W/2,ax,Math.min(1,q*6)),cy=lerp(H/2,ay,Math.min(1,q*6));g.translate(lerp(cx,W/2,E.io(q)),lerp(cy,H*.5,E.io(q)));g.rotate(q*.5);g.scale(zz,zz);g.translate(-cx,-cy);
  g.fillStyle=K;g.fillRect(-W*2,-H*2,W*5,H*5);S(()=>grid(.045));
  // régua + agulha da timeline
  const rx=lerp(75,1005,pr(t,0,1.8));g.fillStyle='rgba(255,255,255,.22)';for(let i=0;i<=30;i++)g.fillRect(75+i*31,1420,3,i%5?16:34);
  hookText(t);
  g.fillStyle=A;g.fillRect(rx-2,1400,5,110);play(rx,1398,20,PI/2,A);
  txt(tc(t),75,1540,34,{f:'MO',a:'left',c:'rgba(255,255,255,.7)'});
  // cursor clicando em cada palavra
  const pts=[[0,300,650],[.25,760,650],[.5,560,930],[1,640,1250],[1.7,ax,ay]];let i=0;while(i<4&&t>=pts[i+1][0]-.16)i++;const a=pts[Math.max(0,i-1)],b=pts[i],m=E.io(pr(t,b[0]-.16,b[0]));const pc=Math.max(...pts.map(p=>t>=p[0]?Math.exp(-(t-p[0])*14):0));
  for(const p of pts){const d=pr(t,p[0],p[0]+.3);if(d>0&&d<1){g.strokeStyle=P;g.globalAlpha=1-d;g.lineWidth=8*(1-d)+1;g.beginPath();g.arc(p[1],p[2],20+90*E.out(d),0,7);g.stroke();g.globalAlpha=1}}
  if(q<.12)cursor(lerp(a[1],b[1],m),lerp(a[2],b[2],m),1,pc);
  if(q>0){g.globalCompositeOperation='destination-out';g.beginPath();HO.forEach(p=>g.lineTo(...p));g.closePath();g.fill();g.globalCompositeOperation='source-over'}
 })});g.drawImage(L,0,0)}

// ---------- 2-6 APRESENTAÇÃO
function intro(t){const g=B.g,u=t-2,v=img(VIT);bg(K);
 const cam=E.out(pr(u,0,.9));grid(.06,-u*26,-u*14);
 // play gigante atrás (o mesmo triângulo do "A", girando até virar play)
 const eng=E.in(pr(t,5.72,6.04));
 const R=lerp(40,660,E.expo(pr(u,.02,.8)))+beat(u)*10;const px=lerp(540,585,cam)-u*8,py=lerp(960,760,cam);
 play(px,py,R,lerp(-PI/2,0,E.io(pr(u,.05,.75))),P,.1);
 // foto: entra pequena, a alça é puxada pelo cursor
 const drag=E.io(pr(u,.55,1.05)),pop=spr(u-.12,2.4,7);let s=lerp(.5,.86,drag)*lerp(.6,1,cl(pop,0,1.2));s+=.035*pr(u,1.05,4)+beat(u)*.004;
 const w=v.width*s,h=v.height*s,cx=540-6*Math.sin(u*.9)*2,by=lerp(1530,1960,drag)+(1-cl(pop,0,1.2))*500;
 S(()=>{g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=60;g.shadowOffsetX=-24;g.shadowOffsetY=20;g.drawImage(v,cx-w/2-12+u*4,by-h,w,h)});
 // moldura de seleção
 const fx=cx-w/2+20,fy=Math.max(356,by-h+h*.095),fw=w-40,fh=Math.min(h*.905,1610-fy);const fo=1-pr(t,5.3,5.6);
 handles(Math.max(64,fx),fy,Math.min(fw,952),fh,P,E.out(pr(u,.35,.65)),fo*(.0+1));
 const lb=E.out(pr(u,.5,.8));if(lb>0&&fo>0)S(()=>{g.globalAlpha=lb*fo;const X=Math.max(64,fx);box(X-2,fy-58,330,46,6,WH);txt('vitor.png  '+Math.round(s*116)+'%',X+16,fy-26,28,{f:'MO',c:K,a:'left'})});
 const co=1-pr(u,1.5,1.8);if(u>.3&&co>0)S(()=>{g.globalAlpha=co;const k=E.io(pr(u,.3,.5));cursor(lerp(1000,Math.max(64,fx)+Math.min(fw,952),k)+pr(u,1.2,1.8)*60,lerp(1500,fy,k),1,pr(u,.5,.56)*(1-pr(u,1.08,1.14)))});
 // escurece a base para o nome
 const n0=2.2;const sh=E.sine(pr(u,n0-.35,n0+.1));if(sh>0){const G=g.createLinearGradient(0,980,0,1920);G.addColorStop(0,'rgba(11,10,16,0)');G.addColorStop(.42,'rgba(11,10,16,.86)');G.addColorStop(1,'rgba(11,10,16,.98)');g.globalAlpha=sh;g.fillStyle=G;g.fillRect(0,980,W,940);g.globalAlpha=1}
 const line=(s,y,sz,t0,c)=>{let x=(W-tw(s,sz))/2;[...s].forEach((ch,i)=>{const cw=tw(ch,sz),d=u-t0-i*.045;if(d>0){const e=spr(d,2.6,9);txt(ch,x+cw/2,y+(1-e)*150,sz,{c,rot:(1-e)*(i%2?.5:-.5),sc:Math.max(.01,e),sy:1+.25*(1-e)})}x+=cw})};
 const s1=fit('VITOR',930)*.86,s2=fit('ANTONIO',940);line('VITOR',1262,s1,n0,WH);line('ANTONIO',1262+s2*.73+30,s2,n0+.28,P);
 const l=E.out(pr(u,n0+.5,n0+.8));if(l>0){const yy=1262+s2*.73+66;S(()=>{rr(64,yy,952*l,80,12);g.fillStyle=WH;g.fill();g.clip();txt('EDIÇÃO + ANIMAÇÃO DE VÍDEOS',540,yy+54,41,{f:'MO',c:K,ls:1.5})})}
 // play engole a tela
 if(eng>0)play(lerp(-300,500,eng),900,lerp(10,2600,eng),lerp(-1,0,eng),P,.1)}

// ---------- 6-10 CAP 01 ANIMAÇÃO (vetor chapado, morph)
const N=160;const sh={circ:r=>i=>{const a=i/N*2*PI-PI/2;return[Math.cos(a)*r,Math.sin(a)*r]},
 rect:(w,h,r)=>{const p=[];const P=[[0,-h/2],[w/2-r,-h/2]];const arc=(cx,cy,a)=>{for(let k=1;k<=8;k++){const q=a+k/8*PI/2;P.push([cx+Math.cos(q)*r,cy+Math.sin(q)*r])}};arc(w/2-r,-h/2+r,-PI/2);P.push([w/2,h/2-r]);arc(w/2-r,h/2-r,0);P.push([-w/2+r,h/2]);arc(-w/2+r,h/2-r,PI/2);P.push([-w/2,-h/2+r]);arc(-w/2+r,-h/2+r,PI);P.push([0,-h/2]);return poly(P)},
 bag:(w,h)=>poly([[0,-h/2],[w*.42,-h/2],[w*.5,h*.44],[w*.47,h/2],[-w*.47,h/2],[-w*.5,h*.44],[-w*.42,-h/2],[0,-h/2]])};
function poly(P){const d=[0];for(let i=1;i<P.length;i++)d.push(d[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const T=d.at(-1);const o=[];let j=0;for(let i=0;i<N;i++){const s=i/N*T;while(j<P.length-2&&d[j+1]<s)j++;const k=(s-d[j])/((d[j+1]-d[j])||1);o.push([lerp(P[j][0],P[j+1][0],k),lerp(P[j][1],P[j+1][1],k)])}return i=>o[i]}
const SH={c:sh.circ(300),b:sh.rect(860,250,125),g:sh.bag(450,500),clip:sh.rect(620,130,18),dot:sh.circ(210)};
function blob(a,b,k,c){const g=B.g;g.beginPath();for(let i=0;i<N;i++){const p=a(i),q=b(i);g.lineTo(lerp(p[0],q[0],k),lerp(p[1],q[1],k))}g.closePath();g.fillStyle=c;g.fill()}
function slice(r,al=1){const g=B.g;g.save();g.globalAlpha*=al;const a=PI/6;const seg=(R,c)=>{g.beginPath();g.moveTo(0,0);g.arc(0,0,R,-a,a);g.closePath();g.fillStyle=c;g.fill()};seg(r,'#E08A2B');seg(r*.88,'#FFC93C');for(const[x,y,q]of[[.68,-.16,.11],[.66,.2,.1],[.4,.02,.095]]){g.beginPath();g.arc(x*r,y*r,q*r,0,7);g.fillStyle='#D92F1E';g.fill();g.beginPath();g.arc(x*r-q*r*.25,y*r-q*r*.25,q*r*.4,0,7);g.fillStyle='#F2604B';g.fill()}g.restore()}
function c1(t){const g=B.g,u=t-6,RED='#FF3D2E';
 bg(P);const ring=(a,c,x=540,y=1010)=>{const p=E.io(pr(u,a,a+.38));if(p>0){g.beginPath();g.arc(x,y,p*1500,0,7);g.fillStyle=c;g.fill()}};
 ring(.5,RED);ring(1.5,K);ring(2.02,P);ring(3.5,K,540,1330);
 // raios girando no fundo da oferta
 if(u>2.1&&u<3.95)S(()=>{const a=pr(u,2.1,2.5)*(1-pr(u,3.55,3.75));g.globalAlpha=a*.5;g.translate(540,1010);g.rotate(u*.35);g.fillStyle='#9A68FF';for(let i=0;i<12;i++){g.rotate(PI/6);g.beginPath();g.moveTo(0,0);g.lineTo(1500,-190);g.lineTo(1500,190);g.fill()}});
 const cx=540,bt=beat(u);let cy=1010;
 const mb=E.io(pr(u,1.5,1.85)),mg=E.io(pr(u,2.05,2.4)),mc=E.io(pr(u,3.5,3.85));
 const sq=(a,k)=>u>a?k*Math.exp(-(u-a)*7)*Math.cos((u-a)*26):0;
 const jump=Math.sin(PI*pr(u,2.05,2.5))*-50+lerp(0,90,E.io(pr(u,2.05,2.4)));cy+=jump;const col=mg>0?mix(P,K,Math.min(1,mg*1.6)):mb>0?mix('#E08A2B',P,mb):mix(K,'#E08A2B',E.io(pr(u,.42,.62)));
 S(()=>{g.translate(cx,cy+(mc>0?mc*300:0));let e=spr(u-.06,2.8,7);const q=sq(.55,.16)+sq(1.85,.14)+sq(2.5,.2)+(mg>=1&&mc<=0?bt*.045:0);g.scale(e*(1+q),e*(1-q));
  // sombra chapada
  if(u<3.5)S(()=>{g.translate(22,26);g.globalAlpha=.22;mg>0?blob(SH.b,SH.g,mg,'#000'):mb>0?blob(SH.c,SH.b,mb,'#000'):blob(SH.dot,SH.c,E.out(pr(u,.42,.7)),'#000')});
  if(mc>0)blob(SH.g,SH.clip,mc,mix(K,P,mc));else if(mg>0)blob(SH.b,SH.g,mg,col);else if(mb>0)blob(SH.c,SH.b,mb,col);else blob(SH.dot,SH.c,E.out(pr(u,.42,.7)),col);
  // pizza
  const pz=pr(u,.55,.62)*(1-pr(u,1.5,1.62));if(pz>0)S(()=>{g.globalAlpha=pz;g.rotate(-.5*(1-E.out(pr(u,.5,1.4)))+.12);const cz=E.out(pr(u,.55,.8));g.beginPath();g.arc(0,0,262*cz,0,7);g.fillStyle='#D8412A';g.fill();g.beginPath();g.arc(0,0,246*cz,0,7);g.fillStyle='#FFC93C';g.fill();
   for(let i=0;i<13;i++){const a=i*2.4,r=i?54+168*Math.sqrt(i/13):0,p=spr(u-.68-i*.022,3,9);if(p>0){g.beginPath();g.arc(Math.cos(a)*r,Math.sin(a)*r,(i%3==2?17:31)*p,0,7);g.fillStyle=i%3==2?'#2E9E4F':'#D92F1E';g.fill();if(i%3!=2){g.beginPath();g.arc(Math.cos(a)*r-8,Math.sin(a)*r-8,11*p,0,7);g.fillStyle='#F2604B';g.fill()}}}
   g.strokeStyle='#E08A2B';g.lineWidth=7;for(let i=0;i<3;i++){const p=E.out(pr(u,.95+i*.05,1.1+i*.05));g.beginPath();g.moveTo(-262*Math.cos(i*PI/3+PI/6),-262*Math.sin(i*PI/3+PI/6));g.lineTo(lerp(-1,1,p)*262*Math.cos(i*PI/3+PI/6),lerp(-1,1,p)*262*Math.sin(i*PI/3+PI/6));g.stroke()}});
  const so_=pr(u,1.08,1.16)*(1-pr(u,1.5,1.62));if(so_>0){g.globalAlpha=so_;g.beginPath();g.moveTo(0,0);g.arc(0,0,345,-.9-PI/6,-.9+PI/6);g.closePath();g.fillStyle=RED;g.fill();g.globalAlpha=1}
  // rótulo do botão
  const bl=pr(u,1.76,1.88)*(1-pr(u,2.05,2.12));if(bl>0)txt('PEDIR AGORA',66,26,76,{c:WH,al:bl,sc:.8+.2*bl});
  // sacola
  const bg_=pr(u,2.3,2.45)*(1-pr(u,3.5,3.6));if(bg_>0){g.globalAlpha=bg_;g.strokeStyle=K;g.lineWidth=24;g.lineCap='round';for(const d of[0]){g.beginPath();g.arc(0,-250,88,PI,0);g.stroke()}g.fillStyle='#2A2C30';g.fillRect(-189,-250,378,30);g.globalAlpha=1}
 });
 // fatia = play: sai da pizza, vira o play do botão e o símbolo da sacola
 const so=E.io(pr(u,1.08,1.4)),s2=E.io(pr(u,1.5,1.85)),s3=E.io(pr(u,2.05,2.4));if(u>1.05&&u<3.6)S(()=>{const x=lerp(lerp(540,770,so),lerp(228,540,s3),s2),y=lerp(lerp(1010,800,so),1010,s2)+(s3>0?jump+s3*30:0);const an=lerp(lerp(-.9,-.55,so),PI,s2)+s3*0;g.translate(x,y);g.rotate(an);const k=1-pr(u,1.55,1.72);if(k>0){slice(lerp(262,300,so)*(1-s2*.6),k)}if(k<1){g.globalAlpha=(1-k)*(1-pr(u,3.5,3.6));play(0,0,lerp(62,138+beat(u)*12,s3),-an+0,s3>.4?P:WH,.16)}});
 // cursor + clique
 if(u>1.65&&u<2.4){const k=E.io(pr(u,1.65,1.96));const c=1-pr(u,2.2,2.38);S(()=>{g.globalAlpha=c;cursor(lerp(1150,720,k),lerp(1500,1050,k),1.15,u>1.98?Math.exp(-(u-1.98)*12):0)})}
 // estilhaços
 if(u>2.02&&u<3.2)for(let i=0;i<26;i++){const d=u-2.05;if(d<0)break;const a=rnd(i)*2*PI,v=(500+900*rnd(i+50)),e=(1-Math.exp(-3*d))/3;const x=540+Math.cos(a)*v*e*1.6,y=1010+Math.sin(a)*v*e*1.6+500*d*d,s=(18+26*rnd(i+9))*(1-pr(d,.55,1.1));S(()=>{g.translate(x,y);g.rotate(d*8*(rnd(i+3)-.5));const c=[K,RED,WH,'#B79BFF'][i%4];i%3?box(-s/2,-s/2,s,s,s*.2,c):play(0,0,s*.7,0,c)})}
 // preço e selo de desconto
 const out=1-E.in(pr(u,3.45,3.62));const p1=spr(u-2.45,2.6,8)*out;if(p1>0){S(()=>{g.translate(300,1385);g.rotate(-.05);const s=p1*(1+bt*.06);g.scale(s,s);box(-236,-84,472,168,30,A);txt('R$ 39,90',0,34,96,{c:K})})}
 const p2=spr(u-2.75,2.6,8)*out;if(p2>0)S(()=>{g.translate(838,1290);g.rotate(.12+Math.sin(u*5)*.05);const s=p2*(1+bt*.09);g.scale(s,s);g.beginPath();for(let i=0;i<32;i++){const r=i%2?150:128;g.lineTo(Math.cos(i*PI/16)*r,Math.sin(i*PI/16)*r)}g.closePath();g.fillStyle=WH;g.fill();txt('-30%',0,22,92,{c:P});txt('SÓ HOJE',0,66,30,{c:K})});
 // texto
 const f1=fit('ANIMADO',900),f2=fit('QUE VENDE',900);const tcx=WH;
 const wv=(s,y,sz,t0,c)=>{let x=(W-tw(s,sz))/2;[...s].forEach((ch,i)=>{const cw=tw(ch,sz),e=spr(u-t0-i*.03,2.8,8)*(1);if(u>t0+i*.03&&out>0)txt(ch,x+cw/2,y-14*Math.max(0,Math.sin(u*12.566-i*.5))*(u>2.4?1:0),sz,{c,sy:e*out,sx:lerp(1.5,1,cl(e))});x+=cw})};
 wv('ANIMADO',385+f1*.73,f1,.2,tcx);wv('QUE VENDE',385+f1*.73+f2*.73+26,f2,2.1,WH);
 seal('01','ANIMAÇÃO',u-.08,{bg:WH,fg:P,b2:K,f2:WH});tag('Pizzaria fictícia · exemplo de portfólio','rgba(255,255,255,.9)',pr(u,.6,.9)*out)}

// ---------- 10-15 CAP 02 EDIÇÃO (P&B granulado + timeline)
const CUT=[[0,'a1',48,.0,1.0,.5],[.5,'b1',28,0,1.05,.4],[1,'c1',33,0,1,.35],[1.5,'a2',36,0,1.1,.4],[2,'b1',28,.35,1.25,.5],[2.35,'c1',33,.4,1.3,.3],[2.75,'b2',20,0,1.0,.35],[3.0,'b2',20,.12,1.5,.3],[3.5,'a3',78,0,1,.5],[4,'c1',33,.55,1.15,.35],[4.5,'a3',78,1,1.25,.5]];
function foot(u,x,y,w,h){const g=B.g;let i=0;while(i<CUT.length-1&&u>=CUT[i+1][0])i++;const[a,n,N,o,z,fy]=CUT[i],d=u-a;const im=clip(n,o+d,N);let s=z*(1+.10*Math.exp(-d*11)+d*.05);
 if(i==5)s*=1+.55*E.io(pr(u,2.45,2.72)); // zoom com intenção
 if(i==7)s*=1+.25*Math.exp(-(u-3)*9);
 let k=Math.max(w/im.width,h/im.height)*s,iw=im.width*k,ih=im.height*k;const shx=(i==6||i==7)&&u>3?Math.sin(u*90)*26*Math.exp(-(u-3)*9):0,shy=u>3?Math.cos(u*77)*22*Math.exp(-(u-3)*9):0;
 S(()=>{g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle='#000';g.fillRect(x,y,w,h);g.drawImage(im,x+(w-iw)/2+shx,y+(h-ih)*fy+shy,iw,ih);
  // grão
  g.globalAlpha=.10;for(let q=0;q<260;q++){const f=Math.floor(u*24);g.fillStyle=q%2?'#fff':'#000';g.fillRect(x+rnd(q+f*13)*w,y+rnd(q*3+f*7)*h,4,4)}});return i}
function c2(t){const g=B.g,u=t-10;bg(K);
 const op=E.expo(pr(u,0,.35)),pull=E.io(pr(u,3.42,3.85));
 const vh=lerp(1180,1090,pull),fx=lerp(0,64,pull*0),fy=0;
 S(()=>{g.beginPath();const hh=vh*op;g.rect(0,(1-op)*1180,W,hh+(1-op)*0);g.clip();foot(u,0,0,W,1180)});
 let G=g.createLinearGradient(0,0,0,420);G.addColorStop(0,'rgba(11,10,16,.75)');G.addColorStop(1,'rgba(11,10,16,0)');g.fillStyle=G;g.fillRect(0,0,W,420);G=g.createLinearGradient(0,760,0,1182);G.addColorStop(0,'rgba(11,10,16,0)');G.addColorStop(1,'rgba(11,10,16,.9)');g.fillStyle=G;g.fillRect(0,760,W,424);
 // painel da timeline
 const y0=1180;box(0,y0,W,760,0,'#14121C');g.fillStyle='#26222F';g.fillRect(0,y0,W,4);
 const pps=lerp(430,196,E.io(pr(u,3.42,3.9))),x0=64,ph=x0+Math.min(u*pps,lerp(560,952,pull));const sc=Math.max(0,u*pps-lerp(560,952,pull));const X=s=>x0+s*pps-sc;
 S(()=>{g.beginPath();g.rect(0,y0,W,760);g.clip();for(let s=0;s<6;s+=.1){const x=X(s),m=Math.round(s*10)%5==0;g.fillStyle=m?'rgba(255,255,255,.5)':'rgba(255,255,255,.2)';g.fillRect(x,y0+22,3,m?26:13)}
  const cols=[P,WH,'#8C9099',P,WH,'#8C9099',P,'#B79BFF',WH,'#8C9099',P];
  CUT.forEach(([a,n,NN,o],i)=>{const b=i<CUT.length-1?CUT[i+1][0]:5,d=u-a+.22;if(d<0)return;const e=spr(d,2.4,9);const x=X(a),w=(b-a)*pps-6,y=y0+66-(1-e)*150;S(()=>{g.globalAlpha=Math.min(1,d*9);rr(x,y,w,112,12);g.fillStyle=cols[i];g.fill();g.clip();const im=clip(n,o+.1,NN);const iw=w-10,ih=96;g.globalAlpha*=.88;const k=Math.max(iw/im.width,ih/im.height);for(let q=0;q<Math.ceil(w/72);q++)g.drawImage(im,0,im.height*.25,im.width,im.width*1.33,x+5+q*72,y+8,70,96)})});
  // faixa de legendas
  WORDS.forEach(([a,b,s,k])=>{const d=u-a+.12;if(d<0)return;const e=spr(d,3,10);box(X(a),y0+192+(1-e)*60,Math.max(10,(b-a)*pps-5),40,8,k?P:'#3B3648')});
  // waveform reagindo
  box(X(0),y0+246,5*pps,120,12,'#1D1A28');const amp=.45+.55*beat(u);for(let i=0;i<5*50;i++){const s=i/50,x=X(s);if(x<-10||x>W+10)continue;const v=(.18+.82*Math.exp(-((s%.5))*7))*(.5+.5*rnd(i))*(Math.abs(s-u)<.25?.7+.5*amp:.7);g.fillStyle=s<u?P:'#5E5870';g.fillRect(x,y0+306-v*52,Math.max(3,pps/50-4),v*104)}
  g.fillStyle=A;g.fillRect(ph-3,y0+8,6,380);play(ph,y0+18,24,PI/2,A)});
 for(const[yy,cc,sd]of[[1630,'#2A2636',3],[1712,'#211E2B',8]]){let x=X(-.2);for(let i=0;i<14;i++){const w=(60+240*rnd(i+sd))*pps/430;box(x,yy,w-8,62,10,cc);x+=w}}
 txt(tc(t),1016,y0+392+30,30,{f:'MO',a:'right',c:'rgba(255,255,255,.75)'});tag('Exemplo de portfólio','rgba(255,255,255,.7)',1,y0+392+30);
 // palavras grandes, cada uma em um corte
 const big=(s,a,b,y,c=WH)=>{if(u<a||u>=b)return;const d=u-a;txt(s,W/2,y,fit(s,950),{c,sc:1+.35*Math.exp(-d*16),b:'middle',sh:'rgba(0,0,0,.5)',sb:40})};
 big('CORTE.',.0,1,700);big('RITMO.',1,2,700);if(u>=3&&u<3.5){const d=u-3,sz=fit('IMPACTO.',872),k=1+.35*Math.exp(-d*16);S(()=>{g.translate(W/2,700);g.scale(k,k);box(-476,-sz*.56,952,sz*1.12,24,P);txt('IMPACTO.',0,sz*.35,sz)})}
 if(u>=3.5){g.fillStyle=`rgba(11,10,16,${.5*pr(u,3.5,3.7)})`;g.fillRect(0,0,W,1180);['CORTE.','RITMO.','IMPACTO.'].forEach((s,i)=>{const sz=fit('IMPACTO.',900),d=u-3.5-i*.08,e=E.expo(pr(d,0,.35));if(d>0)txt(s,72-(1-e)*900,470+i*sz*.98+90,sz,{a:'left',c:i==2?P:WH,sh:'rgba(0,0,0,.55)',sb:40})})}
 // legenda palavra a palavra
 const grp=CAPS.find(c=>u>=c.a&&u<c.b);if(grp){const sz=76;let ws=grp.w.map(w=>tw(w[2],sz)),tot=ws.reduce((a,b)=>a+b,0)+(ws.length-1)*22,x=(W-tot)/2;grp.w.forEach((w,i)=>{const d=u-w[0];if(d>=-.03){const e=spr(d+.05,3,10);const act=w[3];if(act){box(x-14,1040,ws[i]+28,100,14,P)}txt(w[2],x+ws[i]/2,1116,sz,{c:WH,sc:.75+.25*e,sh:act?null:'rgba(0,0,0,.8)',sb:16})}x+=ws[i]+22})}
 if(u>=3&&u<3.05){g.fillStyle='#fff';g.fillRect(0,0,W,1180)}
 seal('02','EDIÇÃO',u-.05)}
// tempos reais da voz (relativos a 10 s)
const WORDS=[[0,.24,'CORTES',0],[.28,.36,'NO',0],[.4,.96,'RITMO',1],[1.16,1.52,'LEGENDAS',0],[1.56,1.64,'QUE',0],[1.68,2.24,'GUIAM',1],[2.32,2.6,'ZOOMS',0],[2.64,2.72,'COM',0],[2.8,3.28,'INTENÇÃO',1],[3.44,3.94,'MOVIMENTO',1],[4.04,4.18,'EM',0],[4.24,4.42,'CADA',0],[4.52,4.98,'DETALHE',1]];
const CAPS=[[0,3,1.1],[3,6,2.28],[6,9,3.4],[9,10,4.0],[10,13,5]].map(([a,b,e],i)=>({a:WORDS[a][0]-.04,b:e,w:WORDS.slice(a,b)}));

// ---------- 15-19 CAP 03 EDITORIAL
const BE='#EFE5D6',MA='#4A2C24',GO='#B08A4F';
const LOOK=[['l1','Vestido Aurora','R$ 189'],['l2','Anel Clara','R$ 79'],['l3','Solitário Lua','R$ 129']];
const arch=(x,y,w,h)=>{const g=B.g,r=w/2;g.beginPath();g.moveTo(x,y+h);g.lineTo(x,y+r);g.arc(x+r,y+r,r,PI,0);g.lineTo(x+w,y+h);g.closePath()};
const cover=(im,x,y,w,h,z=1,ax=.5,ay=.5)=>{const k=Math.max(w/im.width,h/im.height)*z;B.g.drawImage(im,x+(w-im.width*k)*ax,y+(h-im.height*k)*ay,im.width*k,im.height*k)};
const spark=(x,y,r,a)=>S(()=>{const g=B.g;g.globalAlpha=a;g.translate(x,y);g.beginPath();for(let i=0;i<8;i++){const q=i%2?r*.16:r;g.lineTo(Math.cos(i*PI/4)*q,Math.sin(i*PI/4)*q)}g.closePath();g.fillStyle=GO;g.fill()});
function c3(t){const g=B.g,u=t-15,cl3=(i,d)=>clip(LOOK[i][0],Math.max(0,d)*.6,90);
 bg(BE);S(()=>{g.globalAlpha=.5;const G=g.createRadialGradient(540,800,100,540,900,1200);G.addColorStop(0,'#FBF5EA');G.addColorStop(1,BE);g.fillStyle=G;g.fillRect(0,0,W,H)});
 // sombra de janela passando devagar
 S(()=>{g.globalAlpha=.03;g.fillStyle=MA;g.translate(u*34-160,0);g.transform(1,0,-.45,1,560,0);for(let i=0;i<4;i++)g.fillRect(i*330-300,0,150,H)});
 const e=E.io(pr(u,0,.7));const ax=lerp(0,250,e),ay=lerp(-540,672,e),aw=lerp(1080,580,e),ah=lerp(1720,672,e);
 const fl=u*6;
 // moldura dourada
 const fp=E.io(pr(u,.45,1.3));S(()=>{g.strokeStyle=GO;g.lineWidth=3;arch(ax-26,ay-26,aw+52,ah+52);g.setLineDash([2600*fp,2600]);g.stroke()});
 S(()=>{arch(ax,ay,aw,ah);g.save();g.shadowColor='rgba(74,44,36,.28)';g.shadowBlur=60;g.shadowOffsetY=30;g.fillStyle='#ddd';g.fill();g.restore();g.clip();
  if(u<.75){const yy=Math.max(0,ay);foot(4.98,ax,yy,aw,ay+ah-yy)};
  const T=[.4,1.55,2.6];LOOK.forEach((L,i)=>{const p=E.io(pr(u,T[i],T[i]+.6));if(p<=0)return;S(()=>{if(p<1){const px=i?[250,540,830][i]:540,py=i?1500:1000;g.beginPath();g.arc(lerp(px,540,p),lerp(py,1000,p),p*760,0,7);g.clip()}cover(cl3(i,u-T[i]),ax,ay,aw,ah,1.04+.05*(u-T[i]),.5,.5)})})});
 // looks em círculos com preço
 LOOK.forEach((L,i)=>{const T=[.55,.68,.81][i],p=spr(u-T,1.6,6),on=[.4,1.55,2.6][i]<=u&&(i==2||u<[1.55,2.6][i]);if(u<T)return;const x=[214,540,866][i],y=1468,go=i==1?E.in(pr(u,3.55,4.02)):0;
  const r=(on?80:70)*p;S(()=>{g.beginPath();g.arc(x,y,r,0,7);g.clip();cover(cl3(i,.8+u*.3),x-r,y-r*1.1,r*2,r*2.4,1.25,.5,i?.5:.35)});g.strokeStyle=on?MA:GO;g.lineWidth=on?6:3;g.beginPath();g.arc(x,y,r+10,0,7);g.stroke();
  rise(L[2],x,1606,46,u-T-.25,{f:'PF',w:600,c:MA,d:.7})});
 // texto
 S(()=>{const p=E.out(pr(u,.35,1.2));txt('TAMBÉM SEI SER',540,418,54,{f:'PF',c:MA,ls:lerp(26,11,p),al:p});rise('Elegante',540,572,186,u-.5,{f:'PF',st:'italic',c:MA,d:1.1})});
 for(const[x,y,r,o]of[[210,760,34,0],[884,700,44,.7],[905,1230,30,1.4],[176,1190,40,2.1]]){const a=Math.max(0,Math.sin((u*1.1-o)*2.2));if(u>.8)spark(x,y,r*(.6+.4*a),a*.9)}
 seal('03','EDITORIAL',u-.45,{bg:MA,fg:BE,b2:'#FBF6EC',f2:MA});txt('exemplo de portfólio',1016,358,26,{f:'IN',w:600,c:'rgba(74,44,36,.7)',a:'right',al:pr(u,1,1.4)})}

// ---------- 19-23 CAP 04 ANTES x DEPOIS
function c4(t){const g=B.g,u=t-19,im=clip('k',.1+u,139);
 const K1=[[0,1080],[.55,1080],[1.15,540],[1.75,540],[2.2,170],[2.55,170],[3.0,860],[3.2,860],[3.55,540],[4.2,540]];let i=0;while(i<K1.length-2&&u>=K1[i+1][0])i++;const x=lerp(K1[i][1],K1[i+1][1],E.io(pr(u,K1[i][0],K1[i+1][0])));
 // CRU
 S(()=>{g.beginPath();g.rect(0,0,x,H);g.clip();g.filter='grayscale(.88) contrast(.62) brightness(.86)';g.drawImage(im,Math.sin(u*9)*5-30,Math.cos(u*7)*5-40,W+60,H+107);g.filter='none';g.fillStyle='rgba(120,124,128,.22)';g.fillRect(0,0,x,H)});
 // EDITADO
 const z=1.1+.05*Math.floor(u/.5)%.15+.07*beat(u)+(u>2?.12:0);
 if(x<W)S(()=>{g.beginPath();g.rect(x,0,W-x,H);g.clip();S(()=>{g.translate(540,1000);g.scale(z,z);g.translate(-540,-1000);g.filter='contrast(1.22) saturate(1.6) brightness(1.04) sepia(.12)';g.drawImage(im,0,0,W,H);g.filter='none'});
  g.globalCompositeOperation='soft-light';let G=g.createLinearGradient(0,0,W,H);G.addColorStop(0,'rgba(0,70,90,.55)');G.addColorStop(1,'rgba(255,150,30,.6)');g.fillStyle=G;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over';
  G=g.createLinearGradient(0,1000,0,1700);G.addColorStop(0,'rgba(20,8,0,0)');G.addColorStop(1,'rgba(20,8,0,.75)');g.fillStyle=G;g.fillRect(0,1000,W,920);
  // legenda animada do anúncio
  const W4=[['CAFÉ',0],['GELADO',1],['FEITO',0],['NA HORA',1]];const kk=Math.floor((u*2)%4);const s=W4[kk],d=(u*2%1)/2;const e=1+.12*Math.exp(-d*16);const sw=W-Math.max(x,0),sz=Math.min(130,fit('NA HORA',Math.max(60,sw-130)));const wd=tw(s[0],sz)+sz*.45;if(sw>330)S(()=>{g.translate(x+sw/2,1330);g.rotate(-.03);g.scale(e,e);if(s[1])box(-wd/2,-sz*.6,wd,sz*1.2,22,P);txt(s[0],0,sz*.355,sz,{c:WH,sh:s[1]?null:'rgba(0,0,0,.6)'})});
  for(let q=0;q<34;q++){if(97+q*26.4<x+40)continue;const v=(.25+.75*rnd(q+Math.floor(u*15)))*(.35+.65*beat(u));box(97+q*26.4,1500-v*46,14,v*92,7,q/34<pr(u,.5,4)?P:'rgba(255,255,255,.75)')}});
 // etiquetas
 const lab=(s,cx,c,f,a)=>{if(a<=0)return;const w=tw(s,52)+52;S(()=>{g.globalAlpha=a;box(cx-w/2,790,w,88,14,c);txt(s,cx,852,52,{c:f})})};
 lab('ANTES',x/2,'rgba(40,42,46,.85)','#C9CCD0',pr(u,.15,.35)*pr(x,260,420));lab('DEPOIS',(x+W)/2,P,WH,pr(W-x,300,440));
 // linha + alça com plays
 const o4=E.in(pr(u,3.75,4));g.fillStyle=P;g.fillRect(x-5,0,10,H);S(()=>{g.translate(x,1010);const s=1+.12*beat(u);g.scale(s,s);g.beginPath();g.arc(0,0,62,0,7);g.fillStyle=P;g.fill();play(24,0,21,0,WH);play(-24,0,21,PI,WH)});
 // títulos
 let G=g.createLinearGradient(0,0,0,760);G.addColorStop(0,'rgba(11,10,16,.88)');G.addColorStop(.75,'rgba(11,10,16,.5)');G.addColorStop(1,'rgba(11,10,16,0)');g.fillStyle=G;g.fillRect(0,0,W,760);
 const a1=fit('O MESMO VÍDEO.',940),a2=fit('OUTRO RESULTADO.',892);rise('O MESMO VÍDEO.',540,480,a1,u-.1,{c:'#D4D7DB'});{const p=E.expo(pr(u,1,1.35)),by=506,bh=a2*.7+44;if(p>0)S(()=>{rr(64,by,952*p,bh,16);g.fillStyle=P;g.fill();g.clip();txt('OUTRO RESULTADO.',540,by+22+a2*.7,a2)})}
 seal('04','ANTES × DEPOIS',u-.05);tag('Cafeteria fictícia · exemplo de portfólio','rgba(255,255,255,.85)',pr(u,.4,.7),1590)}

// ---------- 27-31 SERVIÇOS
const pre=(tt)=>img(`pre/${String(cl(Math.round(tt*30)+1,1,810)).padStart(4,'0')}.jpg`);
const CH=[[2.6,3],[6.6,2.9],[10,4.8],[15.9,2.6],[19.8,2.9],[23.6,3]];
function serv(t){const g=B.g,u=t-27;bg(K);const zi=E.io(pr(u,0,.55)),out=E.in(pr(u,3.62,4));
 const L=layer(()=>{const g=B.g;S(()=>{g.translate(540,960);const tilt=zi*.16*(1-out);g.transform(1,-tilt*.8,tilt*.35,1,0,0);const st=Math.floor(u*2),fr=E.expo(pr(u*2%1,0,.7)),pan=u<.5?0:(st-1+fr);const z=lerp(3.02,1.0+.03*beat(u),zi)*(1-out*.96);g.rotate(out*2.2);g.scale(z,z);
  const cw=346,ch=615,gp=22;for(let c=-2;c<=2;c++){const dir=c%2?1:-1;for(let r=-3;r<=3;r++){const k=((c*2+r*3+60)%6);const id=c==0&&r==0&&u<1?5:k;const x=c*(cw+gp),y=r*(ch+gp)+dir*pan*64*(1);const pp=c==0&&r==0?1:zi;if(pp<=0)continue;const[a,d]=CH[id];const f=pre(id==5&&u<.6&&c==0&&r==0?26.95:a+((u*1+(c+r)*.37+9)%d));const hit=((st*7+3)%5-2==c&&(st*3)%3-1==r)?beat(u):0;S(()=>{g.translate(x,y);const s=(1+hit*.09)*lerp(.6,1,pp);g.scale(s,s);rr(-cw/2,-ch/2,cw,ch,22*zi);g.save();g.clip();g.drawImage(f,-cw/2,-ch/2,cw,ch);g.restore();if(hit>.05){g.lineWidth=10*hit;g.strokeStyle=P;g.stroke()}})}}})});
 S(()=>{g.globalAlpha=1;g.drawImage(L,0,0)});
 const dk=E.io(pr(u,.3,.65))*(1-out);g.fillStyle=`rgba(11,10,16,${.66*dk})`;g.fillRect(0,0,W,H);
 const SV=['REELS','ANÚNCIOS','VÍDEOS ANIMADOS','THUMBNAILS'];SV.forEach((s,i)=>{const a=.5+i*.5,d=u-a;if(d<0||out>=1)return;const sz=Math.min(172,fit(s,880)),y=[560,740,900,1080][i]+60;const e=spr(d,2.2,8);const on=1-pr(d,.5,.62)*(i<3?1:0),o2=E.in(pr(u,3.5+i*.03,3.75+i*.03));const wd=tw(s,sz);S(()=>{g.translate(-o2*1300,0);const p=E.expo(pr(d,0,.3));if(on>0)S(()=>{g.globalAlpha=on;box(64,y-sz*.73-24,(wd+60)*p,sz*.73+48,16,P)});g.beginPath();g.rect(0,y-sz,W,sz*1.25);g.clip();txt(s,94-(1-e)*300,y,sz,{a:'left',c:WH})})});
 if(out>0){play(540,960,lerp(0,190,E.out(out)),(1-out)*-3,P)}}

// ---------- 31-37 FECHAMENTO
function fim(t){const g=B.g,u=t-31,v=img(VIT);bg(K);const gl=pr(u,.5,1);grid(.055*gl,-u*20,-u*10);
 if(u<.52){const s=1+.06*Math.sin(u*12);play(540,960,190*s*(1-E.in(pr(u,.36,.52))*.9),0,P);return}
 const T=[['EU FAÇO',.5],['SEU VÍDEO',.95],['PARAR',1.5],['O DEDO',2.0]];let y=330;const szs=[fit('SEU VÍDEO',930)*.0+118,118,fit('PARAR',950),0];const s0=fit('EU FAÇO SEU VÍDEO',950),sP=fit('PARAR',950),sD=fit('O DEDO',780);
 let z=1;for(const a of[.5,.95,1.5,2])if(u>=a)z+=.035*Math.exp(-(u-a)*10);if(u>2.5)z+=.05*Math.exp(-(u-2.5)*9);
 S(()=>{g.translate(540,700);g.scale(z,z);g.translate(-540,-700);const pun=(a,k)=>1+k*Math.exp(-(u-a)*14);
  const y0=350,x0=65,w1=tw('EU FAÇO ',s0);if(u>=.5)txt('EU FAÇO',x0+tw('EU FAÇO',s0)/2,y0,s0,{sc:pun(.5,.5),b:'middle'});if(u>=.95)txt('SEU VÍDEO',x0+w1+tw('SEU VÍDEO',s0)/2,y0,s0,{sc:pun(.95,.5),b:'middle'});
  if(u>=1.5)txt('PARAR',540,y0+58+sP*.365+20,sP,{c:P,sc:pun(1.5,.6),b:'middle'});
  const yd=y0+78+sP*.73+36+sD*.365;if(u>=2)txt('O DEDO',65+tw('O DEDO',sD)/2,yd,sD,{sc:pun(2,.4),b:'middle'});
  // o play cai e vira o ponto final
  if(u>=2.12){const d=pr(u,2.12,2.5),bx=65+tw('O DEDO',sD)+72,by=yd+sD*.365-58;const yy=u<2.5?lerp(-200,by,d*d):by-Math.abs(Math.sin((u-2.5)*11))*70*Math.exp(-(u-2.5)*7);const q=u>=2.5?.35*Math.exp(-(u-2.5)*12)*Math.cos((u-2.5)*30):-.15;S(()=>{g.translate(bx,yy+58);g.scale(1+q,1-q);play(0,-60,68,u<2.5?(1-d)*-6:0,P,.16)});
   if(u>=2.5){const r=pr(u,2.5,3);g.globalAlpha=(1-r)*.9;g.strokeStyle=P;g.lineWidth=14*(1-r);g.beginPath();g.arc(bx,by,60+E.out(r)*620,0,7);g.stroke();g.globalAlpha=1}}});
 // lockup: logo oficial (arquivo do cliente, sem redesenho)
 const lg=img(LOGO),lw=430,lh=lw*lg.height/lg.width,ly=1040,e=spr(u-2.5,2,7);if(e>0){
  S(()=>{g.translate(64+lw/2,ly+lh/2);const k=e*(1+.03*Math.exp(-Math.max(0,u-3)*8));g.scale(k,k);g.drawImage(lg,-lw/2,-lh/2,lw,lh)});
  const X=64+lw+50,sN=fit('antonio',1016-X);S(()=>{g.beginPath();g.rect(X-10,900,620,460);g.clip();const o=k=>(1-E.expo(pr(u,2.6+k*.09,3.0+k*.09)))*560;txt('vitor',X-o(0),ly+lh/2-14,sN,{a:'left'});txt('antonio',X-o(1),ly+lh/2-14+sN*.93,sN,{a:'left'})});
  rise('@vitorantonio.edita',64,ly+lh+92,50,u-2.75,{f:'IN',w:700,a:'left'});
  const b=spr(u-2.9,2.4,9);if(b>0)S(()=>{const w=952,h=136,yb=ly+lh+136;g.translate(540,yb+h/2);g.scale(b,b);box(-w/2,-h/2,w,h,28,P);const q=60,tx='Orçamento na DM',t0=tw(tx,q);txt(tx,-18,21,q);g.beginPath();g.arc(-18+t0/2+34,6+0,13*(1+.35*beat(u)),0,7);g.fillStyle=A;g.fill()})}}

// ---------- CINEMA (webgl) + texto de apoio
function c5(t){const g=B.g,u=t-23;g.drawImage(cine(u),0,0);seal('05','CINEMA',u-.35);}

function cena(t){const g=B.g;if(t>99)return capa();
 if(t<2.22){if(t>1.72)intro(Math.max(2,t));hook(t)}
 else if(t<6)intro(t);else if(t<10)c1(t);else if(t<15)c2(t);else if(t<19)c3(t);
 else if(t<23){c4(t);// começo: o círculo do anel/look se abre na tela do café
  const p=E.io(pr(t,19,19.45));if(p<1){const L=layer(()=>c3(18.99));S(()=>{g.beginPath();g.rect(0,0,W,H);g.moveTo(540+lerp(88,1180,p),lerp(1468,960,p));g.arc(540,lerp(1468,960,p),lerp(88,1180,p),0,7,true);g.clip('evenodd');g.drawImage(L,0,0)});g.strokeStyle=MA;g.lineWidth=8;g.beginPath();g.arc(540,lerp(1468,960,p),lerp(94,1186,p),0,7);g.stroke()}}
 else if(t<27){c5(t);const p=E.io(pr(t,23,23.6));if(p<1){const L=layer(()=>c4(22.999));for(const s of[0,1])S(()=>{g.translate(s?W:0,0);const k=1-p*.92;g.transform(k,(s?1:-1)*p*.22*-1,0,1+p*.15,0,s?p*0:0);g.drawImage(L,s*540,0,540,H,s?-540:0,0,540,H);g.fillStyle=`rgba(0,0,0,${p*.75})`;g.fillRect(s?-540:0,0,540,H);g.fillStyle=P;g.fillRect(s?-540:534,0,6,H)})}}
 else if(t<31)serv(t);else fim(t)}
// desfoque de movimento: média de vários instantes nos trechos rápidos
const FAST=[[.24,.34],[.49,.62],[.99,1.1],[1.72,2.6],[2.5,3.1],[4.0,4.75],[5.6,6.35],[6.45,6.75],[7.0,8.6],[9.4,10.4],[11,11.1],[12.3,12.8],[12.98,13.25],[13.4,14.0],[15,15.7],[19,19.5],[19.5,20.2],[20.7,21.25],[21.5,22.05],[22.15,22.6],[23,27],[27,27.7],[28,28.2],[28.5,28.7],[29,29.2],[30.45,31.1],[31.3,31.65],[31.95,32.1],[32.5,32.7],[33,34.2]];
const ac=document.createElement('canvas');ac.width=W;ac.height=H;const ax=ac.getContext('2d');
async function um(t){for(;;){try{B.resetPool();B.setG(B.M);B.M.setTransform(1,0,0,1,0,0);B.M.globalAlpha=1;B.M.globalCompositeOperation='source-over';B.M.filter='none';cena(t);return}catch(p){if(p instanceof Promise)await p;else throw p}}}
const capa=()=>{const g=B.g,v=img(VIT);bg(K);grid(.06);play(600,960,770,0,P,.1);const k=.98;S(()=>{g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=60;g.shadowOffsetX=-24;g.drawImage(v,540-v.width*k*.473,345-v.height*k*.07,v.width*k,v.height*k)});
 const G=g.createLinearGradient(0,900,0,1500);G.addColorStop(0,'rgba(11,10,16,0)');G.addColorStop(.5,'rgba(11,10,16,.85)');G.addColorStop(1,'rgba(11,10,16,.98)');g.fillStyle=G;g.fillRect(0,900,W,1020);
 const s1=fit('SEU VÍDEO',930)*.62,sP=fit('PARA',944),sD=fit('O DEDO?',930)*.8;txt('SEU VÍDEO',64,1128,s1,{a:'left'});txt('PARA',58,1128+sP*.73*.92+26,sP*.92,{c:P,a:'left'});txt('O DEDO?',64,1128+sP*.73*.92+26+sD*.73+30,sD,{a:'left'});
 play(64+tw('O DEDO?',sD)+110,1128+sP*.73*.92+56+sD*.36,86,0,P);
 box(64,262,502,84,14,P);txt('VITOR ANTONIO',90,322,50,{a:'left',c:WH});box(64,356,418,66,14,WH);txt('EDIÇÃO + ANIMAÇÃO',90,401,36,{f:'MO',a:'left',c:K})};
window.quadro=async(t,q=1)=>{const n=q&&FAST.some(([a,b])=>t>=a&&t<b)?(t>=23&&t<27?5:(t>1.8&&t<2.25)||(t>5.68&&t<6.05)||(t>30.45&&t<31.1)||(t>33.5&&t<33.95)||(t>28&&t<28.12)?20:7):1;if(n>1){for(let i=0;i<n;i++){await um(Math.max(0,t+(i/n-.5)*(1/60)*1.1));ax.globalAlpha=1/(i+1);ax.drawImage(B.M.canvas,0,0)}B.M.drawImage(ac,0,0)}else await um(t)};
window.jpg=async(t,q=1,s=1)=>{await quadro(t,q);let c=B.M.canvas;const b=await new Promise(r=>c.toBlob(r,t>99?'image/png':'image/jpeg',.96));const a=new Uint8Array(await b.arrayBuffer());let o='';for(let i=0;i<a.length;i+=32768)o+=String.fromCharCode(...a.subarray(i,i+32768));return btoa(o)};
await Promise.all(['100px AB','100px IN','900 100px IN','100px MO','100px PF','italic 100px PF','600 100px PF'].map(f=>document.fonts.load(f,'AÇÉ')));
window.pronto=1;const h=new URLSearchParams(location.search).get('t');if(h)quadro(+h);
