import {carrega,ico} from './icone.js';
const C=document.getElementById('c'),c=C.getContext('2d'),cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),sg=(t,a,b)=>cl((t-a)/(b-a)),io=x=>x*x*(3-2*x);
const tx=(s,x,y,z,p,cor,o={})=>{c.font=`${p} ${z}px ${o.f||'M'}`;c.textAlign=o.al||'left';c.letterSpacing=(o.ls||0)+'px';c.fillStyle=cor;c.fillText(s,x,y);c.letterSpacing='0px'};
const roda=t=>t<16?io(sg(t,9.56,9.92))+io(sg(t,10.1,10.5)):2;
const NOM=[['Uma pizzaria','sem vídeo'],['Outra pizzaria','sem vídeo'],['Forno Nove','Margherita, direto do forno']];
window.ui=t=>{C.width=1170;C.height=2514;c.setTransform(3,0,0,3,0,0);let g=c.createLinearGradient(0,0,0,838);g.addColorStop(0,'#17141d');g.addColorStop(.45,'#0f0d13');g.addColorStop(1,'#0a090d');c.fillStyle=g;c.fillRect(0,0,390,838);
 const rv=roda(t),i=Math.round(rv),k=1-cl(Math.abs(rv-i)*3.4),q=cl(1-Math.abs(rv-2)*1.4);
 // o brilho do prato quente invade a tela
 g=c.createRadialGradient(170,500,30,170,500,330);g.addColorStop(0,`rgba(214,96,40,${.10+.26*q})`);g.addColorStop(1,'rgba(214,96,40,0)');c.fillStyle=g;c.fillRect(0,120,390,718);
 tx('20:15',28,46,15.5,600,'#F5F5F0',{f:'I'});ico(c,'wifi-high',326,41,18,'#F5F5F0','regular');ico(c,'battery-high',352,41,22,'#F5F5F0','regular');c.fillStyle='#000';c.beginPath();c.arc(195,40,9.5,0,7);c.fill();
 tx('O que vai',28,116,39,500,'#F5F5F0',{ls:-1.1});tx('ser hoje?',28,160,39,700,'#F5F5F0',{ls:-1.2});
 // abas: só ícone fino e palavra; a ativa ganha um traço de luz
 [['pizza','Pizza'],['bowl-food','Massa'],['ice-cream','Doce'],['wine','Bebida']].forEach(([n,s],j)=>{const x=54+j*94,on=j==0;ico(c,n,x,218,31,on?'#fff':'rgba(245,245,240,.46)');tx(s,x,256,13.5,on?600:500,on?'#fff':'rgba(245,245,240,.5)',{al:'center'});if(on){const g=c.createLinearGradient(x-26,0,x+26,0);g.addColorStop(0,'rgba(167,125,255,0)');g.addColorStop(.5,'#B493FF');g.addColorStop(1,'rgba(167,125,255,0)');c.fillStyle=g;c.fillRect(x-26,270,52,2.4)}});c.fillStyle='rgba(255,255,255,.08)';c.fillRect(0,272,390,1);
 c.strokeStyle='rgba(255,255,255,.13)';c.lineWidth=1.2;c.beginPath();c.moveTo(440,284);c.quadraticCurveTo(-70,505,440,726);c.stroke();
 c.globalAlpha=k;tx(NOM[i][0],28,716,29,700,'#F5F5F0',{ls:-.7});if(i==2){ico(c,'play',36,739,17,'#B493FF','fill');tx(NOM[i][1],50,744,14.5,500,'rgba(245,245,240,.78)')}else tx(NOM[i][1],28,743,14.5,500,'rgba(245,245,240,.55)');c.globalAlpha=1;
 // barra de baixo em vidro
 g=c.createLinearGradient(0,766,0,822);g.addColorStop(0,'rgba(255,255,255,.12)');g.addColorStop(1,'rgba(255,255,255,.05)');c.fillStyle=g;c.beginPath();c.roundRect(24,764,342,56,28);c.fill();c.strokeStyle='rgba(255,255,255,.14)';c.lineWidth=1;c.stroke();['house','magnifying-glass','heart','handbag-simple'].forEach((n,j)=>ico(c,n,72+j*82,792,26,j==0?'#C9B2FF':'rgba(245,245,240,.62)',j==0?'fill':'light'));
 return C.toDataURL('image/png')};
// comanda: papel térmico, letra de impressora
const im=s=>new Promise((o,e)=>{const i=new Image;i.onload=()=>o(i);i.onerror=e;i.src=s});
window.papel=async st=>{C.width=1200;C.height=2100;c.setTransform(1,0,0,1,0,0);c.fillStyle='#f6f2e9';c.fillRect(0,0,1200,2100);const K='#1c1a1f',L=await im('logo-com-nome-fundo-claro.png'),m=600,tr=y=>{c.strokeStyle=K;c.lineWidth=5;c.setLineDash([18,14]);c.beginPath();c.moveTo(80,y);c.lineTo(1120,y);c.stroke();c.setLineDash([])};
 const w=620;c.drawImage(L,m-w/2,120,w,w*L.height/L.width);tx('COMANDA  Nº 0001',m,400,54,500,K,{f:'J',al:'center'});tr(460);
 tx('1x',80,570,66,700,K,{f:'J'});tx('VÍDEO PARA O',210,570,66,700,K,{f:'J'});tx('SEU NEGÓCIO',210,655,66,700,K,{f:'J'});tr(730);
 tx('Me manda a palavra',m,860,68,500,K,{f:'J',al:'center'});c.fillStyle='#7A36FF';c.beginPath();c.roundRect(80,920,1040,360,20);c.fill();tx('PIZZA',m,1188,268,800,'#fdfbf6',{al:'center',ls:-4});
 tx('na DM de',m,1400,60,500,K,{f:'J',al:'center'});tx('@vitorantonio.edita',m,1494,82,700,K,{f:'J',al:'center',ls:-2});tr(1570);
 for(let i=0,px=80;px<560;i++){const l=5+(i*7%5)*4;c.fillStyle=K;c.fillRect(px,1630,l,190);px+=l+8+(i*3%4)*3}tx('ATENDO ONLINE • TODO O BRASIL',m,1960,46,500,K,{f:'J',al:'center'});
 // falhas leves de impressão
 for(let i=0;i<9000;i++){const h=Math.abs(Math.sin(i*127.1)*43758.5)%1,h2=Math.abs(Math.sin(i*311.7)*9631.7)%1;c.fillStyle='rgba(246,242,233,.38)';c.fillRect(h*1200,h2*2100,2+i%3,1.5)}
 if(st){const s=document.createElement('canvas');s.width=620;s.height=300;const x=s.getContext('2d');x.strokeStyle=x.fillStyle='#6A2BE8';x.lineWidth=17;x.beginPath();x.roundRect(20,20,580,260,30);x.stroke();x.font='800 150px M';x.textAlign='center';x.fillText('NA DM',310,203);x.globalCompositeOperation='destination-out';for(let i=0;i<2600;i++){const h=Math.abs(Math.sin(i*91.7)*43758.5)%1,h2=Math.abs(Math.sin(i*47.3)*9631.7)%1,r=Math.abs(Math.sin(i*7.7)*991)%1;x.globalAlpha=.75;x.beginPath();x.arc(h*620,h2*300,.6+r*r*5,0,7);x.fill()}c.save();c.translate(872,1738);c.rotate(-.1);c.globalCompositeOperation='multiply';c.globalAlpha=.93;c.fillStyle='rgba(246,242,233,.0)';c.drawImage(s,-310,-150);c.restore()}
 return C.toDataURL('image/png')};
(async()=>{await carrega([...['pizza','bowl-food','ice-cream','wine','magnifying-glass','heart','handbag-simple'].map(n=>[n,'light']),['house','fill'],['play','fill'],['wifi-high','regular'],['battery-high','regular']]);await Promise.all(['400 9px M','500 9px M','600 9px M','700 9px M','800 9px M','500 9px J','700 9px J','600 9px I'].map(f=>document.fonts.load(f)));window.pronto=1})().catch(e=>window.erro=String(e.stack||e));
