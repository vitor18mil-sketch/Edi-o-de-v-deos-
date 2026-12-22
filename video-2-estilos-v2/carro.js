import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,rnd,S,layer,txt,fit,tw,box,rr,play}from'./base.js';
const cam=()=>{const g=G();g.translate(540,600);g.scale(.86,.86);g.translate(-540,-600)};export{cam};
const PI=Math.PI,G=()=>B.g,CX=540,CY=1064,R=352,Z=.9,CH=CY+R*Z;
const circ=(x,y,r,c)=>{const g=G();g.beginPath();g.arc(x,y,Math.max(0,r),0,7);g.fillStyle=c;g.fill()};
const corpo=g=>{g.moveTo(-900,520);g.lineTo(-420,520);g.bezierCurveTo(-250,560,-120,588,40,596);g.bezierCurveTo(330,602,640,610,800,664);g.bezierCurveTo(930,708,990,770,1006,850);g.lineTo(1024,1010);g.quadraticCurveTo(1030,1090,1012,1150);g.quadraticCurveTo(1000,1200,950,1204);g.lineTo(CX+Math.sqrt(374*374-140*140),1204);g.arc(CX,CY,374,Math.asin(140/374),PI-Math.asin(140/374),true);g.lineTo(-900,1204)};
export const estr=(x,y,r,c,rot=0)=>{const g=G();if(r<=0)return;S(()=>{g.translate(x,y);g.rotate(rot);g.beginPath();for(let k=0;k<8;k++){const w=k*PI/4,l=k%2?r*.2:r;g.lineTo(Math.cos(w)*l,Math.sin(w)*l)}g.closePath();g.fillStyle=c;g.fill()})};
const lama=(x,y,r,s,c)=>{const g=G(),n=8,p=[...Array(n)].map((_,i)=>{const a=i*2*PI/n+rnd(s+i+70)*.4,q=r*(.62+.62*rnd(s+i));return[x+q*Math.cos(a)*1.1,y+q*Math.sin(a)]});g.fillStyle=c;g.beginPath();for(let i=0;i<=n;i++){const a=p[i%n],b=p[(i+1)%n],m=[(a[0]+b[0])/2,(a[1]+b[1])/2];i?g.quadraticCurveTo(...a,...m):g.moveTo(...m)}g.fill();for(let i=0;i<4;i++){const a=rnd(s+i+9)*7,d=r*(1.25+rnd(s+i)*.6);circ(x+Math.cos(a)*d,y+Math.sin(a)*d,r*.12*(1+rnd(s+i+3)),c)}};
function roda(rot,L){const g=G();S(()=>{g.translate(CX,CY);g.scale(Z,Z);circ(0,0,R,L?'#1C1828':'#4B4038');circ(0,0,R-16,L?'#2A2439':'#5A4C40');circ(0,0,R-74,L?'#1C1828':'#463A31');
 // banda e brilho do pneu
 S(()=>{g.rotate(rot);g.strokeStyle=L?'#14111E':'#3C3129';g.lineWidth=9;for(let i=0;i<40;i++){const a=i*PI/20;g.beginPath();g.moveTo(Math.cos(a)*(R-14),Math.sin(a)*(R-14));g.lineTo(Math.cos(a+.03)*(R-1),Math.sin(a+.03)*(R-1));g.stroke()}g.lineWidth=7;g.strokeStyle=L?'#4A4262':'#6B5B4C';for(const a of[.4,2.5,4.6]){g.beginPath();g.arc(0,0,R-45,a,a+.7);g.stroke()}});
 if(L){g.lineCap='round';g.strokeStyle='rgba(255,255,255,.22)';g.lineWidth=20;g.beginPath();g.arc(0,0,R-36,3.6,4.5);g.stroke();g.beginPath();g.arc(0,0,R-36,4.66,4.8);g.stroke()}
 // fundo do aro, disco e pinça (não gira)
 circ(0,0,268,L?'#D9D2EA':'#83766A');circ(0,0,250,L?'#2B2540':'#40362E');circ(0,0,168,L?'#A79FC0':'#6A5D51');circ(0,0,150,L?'#C9C2DC':'#776A5D');
 S(()=>{g.rotate(-.5);g.beginPath();g.arc(0,0,196,-.42,.42);g.arc(0,0,118,.42,-.42,true);g.closePath();g.fillStyle=L?'#F2B632':'#6E5A34';g.fill()});
 // raios
 S(()=>{g.rotate(rot);for(let i=0;i<5;i++){S(()=>{g.rotate(i*PI*.4);for(const s of[-1,1]){g.beginPath();g.moveTo(s*8,-34);g.lineTo(s*22,-120);g.lineTo(s*70,-256);g.lineTo(s*112,-236);g.lineTo(s*56,-104);g.lineTo(s*46,-30);g.closePath();g.fillStyle=L?(s<0?'#FFFFFF':'#CFC7E3'):(s<0?'#A09282':'#85776A');g.fill();g.beginPath();g.moveTo(s*70,-256);g.lineTo(s*112,-236);g.lineTo(s*96,-206);g.lineTo(s*58,-222);g.closePath();g.fillStyle=L?'#B3A9CE':'#75685B';g.fill()}})}
  circ(0,0,64,L?'#EDE8F7':'#95877A');for(let i=0;i<5;i++)circ(Math.cos(i*PI*.4+.63)*46,Math.sin(i*PI*.4+.63)*46,7,L?'#7B7196':'#5E5247')});
 g.lineWidth=15;g.strokeStyle=L?'#F7F4FD':'#978978';g.beginPath();g.arc(0,0,261,0,7);g.stroke();circ(0,0,33,L?P:'#5E5247');play(2,0,19,0,L?'#fff':'#86786A');
 if(!L)S(()=>{g.rotate(rot);[[-150,-190,62],[120,-150,48],[205,60,58],[-60,205,66],[-225,40,50],[90,150,44],[-30,-90,34],[290,-140,40],[-280,-150,44],[60,300,46],[-190,250,42],[20,-300,40]].forEach(([x,y,r],i)=>lama(x,y,r,i*11,i%2?'#8C6B48':'#6F5236'))})})}
export function mundo(L,u,dx,rot,dip){const g=G();g.fillStyle=L?'#EFE7FF':'#CFC5CC';g.fillRect(-120,-120,1330,2300);
 // parede de azulejo, faixa, luminárias e prateleira
 g.strokeStyle=L?'#E0D3FB':'#C2B7BE';g.lineWidth=5;for(let y=590;y<1290;y+=116)for(let x=-256;x<W+220;x+=196)g.strokeRect(x+((y/116|0)%2)*98,y,196,116);
 g.fillStyle=L?'#CDB8FF':'#ADA0B0';g.fillRect(-120,1180,1330,64);
 for(const x of[210,870])S(()=>{g.translate(0,-100);g.fillStyle=L?'rgba(255,255,255,.75)':'rgba(255,255,255,.16)';g.beginPath();g.moveTo(x-70,196);g.lineTo(x+70,196);g.lineTo(x+330,1390);g.lineTo(x-330,1390);g.fill();g.fillStyle=L?'#3A2378':'#554A58';g.fillRect(x-4,-120,8,250);g.beginPath();g.moveTo(x-34,126);g.lineTo(x+34,126);g.lineTo(x+92,196);g.lineTo(x-92,196);g.fill();g.fillStyle=L?'#FFE9A8':'#A59A92';g.fillRect(x-70,196,140,12)});
 // piso
 g.fillStyle=L?'#C9B5F7':'#A2969E';g.fillRect(-120,1290,1330,900);g.fillStyle=L?'#B79DF0':'#94888F';g.fillRect(-120,1290,1330,14);
 if(L)for(let i=0;i<6;i++){g.fillStyle='rgba(255,255,255,.35)';g.beginPath();g.ellipse(100+rnd(i+2)*880,1470+rnd(i+8)*330,90+rnd(i)*150,11+rnd(i+4)*10,0,0,7);g.fill()}
 S(()=>{g.translate(dx,0);g.fillStyle=L?'rgba(60,25,140,.30)':'rgba(50,38,44,.35)';g.beginPath();g.ellipse(260,CH-2,860,34,0,0,7);g.fill();
  // caixa de roda
  circ(CX,CY-6+dip,380,L?'#1A1430':'#322A2A');roda(rot,L);
  // carroceria
  S(()=>{g.translate(0,dip);const c='#7A36FF';g.beginPath();corpo(g);g.closePath();g.fillStyle=c;g.fill();S(()=>{g.beginPath();corpo(g);g.closePath();g.clip();
   g.fillStyle='#5A1FD6';g.beginPath();g.moveTo(-900,1010);g.bezierCurveTo(100,1000,700,960,1060,900);g.lineTo(1060,1300);g.lineTo(-900,1300);g.fill();
   g.fillStyle='#9B66FF';g.beginPath();g.moveTo(-900,520);g.lineTo(-420,520);g.bezierCurveTo(-250,560,-120,588,40,596);g.bezierCurveTo(330,602,640,610,800,664);g.bezierCurveTo(850,682,890,704,920,730);g.bezierCurveTo(700,660,300,640,-900,640);g.fill();
   g.strokeStyle='#4715B4';g.lineWidth=7;g.beginPath();g.moveTo(60,600);g.bezierCurveTo(80,760,70,900,96,1204);g.stroke();
   // para-choque e entrada de ar
   g.fillStyle='#2A1858';g.beginPath();g.moveTo(1060,1088);g.lineTo(970,1092);g.quadraticCurveTo(944,1130,960,1166);g.lineTo(1060,1160);g.fill();
   g.lineWidth=22;g.strokeStyle='#4715B4';g.beginPath();g.arc(CX,CY,382,PI-.36,2*PI+.36);g.stroke();
   if(L){const q=E.sine(pr(u,3.05,3.75)),x=lerp(-500,1300,q);g.fillStyle='rgba(255,255,255,.42)';g.beginPath();g.moveTo(x,500);g.lineTo(x+120,500);g.lineTo(x-160,1250);g.lineTo(x-280,1250);g.fill();g.fillStyle='rgba(255,255,255,.28)';g.beginPath();g.moveTo(x+160,500);g.lineTo(x+196,500);g.lineTo(x-84,1250);g.lineTo(x-120,1250);g.fill()}
   else{const q=g.createLinearGradient(0,600,0,1210);q.addColorStop(0,'rgba(150,120,92,.26)');q.addColorStop(1,'rgba(128,94,62,.66)');g.fillStyle=q;g.fillRect(-900,480,2000,760);for(let i=0;i<30;i++)lama(-300+rnd(i+1)*1330,i<18?1040+rnd(i+30)*190:680+rnd(i+30)*330,16+rnd(i+60)*(i<18?52:26),i*13+200,i%3?'#7B5D3F':'#94734F')}});
   // farol
   g.beginPath();g.moveTo(812,742);g.quadraticCurveTo(930,744,982,838);g.quadraticCurveTo(910,868,846,832);g.quadraticCurveTo(808,800,812,742);g.fillStyle=L?'#F7F4FD':'#97897B';g.fill();g.lineWidth=9;g.strokeStyle=L?'#2A1858':'#4A404C';g.stroke();circ(894,800,24,L?'#FFE48A':'#7E7065');if(L)circ(888,794,9,'#fff');else lama(860,790,26,77,'#8C6B48')
  })})}
const seta=(l,y0,c,b)=>{const z=[fit(l[0],930),fit(l[1],930)].map(v=>Math.min(v,146));l.forEach((s,i)=>txt(s,W/2,y0+i*132,z[i],{c:i?b:c}))};
// espuma: bolhas agrupadas
const ES=[...Array(96)].map((_,i)=>{const a=rnd(i+3)*2*PI,d=Math.sqrt(rnd(i+90));return{x:CX+Math.cos(a)*d*262,y:CY+Math.sin(a)*d*262,r:42+44*rnd(i+44),t:.95+.72*(d*.6+.4*rnd(i))}});
export function carro(u){const g=G();const TP=.86,e=1-Math.pow(1-cl(u/TP),2.3),dx=lerp(-1500,0,e),v=u-TP+.12,dip=v>0?26*Math.exp(-5.5*v)*Math.sin(v*17):0;const gira=2*PI*E.io(pr(u,3.0,4.1));const rot=dx/(R*Z)+gira;
 S(()=>{cam();mundo(false,u,dx,rot,dip)});
 // texto sujo
 S(()=>{const l=['SEU CARRO','TÁ ASSIM?'];l.forEach((s,i)=>{const p=spr(u-.35-i*.13,2.2,9);if(p>0)S(()=>{g.translate(W/2,446+i*120);g.scale(p,p);txt(s,0,0,126,{c:i?'#5A4632':'#3B3038'})})})});
 // espuma
 S(()=>{cam();const pass=ES.filter(b=>u>b.t).map(b=>({...b,k:spr(u-b.t,2.6,8)*b.r,y:b.y+Math.max(0,u-b.t)*10}));pass.sort((a,b)=>a.y-b.y);for(const b of pass)circ(b.x+8,b.y+13,b.k+3,'#CDBBF3');for(const b of pass){circ(b.x,b.y,b.k,'#DDD0F8');circ(b.x-b.k*.05,b.y-b.k*.09,b.k*.92,'#FFFFFF')}});
 // jato: a borda da água separa sujo e limpo
 const J=lerp(-260,2150,(q=>.35*q+.65*E.sine(q))(pr(u,1.95,3.42)));
 if(u>1.95){const L=layer(()=>{S(()=>{cam();mundo(true,u,0,rot,dip)});const g=G();const p1=1;['FICA','ASSIM.'].forEach((s,i)=>txt(s,W/2,i?576:440,i?164:126,{c:i?P:K}))});
  S(()=>{cam();g.beginPath();g.moveTo(-130,-130);for(let y=-130;y<=H+260;y+=24)g.lineTo(J+34*Math.sin(y*.021+u*17)+20*Math.sin(y*.057-u*23)+ (y-1000)*(y-1000)*-.00006,y);g.lineTo(-130,H+260);g.closePath();g.clip();g.setTransform(1,0,0,1,0,0);g.drawImage(L,0,0)});
  if(J<2140){// leque de água, lança e respingos
   const nx=J-470,ny=1640,al=pr(u,1.95,2.05);S(()=>{cam();g.globalAlpha=al;g.fillStyle='rgba(120,190,255,.38)';g.beginPath();g.moveTo(nx,ny);g.lineTo(J+10,300);g.quadraticCurveTo(J+70,900,J+20,1440);g.fill();g.lineCap='round';for(let i=0;i<22;i++){const a=i/21,q=(u*4.2+rnd(i)*1)%1,tx=J+30*Math.sin(a*PI),ty=lerp(330,1430,a);const p0=q*.75,p1=p0+.25;g.strokeStyle=i%3?'rgba(255,255,255,.9)':'rgba(140,200,255,.95)';g.lineWidth=5+5*rnd(i+4);g.beginPath();g.moveTo(lerp(nx,tx,p0),lerp(ny,ty,p0));g.lineTo(lerp(nx,tx,p1),lerp(ny,ty,p1));g.stroke()}
    for(let i=0;i<54;i++){const q=(u*2.6+rnd(i+11))%1,yy=360+rnd(i+21)*1040,a=(rnd(i+31)-.5)*2.4,d=q*(150+230*rnd(i+41));circ(J+20+Math.cos(a)*d,yy+Math.sin(a)*d+q*q*120,(8+17*rnd(i+51))*(1-q),i%4?'#FFFFFF':'#9CCBFF')}
    g.translate(nx,ny);g.rotate(Math.atan2(900-ny,470)+.0);box(-420,-19,390,38,16,'#2A1858');box(-60,-27,60,54,12,'#F2B632');box(-640,-44,250,88,30,K)})}}
 // depois: brilhos e botão
 [[250,760,3.1,74],[806,1210,3.22,58],[742,640,3.34,66],[930,790,3.5,50],[330,1230,3.6,46]].forEach(([x,y,t,r])=>{const q=((u-t)%1.5)/.75;if(u>t&&q<1)S(()=>{cam();estr(x,y,r*Math.sin(PI*q),'#FFFFFF',q*.8)})});
 const b=spr(u-2.95,2.2,8.5);if(b>0)S(()=>{g.translate(464,1366);const z=b*(1+.018*Math.sin(Math.max(0,u-4)*7));g.scale(z,z);const w=800;box(-w/2,-62,w,136,68,'#3A1590');box(-w/2,-72,w,136,68,K);S(()=>{g.translate(-w/2+84,-5);circ(0,0,42,P);circ(0,-2,22,'#fff');g.fillStyle='#fff';g.beginPath();g.moveTo(-19,4);g.lineTo(-24,26);g.lineTo(2,19);g.fill()});txt('CHAMA NO WHATSAPP',50,13,47,{c:WH})})}
