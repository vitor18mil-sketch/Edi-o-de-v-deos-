export const W=1080,H=1920,P='#7A36FF',A='#FFD60A',K='#0B0A10',WH='#F5F5F0';
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,pr=(t,a,b)=>cl((t-a)/(b-a));
export const E={out:x=>1-Math.pow(1-x,4),expo:x=>x>=1?1:1-Math.pow(2,-10*x),in:x=>x*x*x,inx:x=>x<=0?0:Math.pow(2,10*x-10),io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,sine:x=>.5-.5*Math.cos(Math.PI*x)};
// mola amortecida: 0->1 com um leve passar do ponto
export const spr=(t,f=3.2,d=7)=>t<=0?0:1-Math.exp(-d*t)*Math.cos(2*Math.PI*f*t*.5);
export const mix=(a,b,t)=>{const p=c=>[1,3,5].map(i=>parseInt(c.substr(i,2),16)),x=p(a),y=p(b);return`rgb(${x.map((v,i)=>Math.round(lerp(v,y[i],t))).join()})`};
export const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
export let g;export const setG=x=>g=x;
const main=document.getElementById('c').getContext('2d',{willReadFrequently:true});g=main;export const M=main;
const pool=[];let used=0;export const resetPool=()=>used=0;
export function layer(fn,w=W,h=H){let c=pool[used++];if(!c){c=document.createElement('canvas');pool.push(c)}if(c.width!=w||c.height!=h){c.width=w;c.height=h}
 const x=c.getContext('2d');x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';x.filter='none';x.clearRect(0,0,w,h);const o=g;g=x;x.save();try{fn()}finally{x.restore();g=o}return c}
export const S=(fn)=>{g.save();try{fn()}finally{g.restore()}};
// imagens sob demanda: se faltar, lança a promessa e o quadro é refeito
const im=new Map();export function img(u){let e=im.get(u);if(e&&e.b)return e.b;if(!e){e={};e.p=(async()=>{const r=await fetch(u);if(!r.ok)throw Error(u);e.b=await createImageBitmap(await r.blob())})();im.set(u,e);if(im.size>140){const k=im.keys().next().value;const o=im.get(k);if(o.b&&!k.includes('vitor')){o.b.close();}im.delete(k)}}throw e.p}
export const clip=(n,t,N,fps=30)=>img(`assets/clips/${n}/${String(cl(Math.floor(t*fps)+1,1,N)).padStart(3,'0')}.jpg`);
export const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)))};
export const box=(x,y,w,h,r,c)=>{if(w<=0||h<=0)return;rr(x,y,w,h,r);g.fillStyle=c;g.fill()};
export function txt(s,x,y,sz,o={}){const{f='AB',c=WH,a='center',ls=0,sc=1,rot=0,al=1,b='alphabetic',w='',st='',sx=1,sy=1}=o;if(al<=0||sc<=0)return;S(()=>{g.translate(x,y);g.rotate(rot);g.scale(sc*sx,sc*sy);g.globalAlpha*=al;g.font=`${st} ${w} ${sz}px ${f}`;g.textAlign=a;g.textBaseline=b;g.letterSpacing=ls+'px';g.fillStyle=c;if(o.sh){g.shadowColor=o.sh;g.shadowBlur=o.sb||30;g.shadowOffsetY=o.sy2||0}g.fillText(s,x*0+(a=='center'?ls/2:0),0)})}
export const tw=(s,sz,f='AB',ls=0,w='',st='')=>{g.save();g.font=`${st} ${w} ${sz}px ${f}`;g.letterSpacing=ls+'px';const v=g.measureText(s).width;g.restore();return v};
export const fit=(s,w,f='AB',ls=0)=>100*w/tw(s,100,f,ls);
// triângulo de play com cantos arredondados; r = raio do círculo que o contém
export function play(x,y,r,rot=0,c=P,k=.16){S(()=>{g.translate(x,y);g.rotate(rot);const q=r*k,R=r-q*1.6;g.beginPath();for(let i=0;i<3;i++){const a=i*2*Math.PI/3;g.lineTo(Math.cos(a)*R,Math.sin(a)*R)}g.closePath();g.fillStyle=g.strokeStyle=c;g.lineJoin='round';g.lineWidth=q*2;g.fill();g.stroke()})}
export function cursor(x,y,s=1,press=0){S(()=>{g.translate(x,y);g.scale(s*(1-.18*press)*2.6,s*(1-.18*press)*2.6);g.beginPath();[[0,0],[0,25],[6,19.5],[10,28.5],[14.2,26.7],[10.3,18],[18.3,17.6]].forEach(p=>g.lineTo(...p));g.closePath();g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=12;g.shadowOffsetY=6;g.fillStyle='#fff';g.fill();g.shadowColor='transparent';g.lineJoin='round';g.lineWidth=2;g.strokeStyle=K;g.stroke()})}
// alças de seleção
export function handles(x,y,w,h,c=P,k=1,d=1){S(()=>{g.strokeStyle=c;g.lineWidth=4;g.globalAlpha*=d;const P=2*(w+h);g.setLineDash([P*k,P]);g.strokeRect(x,y,w,h);g.setLineDash([]);const s=26*Math.min(1,k*1.4);for(const[u,v]of[[0,0],[1,0],[0,1],[1,1],[.5,0],[.5,1],[0,.5],[1,.5]]){g.fillStyle='#fff';g.fillRect(x+w*u-s/2,y+h*v-s/2,s,s);g.lineWidth=4;g.strokeRect(x+w*u-s/2,y+h*v-s/2,s,s)}})}
// selo de capítulo
export function seal(n,l,t,o={}){const{bg=P,fg=WH,b2=K,f2=WH}=o;const e=spr(t,2.6,9);if(t<=0)return;const w=tw(l,38,'MO',3)+56;S(()=>{g.translate(64,236);g.save();g.translate(48,42);g.scale(e,e);g.translate(-48,-42);box(0,0,96,84,14,bg);txt(n,48,58,46,{c:fg});g.restore();const p=E.out(pr(t,.12,.45));if(p>0){rr(108,0,w*p,84,14);g.fillStyle=b2;g.fill();g.clip();txt(l,136,56,38,{f:'MO',c:f2,a:'left',ls:3})}})}
export const tag=(t,c='rgba(255,255,255,.75)',al=1,y=1572)=>txt(t,64,y,30,{f:'IN',w:600,c,a:'left',al});
// texto que sobe por trás de uma linha
export function rise(s,x,y,sz,t,o={}){const p=E.expo(pr(t,0,o.d||.4));if(t<=0)return;S(()=>{g.beginPath();g.rect(0,y-sz*.95,W,sz*1.2);g.clip();txt(s,x,y+(1-p)*sz*1.15,sz,o)})}
