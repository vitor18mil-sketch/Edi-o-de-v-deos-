// Portfólio VA, estética automotiva: 18,5 s, 1080x1920, 30 fps, 120 BPM (batida = 15 quadros).
import * as T from 'three';
const W=1080,H=1920,ROXO='#7A36FF',AM='#FFD60A',BR='#F5F5F0',PT='#0B0A10',CX=490;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,rampa=(f,a,b)=>cl((f-a)/(b-a));
const sai=t=>1-(1-t)**3,vai=t=>t*t*(3-2*t),mola=t=>t<=0?0:t>=1?1:1-Math.exp(-6*t)*Math.cos(10*t);
const rnd=n=>{const x=Math.sin(n*127.1+3.7)*43758.5453;return x-Math.floor(x)};
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const img=u=>new Promise((r,e)=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>e(Error(u));i.src=u});
await Promise.all(['900 40px M','800 40px M','600 40px J','40px P'].map(f=>document.fonts.load(f,'AÇ')));
const logo=await img('assets/logo-com-nome-fundo-escuro.png'),p3=n=>String(n).padStart(3,'0');
const gl=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);gl.setClearColor(0,0);gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.1;
const tex=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const D=2600,cam=new T.PerspectiveCamera(2*Math.atan(H/2/D)*180/Math.PI,W/H,50,9000);

// ---------- objetos 3D do polimento ----------
const c3=new T.Scene;
{const s=new T.Scene;s.add(new T.Mesh(new T.SphereGeometry(50,16,8),new T.MeshBasicMaterial({color:'#17131f',side:T.BackSide})));
for(const[x,y,z,w,h,c,i]of[[0,30,5,34,14,'#ffffff',7],[-34,4,8,8,34,'#c9b5ff',7],[34,4,8,8,34,'#ffffff',6],[0,-30,0,40,20,'#5a2ad0',2]]){const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)}
c3.environment=new T.PMREMGenerator(gl).fromScene(s,.03,.1,200).texture}
const sol=new T.DirectionalLight('#fff',1.8);sol.position.set(-500,900,1200);c3.add(sol);
const mat=(c,r=.3,m=0)=>new T.MeshPhysicalMaterial({color:c,roughness:r,metalness:m,clearcoat:.8,clearcoatRoughness:.2});
const MS=(g,m,x=0,y=0,z=0)=>{const q=new T.Mesh(g,m);q.position.set(x,y,z);return q},cil=(a,b,h)=>new T.CylinderGeometry(a,b,h,56);
const politriz=new T.Group,pad=new T.Group;
pad.add(MS(cil(112,118,34),mat('#ffc800',.75),0,-150,0),MS(new T.TorusGeometry(112,16,20,64).rotateX(Math.PI/2),mat('#ffc800',.75),0,-150,0),MS(cil(100,104,16),mat('#15131d',.4),0,-124,0));
for(let i=0;i<6;i++)pad.add(MS(cil(9,9,38),mat('#d79f00',.8),Math.cos(i*1.047)*72,-151,Math.sin(i*1.047)*72));
politriz.add(pad,MS(cil(30,38,40),mat('#cfcad8',.2,1),0,-98,0),MS(cil(74,62,86),mat('#1a1722',.35),0,-40,0));
const corpo=MS(new T.CapsuleGeometry(56,250,14,36).rotateZ(Math.PI/2),mat('#6a22ff'),110,18,0),alca=MS(new T.TorusGeometry(74,17,18,40,Math.PI),mat('#1a1722',.4),0,18,0);alca.rotation.y=Math.PI/2;
const faixa=MS(cil(58,58,26).rotateZ(Math.PI/2),mat('#f0eff5'),66,18,0),bot=MS(new T.CapsuleGeometry(12,50,8,16).rotateZ(Math.PI/2),mat('#ffc800'),170,76,0),cabo=MS(new T.CapsuleGeometry(11,120,8,16).rotateZ(Math.PI/2.4),mat('#1a1722'),330,-10,0);
politriz.add(corpo,alca,faixa,bot,cabo);c3.add(politriz);
const gp=[];for(let i=0;i<=40;i++){const t=i/40*Math.PI;gp.push(new T.Vector2(Math.sin(t)*Math.pow(Math.sin(t/2),1.7)*50,Math.cos(t)*72))}
const gg=new T.LatheGeometry(gp,40),gm=new T.MeshPhysicalMaterial({color:'#b9a2ff',roughness:.04,metalness:.55,clearcoat:1,transparent:true,opacity:.92});
const gotas=[...Array(9)].map((_,i)=>{const m=new T.Mesh(gg,gm);c3.add(m);return{m,a:i*.698,r:230+rnd(i)*130,y:(rnd(i+9)-.5)*760,s:.45+rnd(i+20)*.75,i}});

// ---------- espuma em shader: c = quanto cobre, d = direção ----------
const ce=new T.Scene,co=new T.OrthographicCamera(-1,1,1,-1,0,1),em=new T.ShaderMaterial({transparent:true,toneMapped:false,uniforms:{c:{value:0},s:{value:0},d:{value:1},t:{value:0}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
fragmentShader:`uniform float c,s,d,t;varying vec2 v;
vec2 h2(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i).x,h2(i+vec2(1,0)).x,f.x),mix(h2(i+vec2(0,1)).x,h2(i+vec2(1,1)).x,f.x),f.y);}
float fb(vec2 p){float a=0.,k=.5;for(int i=0;i<5;i++){a+=k*n(p);p=p*2.03+7.1;k*=.5;}return a;}
vec2 bolha(vec2 p){vec2 i=floor(p),f=fract(p);float m=9.,a=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=h2(i+g);float r=length(g+o-f)/(.45+.6*o.x);if(r<m){m=r;a=o.y;}}return vec2(m,a);}
float alt(vec2 p){float a=0.;vec2 b=bolha(p*9.);a+=sqrt(max(0.,1.-b.x*b.x))*.55;b=bolha(p*23.+3.);a+=sqrt(max(0.,1.-b.x*b.x))*.28;b=bolha(p*57.+9.);a+=sqrt(max(0.,1.-b.x*b.x))*.14;return a*.8+fb(p*2.2)*.5;}
void main(){vec2 p=vec2(v.x,v.y*1.778);vec2 q=p+vec2(0.,-t*.05);float y=d>0.?v.y:1.-v.y;
float b=fb(q*3.2)*.42+fb(q*9.)*.13;float e1=c*1.55-b-y,e2=y+b-s*1.55;float e=min(e1,e2);float a=smoothstep(0.,.018,e);if(a<.003)discard;
float z=alt(q),dx=alt(q+vec2(.0035,0.))-z,dy=alt(q+vec2(0.,.0035))-z;vec3 N=normalize(vec3(-dx*1.5,-dy*1.5,.16));
float l=dot(N,normalize(vec3(-.45,.7,.65)));float sp=pow(max(0.,dot(N,normalize(vec3(-.3,.55,1.)))),42.);
vec3 k=mix(vec3(.60,.56,.76),vec3(.985,.98,1.),smoothstep(-.3,.8,l));k+=sp*.12;k*=mix(.62,1.,smoothstep(0.,.10,e));gl_FragColor=vec4(k,a);}`});ce.add(new T.Mesh(new T.PlaneGeometry(2,2),em));
const c=cv(W,H),x=c.getContext('2d'),tmp=cv(W,H),tx=tmp.getContext('2d'),peq=cv(270,480),px=peq.getContext('2d');x.imageSmoothingQuality='high';
function espuma(f,cob,some=0,dir=1){if(cob<=0||some>=1)return;em.uniforms.c.value=cob;em.uniforms.s.value=some;em.uniforms.d.value=dir;em.uniforms.t.value=f/30;gl.render(ce,co);x.drawImage(gl.domElement,0,0)}

// ---------- utilidades 2D ----------
function legenda(f,ini,pal,y,t=76){const n=pal.findLastIndex(([,q])=>f>=ini+q);if(n<0)return;x.save();x.font=`900 ${t}px M`;x.textBaseline='middle';x.lineJoin='round';const w=pal.map(([s])=>x.measureText(s).width),es=22;let X=CX-(w.reduce((a,b)=>a+b)+es*(w.length-1))/2;
 pal.forEach(([s,q],i)=>{if(i<=n){const k=mix(.6,1,mola(cl((f-ini-q)/9)));x.save();x.translate(X+w[i]/2,y);x.scale(k,k);x.textAlign='center';x.lineWidth=18;x.strokeStyle=PT;x.strokeText(s,0,0);x.fillStyle=i==n?AM:BR;x.fillText(s,0,0);x.restore()}X+=w[i]+es});x.restore()}
const estrela=(X,Y,r,a=1)=>{if(r<=0)return;x.save();x.translate(X,Y);x.globalCompositeOperation='lighter';x.globalAlpha=a;const g=x.createRadialGradient(0,0,0,0,0,r*.6);g.addColorStop(0,'rgba(200,170,255,.9)');g.addColorStop(1,'rgba(122,54,255,0)');x.fillStyle=g;x.fillRect(-r,-r,2*r,2*r);x.fillStyle='#fff';for(const[q,w]of[[1,.05],[.72,.045]]){for(let k=0;k<2;k++){x.beginPath();x.moveTo(-r*q,0);x.quadraticCurveTo(0,-r*w*.4,0,-r*w);x.quadraticCurveTo(0,-r*w*.4,r*q,0);x.quadraticCurveTo(0,r*w*.4,0,r*w);x.quadraticCurveTo(0,r*w*.4,-r*q,0);x.fill();x.rotate(Math.PI/2)}x.rotate(Math.PI/4);x.scale(.5,.5)}x.restore()};
const brilhoAte=(f,a,d)=>Math.sin(Math.PI*rampa(f,a,a+d));
function selo(claro){x.save();x.globalAlpha=1;x.filter='none';x.font='600 24px J';x.textAlign='left';x.textBaseline='middle';const s='DEMONSTRAÇÃO DE TÉCNICA',w=x.measureText(s).width;x.fillStyle='rgba(11,10,16,.72)';x.beginPath();x.roundRect(64,226,w+66,50,25);x.fill();x.fillStyle=AM;x.beginPath();x.arc(91,251,6,0,7);x.fill();x.fillStyle=BR;x.fillText(s,108,252);x.restore()}
const cheio=(im,z=1,ox=540,oy=960)=>x.drawImage(im,ox-ox*z,oy-oy*z,W*z,H*z);
const sombra=()=>{const g=x.createLinearGradient(0,900,0,H);g.addColorStop(0,'rgba(6,4,10,0)');g.addColorStop(1,'rgba(6,4,10,.8)');x.fillStyle=g;x.fillRect(0,900,W,H-900);const q=x.createLinearGradient(0,0,0,420);q.addColorStop(0,'rgba(6,4,10,.65)');q.addColorStop(1,'rgba(6,4,10,0)');x.fillStyle=q;x.fillRect(0,0,W,420)};

// palco do BRILHO
const palco=cv(W,H);{const q=palco.getContext('2d');q.fillStyle=PT;q.fillRect(0,0,W,H);let g=q.createRadialGradient(540,760,40,540,760,900);g.addColorStop(0,'rgba(110,60,220,.42)');g.addColorStop(.55,'rgba(60,28,140,.16)');g.addColorStop(1,'rgba(11,10,16,0)');q.fillStyle=g;q.fillRect(0,0,W,H);
 q.strokeStyle='rgba(255,255,255,.035)';q.lineWidth=2;for(let i=0;i<9;i++){q.beginPath();q.moveTo(i*135,0);q.lineTo(i*135,1100);q.stroke()}for(let i=0;i<9;i++){q.beginPath();q.moveTo(0,i*135);q.lineTo(W,i*135);q.stroke()}
 const tubo=(X,Y,w,h,r)=>{q.save();q.translate(X,Y);q.rotate(r);for(const[b,a,k]of[[40,.5,'#7A36FF'],[8,.9,'#d9ccff']]){q.filter=`blur(${b}px)`;q.globalAlpha=a;q.fillStyle=k;q.fillRect(-w/2,-h/2,w,h)}q.restore()};tubo(330,150,420,8,-.1);tubo(860,190,300,8,.12);tubo(1030,640,8,420,-.05);tubo(50,560,8,380,.05)}
const M9=cv(9,9).getContext('2d');M9.font='900 270px M';const PB=[...'BRILHO'],WB=PB.map(l=>M9.measureText(l).width),TB=WB.reduce((a,b)=>a+b),EB=930/TB;
function palavra(f){let X=540-930/2;PB.forEach((l,i)=>{const k=mola(cl((f+5-i*2)/16)),w=WB[i]*EB;x.save();x.translate(X+w/2,772-46*vai(f/90)+(1-k)*320);x.scale(EB,EB*1.78);x.globalAlpha=cl((f+6-i*2)/5);x.font='900 270px M';x.textAlign='center';x.textBaseline='alphabetic';const v=(f-16)*34-200,g=x.createLinearGradient((v-X-w/2)/EB-260,0,(v-X-w/2)/EB+120,-90);g.addColorStop(0,'#7A36FF');g.addColorStop(.5,'#efe6ff');g.addColorStop(1,'#7A36FF');x.fillStyle=g;x.fillText(l,0,0);x.restore();X+=w})}

const papel=cv(W,H);{const q=papel.getContext('2d');q.fillStyle='#ECE9E1';q.fillRect(0,0,W,H);const d=q.getImageData(0,0,W,H);for(let i=0;i<d.data.length;i+=4){const n=(rnd(i*.37)-.5)*13;d.data[i]+=n;d.data[i+1]+=n;d.data[i+2]+=n}q.putImageData(d,0,0)}
const po=cv(1080,720);{const q=po.getContext('2d');for(let i=0;i<2600;i++){q.fillStyle=`rgba(190,178,160,${.12+rnd(i)*.4})`;q.beginPath();q.arc(rnd(i+.3)*1080,rnd(i+.7)*720,.6+rnd(i+.9)**4*5,0,7);q.fill()}q.filter='blur(16px)';for(let i=0;i<30;i++){q.fillStyle=`rgba(170,158,140,.17)`;q.beginPath();q.ellipse(rnd(i+50)*1080,rnd(i+80)*720,60+rnd(i)*160,24+rnd(i+4)*50,rnd(i)*3,0,7);q.fill()}}
const traco=(p,n,cor,l,sd)=>{const m=Math.floor(p.length*cl(n));if(m<2)return;x.strokeStyle=cor;x.lineWidth=l;x.lineCap=x.lineJoin='round';x.beginPath();for(let i=0;i<m;i++){const a=p[i][0]+(rnd(i*3+sd)-.5)*5,b=p[i][1]+(rnd(i*5+sd)-.5)*5;i?x.lineTo(a,b):x.moveTo(a,b)}x.stroke()};
const TI=[[PT,AM,'900 104px M'],[ROXO,BR,'104px P'],['#fff',PT,'900 104px M'],[AM,PT,'104px P'],[PT,BR,'104px P'],[ROXO,AM,'900 104px M']];
function recorte(s,f,ini,X0,y,sd){const n=Math.floor(f/5);[...s].forEach((l,i)=>{const t=f-ini-i*1.4;if(t<=0)return;const[bg,fg,ft]=TI[Math.floor(rnd(i*7+sd)*6)],k=mix(1.7,1,sai(cl(t/6)));x.save();x.translate(X0+i*106+53,y+(rnd(i+sd)-.5)*20);x.rotate((rnd(i+sd*3)-.5)*.18+(rnd(i+n)-.5)*.03);x.scale(k,k);x.globalAlpha=cl(t/3);x.shadowColor='#0007';x.shadowBlur=12;x.shadowOffsetY=7;x.fillStyle=bg;x.beginPath();x.moveTo(-54+rnd(i)*7,-66);x.lineTo(54-rnd(i+1)*8,-63-rnd(i+2)*6);x.lineTo(54,66);x.lineTo(-54,62+rnd(i+4)*7);x.fill();x.shadowColor='transparent';x.font=ft;x.textAlign='center';x.textBaseline='middle';x.fillStyle=fg;x.fillText(l,0,4);x.restore()})}
function foto(im,X,Y,w,h,r,antes,ent,rev=1){if(ent<=0)return;x.save();x.translate(X+w/2+(1-sai(ent))*(antes?-900:900),Y+h/2);x.rotate(r);x.shadowColor='#0008';x.shadowBlur=34;x.shadowOffsetY=16;x.fillStyle='#fff';x.fillRect(-w/2-18,-h/2-18,w+36,h+36);x.shadowColor='transparent';x.beginPath();x.rect(-w/2,-h/2,w,h);x.clip();x.drawImage(palco,0,300,W,W*h/w,-w/2,-h/2,w,h);const z=w/1420*1.15;const pinta=a=>{x.filter=a?'grayscale(.9) brightness(.8) contrast(.72)':'brightness(1.15) contrast(1.12)';x.drawImage(im,-w/2-60,-h/2+18,1420*z,1440*z);x.filter='none';if(a){x.fillStyle='rgba(120,112,100,.24)';x.fillRect(-w/2,-h/2,w,h);x.drawImage(po,-w/2,-h/2,w,h)}};pinta(antes);
 if(!antes&&rev<1){x.save();x.beginPath();x.rect(-w/2+w*rev,-h/2,w,h);x.clip();pinta(1);x.restore();x.fillStyle=AM;x.fillRect(-w/2+w*rev-4,-h/2,8,h)}x.restore()}
function final(f){const t=f-465;x.fillStyle=PT;x.fillRect(0,0,W,H);const p=.8+.2*Math.sin(f/12);let q=x.createRadialGradient(540,860,20,540,860,900);q.addColorStop(0,`rgba(122,54,255,${.38*p*rampa(t,0,14)})`);q.addColorStop(1,'rgba(122,54,255,0)');x.fillStyle=q;x.fillRect(0,0,W,H);
 const w=880,h=w*logo.height/logo.width,k=mix(1.5,1,sai(rampa(t,2,14)))*mix(1,1.035,t/90);x.save();x.translate(540,820);x.scale(k,k);x.globalAlpha=rampa(t,2,8);x.drawImage(logo,-w/2,-h/2,w,h);x.restore();
 const a=sai(rampa(t,16,26));x.globalAlpha=a;x.textAlign='center';x.textBaseline='middle';x.font='600 44px M';x.fillStyle=BR;x.fillText('@vitorantonio.edita',540,990+20*(1-a));x.globalAlpha=1;
 const b=mola(rampa(t,26,44));if(b>0){x.save();x.translate(540,1130);x.scale(b,b);x.fillStyle=ROXO;x.beginPath();x.roundRect(-290,-58,580,116,58);x.fill();x.font='800 46px M';x.fillStyle=BR;x.fillText('Orçamento na DM',20,2);x.fillStyle=AM;x.beginPath();x.arc(-232,0,11,0,7);x.fill();x.restore()}}

const CORTES=[225,315,330,345,360,465];
async function quadro(f){x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.filter='none';x.globalCompositeOperation='source-over';
 if(f<90){const im=await img(`assets/r/${p3(f)}.png`),t=f/90,z=mix(1,1.07,vai(t));x.drawImage(palco,-30*z,-40*t,W*1.06,H*1.06);palavra(f);
  const w=1420*.93*z,h=1440*.93*z,X=mix(-120,-190,t),Y=H-h+60;x.drawImage(im,X,Y,w,h);
  // luz que corre pela lataria, só dentro do recorte
  tx.globalCompositeOperation='source-over';tx.clearRect(0,0,W,H);tx.drawImage(im,X,Y,w,h);tx.globalCompositeOperation='source-in';const v=mix(-500,1500,rampa(f,22,58)),g=tx.createLinearGradient(v-190,0,v+190,130);g.addColorStop(0,'rgba(150,100,255,0)');g.addColorStop(.5,'rgba(225,205,255,.42)');g.addColorStop(1,'rgba(150,100,255,0)');tx.fillStyle=g;tx.fillRect(0,0,W,H);x.globalCompositeOperation='lighter';x.drawImage(tmp,0,0);x.globalCompositeOperation='source-over';
  [[.56,.115,26,22],[.80,.20,38,20],[.18,.335,46,22],[.93,.55,54,20]].forEach(([a,b,i,d])=>estrela(X+a*w*.8,Y+b*h,brilhoAte(f,i,d)*170));
  sombra();legenda(f,22,[['QUE',0],['FAZ',7],['PARAR',14]],1330);espuma(f,sai(rampa(f,74,90))*1.12)}
 else if(f<150){const im=await img(`assets/q/${p3(f)}.jpg`);cheio(im,mix(1.12,1.02,vai(rampa(f,90,150))));sombra();legenda(f,106,[['COMEÇA',0],['NA',8]],1230);legenda(f,120,[['ESPUMA',0]],1332,104);espuma(f,1.12,vai(rampa(f,91,116)));espuma(f,sai(rampa(f,137,150))*1.12,0,-1)}
 else if(f<225){const im=await img(`assets/q/${p3(f)}.jpg`),r=await img(`assets/r/${p3(f)}.png`),z=mix(1.03,1.1,rampa(f,150,225));cheio(im,z,300,700);
  const k=mola(rampa(f,163,179));if(k>0){x.save();x.translate(560,mix(800,610,k));x.scale(1,1.45);x.font='900 218px M';x.textAlign='center';x.fillStyle=ROXO;x.globalAlpha=rampa(f,163,168);x.fillText('À MÃO',0,0);x.restore();x.save();x.beginPath();x.rect(0,0,W,1000);x.clip();cheio(r,z,300,700);x.restore()}
  sombra();legenda(f,172,[['CUIDADO',0],['DE',9],['VERDADE',15]],1330,66);[[820,900,186],[930,1120,200]].forEach(([a,b,i])=>estrela(a,b,brilhoAte(f,i,18)*150));espuma(f,1.12,vai(rampa(f,151,172)),-1)}
 else if(f<315){const im=await img(`assets/q/${p3(f)}.jpg`),r=await img(`assets/r/${p3(f)}.png`),t=(f-225)/90;cheio(im,1.03);sombra();x.fillStyle='rgba(8,5,14,.22)';x.fillRect(0,0,W,H);
  const e=mola(rampa(f,229,250));cam.position.set(mix(-60,60,t),0,D);cam.lookAt(0,0,0);politriz.position.set(-195,mix(900,300,e)+Math.sin(f/11)*12,150);politriz.rotation.set(.42,-.55+t*.9,-.12+Math.sin(f/15)*.05);politriz.scale.setScalar(1.12*e+.001);pad.rotation.y=f*.55;
  gotas.forEach(({m,a,r,y,s,i})=>{const w=a+f*.045,k=mola(rampa(f,236+i*2,254+i*2));m.position.set(-215+Math.sin(w)*r*k,250+y*k*.8+Math.sin(f/12+i)*16,Math.cos(w)*300);m.rotation.set(Math.sin(f/18+i)*.3,0,Math.sin(f/14+i)*.3);m.scale.setScalar(s*k+.001)});
  const pas=v=>{gotas.forEach(o=>o.m.visible=v?o.m.position.z>=0:o.m.position.z<0);politriz.visible=v;gl.render(c3,cam);x.drawImage(gl.domElement,0,0)};pas(false);cheio(r,1.03);pas(true);
  legenda(f,240,[['POLIDO',0],['ATÉ',10]],1230);legenda(f,258,[['REFLETIR',0]],1332,104);[[400,1010,262],[690,860,274],[250,880,288]].forEach(([a,b,i])=>estrela(a,b,brilhoAte(f,i,20)*190))}
 else if(f<375){const im=await img(`assets/q/${p3(f)}.jpg`),k=Math.floor((f-315)/15),t=(f-315)%15;cheio(im,mix(1.16,1.03,sai(t/15)));sombra();
  x.save();x.strokeStyle=BR;x.lineWidth=5;const m=mix(60,0,sai(rampa(t,0,7)));for(const[a,b,s,r]of[[110-m,380-m,1,1],[890+m,380-m,-1,1],[110-m,1130+m,1,-1],[890+m,1130+m,-1,-1]]){x.beginPath();x.moveTo(a+60*s,b);x.lineTo(a,b);x.lineTo(a,b+60*r);x.stroke()}x.font='600 34px J';x.fillStyle=BR;x.shadowColor='#000';x.shadowBlur=12;x.fillText(['LATARIA','CONSOLE','FAROL','ACABAMENTO'][k],134,440);x.fillStyle=AM;x.fillText(`0${k+1}/04`,134,486);x.restore();
  legenda(f,317,[['CADA',0],['DETALHE',13],['CONTA',28]],1330,72);if(k==2)estrela(620,700,brilhoAte(f,346,13)*330)}
 else if(f<465){const t=f-375,sd=Math.floor(f/4)*17,im=await img(`assets/r/${p3(Math.min(91,20+Math.floor(t*.7)))}.png`);x.drawImage(papel,0,0);const b=sai(rampa(t,2,14));x.fillStyle=ROXO;x.save();x.translate(W,800);x.rotate(-.03);x.fillRect(-700*b,-40,800,700);x.restore();x.fillStyle=AM;x.fillRect(0,1130,b*150,34);
  foto(im,64,344,770,440,-.045,1,rampa(t,1,12));foto(im,190,850,770,440,.03,0,rampa(t,14,26),vai(rampa(t,32,56)));recorte('ANTES',f,381,60,800,3);recorte('DEPOIS',f,411,200,1312,8);
  const cv2=[...Array(26)].map((_,i)=>{const q=i/25;return[mix(868,900,q)+Math.sin(q*3.1)*90,mix(560,820,q)]});traco(cv2,rampa(t,18,28),PT,11,sd);traco([[850,784],[872,806],[902,826],[922,796],[938,766]],rampa(t,27,31),PT,11,sd);
  for(const[a,d]of[[0,54],[1.05,56],[2.1,58]])traco([...Array(8)].map((_,i)=>[110+Math.cos(a)*mix(-44,44,i/7),1010+Math.sin(a)*mix(-44,44,i/7)]),rampa(t,d,d+4),AM,12,sd);
  if(t>56)estrela(620,960,brilhoAte(t,56,26)*230);x.font='600 23px J';x.textAlign='left';x.fillStyle='#4a4554';x.fillText('efeito simulado na edição',560,259)}
 else final(f);
 if(f>=225&&f<315||f<90){px.filter='brightness(.72) contrast(1.7) blur(9px)';px.drawImage(c,0,0,270,480);x.globalCompositeOperation='lighter';x.globalAlpha=.16;x.drawImage(peq,0,0,W,H);x.globalAlpha=1;x.globalCompositeOperation='source-over'}
 for(const k of CORTES){const d=f-k,g=k>315&&k<375;if(d>=(g?0:-3)&&d<(g?2:4)){const s=d<0?(d+4)*.05:(4-d)*(g?.02:.05);tx.globalCompositeOperation='source-over';tx.globalAlpha=1;tx.drawImage(c,0,0);for(let i=1;i<=6;i++){const e=1+s*i/2;x.globalAlpha=1/(i+1);x.drawImage(tmp,540-540*e,860-860*e,W*e,H*e)}x.globalAlpha=1;if(d>=0&&!g){x.fillStyle=`rgba(230,220,255,${.4-.12*d})`;x.fillRect(0,0,W,H)}}}
 if(f<465)selo()}
window.jpg=async f=>{await quadro(f);return c.toDataURL('image/jpeg',.96).split(',')[1]};window.pronto=true;
