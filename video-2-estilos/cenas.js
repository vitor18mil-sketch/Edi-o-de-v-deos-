// VÍDEO 2: seu negócio em 5 estilos de animação. 40 s, 120 BPM.
import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,S,layer,img,txt,fit,box,play}from'./base.js';import{carrega}from'./boneco.js';import{trajPlay,fig,bg,estrela,HA,vivo,poseSalto}from'./comum.js';
import{hook,c1}from'./c1.js';import{c2}from'./c2.js';import{c3}from'./c3.js';import{c4}from'./c4.js';import{c5}from'./c5.js';import{fim}from'./fim.js';
const CO=[hook,c1,c2,c3,c4,c5,fim],LI=[0,4,10,16,22,28,34,40];
// troca: o play da camiseta abre e engole a tela. sem fade.
const TA=.20,TB=.24;
function cena(t){let i=0;while(i<6&&t>=LI[i+1])i++;let de=-1,pa=-1,b;for(let k=1;k<7;k++)if(t>LI[k]-TA&&t<LI[k]+TB){de=k-1;pa=k;b=LI[k]}
 if(pa<0){CO[i](t);return}
 const p=pr(t,b-TA,b+TB),r=lerp(46,3300,Math.pow(p,2.9)),rot=.9*p*p*(pa%2?1:-1),g=B.g,y=pa==1?870:880;const nv=layer(()=>CO[pa](t));CO[de](t);
 S(()=>{trajPlay(540,y,r*1.42+60*p,rot);g.fillStyle='rgba(11,10,16,.55)';g.fill();trajPlay(540,y,r*1.30+30*p,rot);g.fillStyle=P;g.fill();trajPlay(540,y,r*1.09,rot);g.fillStyle=WH;g.fill();trajPlay(540,y,r,rot);g.clip();g.drawImage(nv,0,0)})}
const FAST=[[.1,1.12,7],[1.4,2.4,6],[3.3,4.7,9],[4.7,6.05,6],[6.4,6.8,6],[7.2,8.1,6],[9.25,10.3,9],[15.35,16.5,9],[16.4,20,4],[21.35,22.5,9],[22.5,27.4,10],[27.35,28.45,9],[28.4,33.4,3],[33.35,34.6,9],[34.9,35.6,6],[35.45,38.1,5]];
const ac=document.createElement('canvas');ac.width=W;ac.height=H;const ax=ac.getContext('2d');
async function um(t){for(;;){try{B.resetPool();B.setG(B.M);B.M.setTransform(1,0,0,1,0,0);B.M.globalAlpha=1;B.M.globalCompositeOperation='source-over';B.M.filter='none';B.M.setLineDash([]);t>99?capa():cena(t);return}catch(p){if(p instanceof Promise)await p;else throw p}}}
function capa(){const g=B.g;bg(K);const G=g.createRadialGradient(540,1050,40,540,1050,900);G.addColorStop(0,'rgba(122,54,255,.7)');G.addColorStop(1,'rgba(122,54,255,0)');g.fillStyle=G;g.fillRect(0,0,W,H);play(560,1080,620,0,P,.1);
 for(const[n,x,y,h,nr]of[['editorial',150,1240,560],['3d-cinema',905,1240,580],['pixel-art',258,1610,470,1],['comic-pop',716,1610,480],['wave',540,1620,820]])fig(n,h,{x,y,nearest:nr,pose:{rel:{}}});
 const a=fit('SEU NEGÓCIO EM',944),b=fit('5 ESTILOS',944),c=fit('DE ANIMAÇÃO',944);let y=262+a*.72;txt('SEU NEGÓCIO EM',540,y,a);y+=b*.73+34;box(64,y-b*.73-14,952,b*.73+30,24,P);txt('5 ESTILOS',540,y,b*.95);y+=c*.73+40;txt('DE ANIMAÇÃO',540,y,c)}
window.quadro=async(t,q=1)=>{const f=q&&FAST.find(([a,b])=>t>=a&&t<b),n=f?f[2]:1;if(n>1){for(let i=0;i<n;i++){await um(Math.max(0,t+(i/n-.5)/60*(t>22.4&&t<27.3?.6:1.1)));ax.globalAlpha=1/(i+1);ax.drawImage(B.M.canvas,0,0)}B.M.drawImage(ac,0,0)}else await um(t)};
window.jpg=async(t,q=1)=>{await quadro(t,q);const b=await new Promise(r=>B.M.canvas.toBlob(r,t>99?'image/png':'image/jpeg',.96));const a=new Uint8Array(await b.arrayBuffer());let o='';for(let i=0;i<a.length;i+=32768)o+=String.fromCharCode(...a.subarray(i,i+32768));return btoa(o)};
await Promise.all(['100px AB','100px IN','600 100px IN','100px MO','100px PF','italic 100px PF','600 100px PF','100px BG','16px PS'].map(f=>document.fonts.load(f,'AÇÉÂ')));await carrega();
window.pronto=1;const h=new URLSearchParams(location.search).get('t');if(h)quadro(+h);
