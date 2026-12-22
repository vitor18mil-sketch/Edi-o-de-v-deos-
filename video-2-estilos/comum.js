import*as B from'./base.js';import{W,H,P,A,K,WH,cl,lerp,pr,E,spr,rnd,S,img,rr,box,txt,tw,fit,play}from'./base.js';import{boneco,andar}from'./boneco.js';
export const PI=Math.PI,beat=t=>Math.exp(-((t%.5+.5)%.5)*9),bg=c=>{B.g.fillStyle=c;B.g.fillRect(-4,-4,W+8,H+8)};
// alturas das artes (px) para falar em "altura na tela"
export const HA={front:1820,wave:1820,point:1680,walk:1820,jump:1592,'pixel-art':1488,editorial:1263,'comic-pop':1207,'3d-cinema':1231};
export const fig=(n,h,o)=>boneco(B.g,n,{...o,s:h/HA[n]});
// squash no pouso
export const pouso=(d,k=.16)=>d<0?0:k*Math.exp(-d*9)*Math.cos(d*24);
// parado, mas vivo: respira, balança a cabeça e os braços
export const vivo=(t,k=1)=>({rel:{tronco:.018*k*Math.sin(t*3.1),cabeca:.05*k*Math.sin(t*2.3+1),bE1:.05*k*Math.sin(t*3.1+.6),bD1:-.04*k*Math.sin(t*3.1+.4),bE2:.06*k*Math.sin(t*3.1)},est:{tronco:1+.012*k*Math.sin(t*6.28)}});
export const poseSalto=(d)=>({rel:{bE1:.22*Math.sin(d*9),bD1:-.22*Math.sin(d*9),mE:.3*Math.sin(d*13),mD:-.3*Math.sin(d*13),cE:.18*Math.cos(d*8),cD:-.16*Math.cos(d*8),pE:.2*Math.sin(d*8),cabeca:.05*Math.sin(d*7)}});
// caminho do play com cantos arredondados
export function trajPlay(x,y,r,rot,k=.16){const g=B.g,q=r*k,R=r*1.0;g.beginPath();const p=[0,1,2].map(i=>[x+Math.cos(rot+i*2*PI/3)*R,y+Math.sin(rot+i*2*PI/3)*R]);g.moveTo((p[2][0]+p[0][0])/2,(p[2][1]+p[0][1])/2);for(let i=0;i<3;i++)g.arcTo(...p[i],...p[(i+1)%3],q);g.closePath()}
export const sorriso=0;
export const nuvem=(x,y,s,c)=>{const g=B.g;g.fillStyle=c;g.beginPath();g.arc(x,y,40*s,0,7);g.arc(x+46*s,y-24*s,52*s,0,7);g.arc(x+106*s,y-6*s,44*s,0,7);g.fill();g.beginPath();g.roundRect(x-40*s,y-4*s,190*s,44*s,22*s);g.fill()};
export const estrela=(x,y,r1,r2,n,rot,c)=>{const g=B.g;g.beginPath();for(let i=0;i<n*2;i++){const r=i%2?r2:r1;g.lineTo(x+Math.cos(rot+i*PI/n)*r,y+Math.sin(rot+i*PI/n)*r)}g.closePath();g.fillStyle=c;g.fill()};
// ponto de encontro de todas as trocas de estilo: no ar, no centro da tela
export const AR={x:540,y:1240,h:680};
// saída padrão: agacha e pula até o ponto de encontro. devolve {x,y,h,ag,no}
export function saida(u,x0,y0,h0,t0=5.42){if(u<t0)return null;if(u<t0+.14)return{x:x0,y:y0,h:h0,ag:E.io(pr(u,t0,t0+.12)),no:0};const q=pr(u,t0+.14,t0+.5),k=pr(u,t0+.5,t0+1);return{x:lerp(x0,AR.x,E.sine(q)),y:lerp(y0,AR.y,Math.sin(q*PI/2))-26*Math.sin(k*PI),h:lerp(h0,AR.h,q),ag:0,no:1,q}}
// chegada: cai do ponto de encontro
export function chegada(u,x1,y1,h1,T=.42){const p=pr(u,-.05,T);if(p>=1)return null;return{x:lerp(AR.x,x1,E.sine(p)),y:lerp(AR.y,y1,p*p)-40*Math.sin(p*PI)*(1-p),h:lerp(AR.h,h1,p),p}}
export const chispa=(x,y,r,c,al=1)=>{const g=B.g;S(()=>{g.globalAlpha*=al;g.fillStyle=c;g.beginPath();g.moveTo(x,y-r);g.quadraticCurveTo(x,y,x+r,y);g.quadraticCurveTo(x,y,x,y+r);g.quadraticCurveTo(x,y,x-r,y);g.quadraticCurveTo(x,y,x,y-r);g.fill()})};
