export const R='#7A36FF',P='#0B0A10',B='#F5F5F0',Y='#FFD60A';
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,sg=(t,a,b)=>cl((t-a)/(b-a));
export const out=t=>1-(1-t)**4,io=t=>t<.5?8*t**4:1-(-2*t+2)**4/2,ii=t=>t**3;
export const mola=(t,z=.42,w=13)=>t<=0?0:1-Math.exp(-z*w*t)*(Math.cos(w*Math.sqrt(1-z*z)*t)+z/Math.sqrt(1-z*z)*Math.sin(w*Math.sqrt(1-z*z)*t));
export const pul=t=>{const f=((t-.05)%.5+.5)%.5;return Math.exp(-f*9)};   // pulso no tempo da música (120 bpm)
export function rr(c,x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,Math.min(r,w/2,h/2))}
export function cx_(c,x,y,w,h,r,cor){c.fillStyle=cor;rr(c,x,y,w,h,r);c.fill()}
export function tx(c,s,x,y,z,o={}){c.font=`${o.p||800} ${z}px ${o.f||'M'}`;c.textAlign=o.al||'left';c.textBaseline=o.bl||'alphabetic';c.fillStyle=o.c||B;c.letterSpacing=(o.ls||0)+'px';c.fillText(s,x,y);c.letterSpacing='0px'}
// letra por letra: sobe, clareia e assenta
export function letras(c,s,x,y,z,t,o={}){const st=o.st||.028,d=o.d||.3;c.save();c.font=`${o.p||800} ${z}px ${o.f||'M'}`;c.textBaseline='alphabetic';c.textAlign='left';const ls=(o.ls??-.02)*z;c.letterSpacing=ls+'px';const L=c.measureText(s).width-ls,x0=o.al=='left'?x:x-L/2;
 for(let i=0;i<s.length;i++){const q=(t-i*st)/d;if(q<=0)continue;const k=out(cl(q)),a=c.measureText(s.slice(0,i+1)).width-c.measureText(s[i]).width;c.globalAlpha=(o.a??1)*cl(q*1.6);c.fillStyle=o.c||P;c.fillText(s[i],x0+a,y+(1-k)*z*.55)}c.restore();return L}
export function cobre(c,im,x,y,w,h,k=1,fy=.5){if(!im)return;const e=Math.max(w/im.width,h/im.height)*k,sw=w/e,sh=h/e;c.drawImage(im,(im.width-sw)/2,(im.height-sh)*fy,sw,sh,x,y,w,h)}
export function sombra(c,cor,b,y){c.shadowColor=cor;c.shadowBlur=b;c.shadowOffsetY=y}
