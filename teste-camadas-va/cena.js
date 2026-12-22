// Teste de camadas VA: 12 s, 1080x1920, 30 fps, 90 BPM (batida = 20 quadros).
import * as T from 'three';
const W=1080,H=1920,ROXO='#7A36FF',AM='#FFD60A',BR='#F5F5F0',PT='#0B0A10';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,rampa=(f,a,b)=>cl((f-a)/(b-a));
const sai=t=>1-(1-t)**3,vai=t=>t*t*(3-2*t),mola=t=>t<=0?0:t>=1?1:1-Math.exp(-6*t)*Math.cos(10*t);
const rnd=n=>{const x=Math.sin(n*127.1+3.7)*43758.5453;return x-Math.floor(x)};
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const img=u=>new Promise((r,e)=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>e(Error(u));i.src=u});
await Promise.all(['900 40px M','800 40px M','600 40px J','40px P'].map(f=>document.fonts.load(f,'AÇ')));
const dados=await (await fetch('assets/dados.json')).json(),logo=await img('assets/logo-com-nome-fundo-escuro.png');

// ---------- palco 3D: 1 unidade = 1 px no plano da pessoa (z=0) ----------
const gl=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);gl.setClearColor(0,0);
gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.15;
const D=2600,cam=new T.PerspectiveCamera(2*Math.atan(H/2/D)*180/Math.PI,W/H,50,9000),cena=new T.Scene;
const tex=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const basico=(t,o={})=>new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,toneMapped:false,...o});

// fundo: estúdio escuro com tubos de luz
const fc=cv(1200,1800),fx=fc.getContext('2d');
fx.fillStyle=PT;fx.fillRect(0,0,1200,1800);
let g=fx.createRadialGradient(600,820,40,600,820,760);g.addColorStop(0,'rgba(122,54,255,.50)');g.addColorStop(.5,'rgba(76,30,180,.20)');g.addColorStop(1,'rgba(11,10,16,0)');fx.fillStyle=g;fx.fillRect(0,0,1200,1800);
for(let i=0;i<9;i++){fx.fillStyle=`rgba(255,255,255,${.012+.012*(i%2)})`;fx.fillRect(i*140,0,128,1290)}
const tubo=(x,y,w,h,r,c,bl)=>{fx.save();fx.translate(x,y);fx.rotate(r);for(const[b,a]of[[bl*4,.5],[bl,1]]){fx.filter=`blur(${b}px)`;fx.globalAlpha=a;fx.fillStyle=c;fx.fillRect(-w/2,-h/2,w,h)}fx.restore()};
tubo(170,640,16,820,.06,ROXO,9);tubo(1040,560,16,700,-.08,ROXO,9);tubo(960,900,8,460,-.08,'#d9ccff',7);tubo(330,250,430,9,-.12,'#cbb8ff',8);
g=fx.createLinearGradient(0,1240,0,1800);g.addColorStop(0,'rgba(5,4,8,0)');g.addColorStop(.15,'rgba(5,4,8,.8)');g.addColorStop(1,'rgba(5,4,8,1)');fx.fillStyle=g;fx.fillRect(0,1240,1200,560);
const fundo=new T.Mesh(new T.PlaneGeometry(2400,3600),basico(tex(fc)));fundo.position.z=-1300;fundo.renderOrder=-10;cena.add(fundo);

// pessoa: textura com transparência, preto e branco regulável e contraluz roxa na borda
const ptex=new T.Texture;ptex.colorSpace=T.NoColorSpace;ptex.generateMipmaps=false;ptex.minFilter=T.LinearFilter;ptex.premultiplyAlpha=false;
const pm=new T.ShaderMaterial({transparent:true,depthWrite:false,toneMapped:false,uniforms:{m:{value:ptex},sat:{value:1},luz:{value:1},borda:{value:1}},
vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
fragmentShader:`uniform sampler2D m;uniform float sat,luz,borda;varying vec2 v;void main(){vec4 c=texture2D(m,v);if(c.a<.01)discard;
vec3 k=pow(c.rgb,vec3(.80))*luz;float y=dot(k,vec3(.3,.59,.11));vec3 pb=vec3(smoothstep(.02,.92,y));k=mix(pb,mix(vec3(y),k,.86),sat);
float a=0.;for(int i=0;i<4;i++){float d=float(i+1)*.0042;a+=texture2D(m,v+vec2(d,d*.7)).a+texture2D(m,v+vec2(-d,d*.7)).a;}
float r=pow(1.-a/8.,1.3)*borda;k+=vec3(.56,.30,1.)*r*1.25;k*=mix(.55,1.,smoothstep(0.,.32,v.y));gl_FragColor=vec4(k,c.a);}`});
const PS=1.3,PW=1300*PS,PH=1080*PS,pessoa=new T.Mesh(new T.PlaneGeometry(PW,PH),pm);pessoa.position.y=-H/2+PH/2-14;pessoa.renderOrder=2;cena.add(pessoa);
const mundo=(x,y)=>[(x-650)*PS,pessoa.position.y+PH/2-y*PS];      // pixel do recorte -> palco

// A: palavra gigante atrás e anel de texto que dá a volta
const texto=(s,f,w,h,cor,o={})=>{const c=cv(w,h),x=c.getContext('2d');x.font=f;x.textAlign='center';x.textBaseline='middle';if(o.contorno){x.lineWidth=o.contorno;x.strokeStyle=cor;x.strokeText(s,w/2,h/2)}else{x.fillStyle=cor;x.fillText(s,w/2,h/2)}return tex(c)};
const letras=[...'ATRÁS'].map((l,i)=>{const m=new T.Mesh(new T.PlaneGeometry(420,520),basico(texto(l,'900 390px M',420,520,ROXO)));m.renderOrder=0;cena.add(m);return m});
const EL=.74,mede=cv(9,9).getContext('2d');mede.font='900 390px M';const lw=[...'ATRÁS'].map(l=>(mede.measureText(l).width-14)*EL),lt=lw.reduce((a,b)=>a+b);
const RA=660,CIR=2*Math.PI*RA,rc=cv(4096,256),rx=rc.getContext('2d');rx.font='900 215px M';rx.textBaseline='middle';
{const s='E NA FRENTE',w=rx.measureText(s).width,e=Math.min(1,1860/w);for(let k=0;k<2;k++){rx.save();rx.translate(k*2048+50,140);rx.scale(e,1);rx.fillStyle='#fff';rx.fillText(s,0,0);rx.restore();rx.fillStyle='#fff';rx.beginPath();rx.arc(k*2048+1990,134,26,0,7);rx.fill()}}
const rt=tex(rc);rt.wrapS=T.RepeatWrapping;const anel=new T.Group,ag=new T.CylinderGeometry(RA,RA,CIR/16,128,1,true);
const af=new T.Mesh(ag,basico(rt,{color:'#8347ff'})),at=new T.Mesh(ag,basico(rt,{side:T.BackSide,color:'#3b1a86'}));af.renderOrder=4;at.renderOrder=1;anel.add(af,at);cena.add(anel);
const soltas='IDEIA RITMO CORTE CAMADA SOM LUZ EDIÇÃO MOVIMENTO PROFUNDIDADE'.split(' ').map((s,i)=>{const m=new T.Mesh(new T.PlaneGeometry(420,60),basico(texto(s,'600 30px J',420,60,i%3?'#b9a4ee':BR)));m.renderOrder=-1;m.position.set((rnd(i)-.5)*1300,(rnd(i+40)-.35)*1500,-250-rnd(i+80)*600);cena.add(m);return m});

// poeira
const pg=new T.BufferGeometry,pv=[];for(let i=0;i<170;i++)pv.push((rnd(i)-.5)*1800,(rnd(i+500)-.5)*2300,-900+rnd(i+900)*1500);pg.setAttribute('position',new T.Float32BufferAttribute(pv,3));
const bc=cv(32,32),bx=bc.getContext('2d');g=bx.createRadialGradient(16,16,0,16,16,16);g.addColorStop(0,'#fff');g.addColorStop(1,'#fff0');bx.fillStyle=g;bx.fillRect(0,0,32,32);
const poeira=new T.Points(pg,new T.PointsMaterial({map:tex(bc),size:9,color:'#bfa6ff',transparent:true,opacity:.5,depthWrite:false,blending:T.AdditiveBlending}));poeira.renderOrder=3;cena.add(poeira);

// objetos 3D
{const s=new T.Scene;s.add(new T.Mesh(new T.SphereGeometry(50,16,8),new T.MeshBasicMaterial({color:'#1c1530',side:T.BackSide})));
for(const[x,y,z,w,h,c,i]of[[0,30,5,34,14,'#ffffff',7],[-34,4,8,8,34,'#b79bff',7],[34,4,8,8,34,'#ffffff',5],[0,-30,0,40,20,'#4a20b0',2]]){const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)}
cena.environment=new T.PMREMGenerator(gl).fromScene(s,.03,.1,200).texture}
const sol=new T.DirectionalLight('#fff',1.6);sol.position.set(-500,900,1200);cena.add(sol);
const mat=(c,r=.28,m=0)=>new T.MeshPhysicalMaterial({color:c,roughness:r,metalness:m,clearcoat:.7,clearcoatRoughness:.2});
const RO=mat('#6a22ff'),YE=mat('#ffc800'),WH=mat('#f0eff5',.35),BK=mat('#15131d',.3),CR=mat('#cfc4ff',.12,1);
const ret=(w,h,r)=>{const s=new T.Shape,x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-Math.PI/2,0);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,Math.PI/2);s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,Math.PI,1.5*Math.PI);return s};
const ext=(s,d,m,b=7)=>{const q=new T.ExtrudeGeometry(s,{depth:d,bevelSize:b,bevelThickness:b,bevelSegments:5,curveSegments:20});q.center();return new T.Mesh(q,m)};
const pol=p=>{const s=new T.Shape;p.forEach(([x,y],i)=>i?s.lineTo(x,y):s.moveTo(x,y));return s};
const grupo=(...m)=>{const q=new T.Group;q.add(...m);return q},em=(m,x,y,z)=>(m.position.set(x,y,z),m);
const fazPlay=()=>grupo(ext(ret(190,134,36),30,RO),em(ext(pol([[-24,-32],[-24,32],[34,0]]),8,WH,4),4,0,30));
const fazBalao=()=>{const s=ret(170,116,50);return grupo(ext(s,26,WH),em(ext(pol([[0,0],[44,8],[4,-36]]),18,WH,4),-40,-66,0),...[-42,0,42].map(x=>em(new T.Mesh(new T.SphereGeometry(13,20,12),RO),x,0,22)))};
const fazClaq=()=>{const t=ext(ret(170,28,6),24,WH,4);t.rotation.z=.28;return grupo(ext(ret(170,110,12),24,BK),em(t,4,92,0),...[-50,0,50].map(x=>{const q=ext(pol([[0,0],[22,0],[34,26],[12,26]]),4,BK,1);q.position.set(x+4,92+x*.28,20);q.rotation.z=.28;return q}))};
const fazRaio=()=>ext(pol([[10,95],[-52,-8],[-6,-8],[-20,-95],[52,18],[6,18],[34,95]]),24,YE);
const fazCor=()=>{const s=new T.Shape;s.moveTo(0,-62);s.bezierCurveTo(-95,-5,-85,66,-38,66);s.bezierCurveTo(-14,66,0,48,0,32);s.bezierCurveTo(0,48,14,66,38,66);s.bezierCurveTo(85,66,95,-5,0,-62);return ext(s,28,RO,12)};
const fazVA=()=>grupo(ext(pol([[-188,85],[-136,85],[-61,-45],[14,85],[72,85],[170,-85],[118,-85],[43,45],[-32,-85],[-90,-85]]),34,RO,5),em(ext(pol([[43,-5],[89,-85],[-3,-85]]),34,YE,5),43,-45,0));
const geo=(q,m)=>new T.Mesh(q,m);
const OBJ=[[fazPlay(),.8,560,-60],[geo(new T.TorusGeometry(62,27,28,56),RO),.9,600,260],[fazBalao(),1.75,590,-330],[geo(new T.SphereGeometry(58,48,32),CR),2.5,600,120],[fazClaq(),3.3,600,430],[fazRaio(),4.1,570,-190],[fazCor(),4.9,620,500],[geo(new T.IcosahedronGeometry(66,0),RO),5.6,600,-420],
[geo(new T.TorusKnotGeometry(44,15,120,18),WH),.45,700,560],[geo(new T.SphereGeometry(30,32,24),YE),1.3,560,60],[geo(new T.CapsuleGeometry(26,70,12,28),WH),3.75,640,20],[geo(new T.SphereGeometry(24,32,24),RO),2.95,540,-250]].map(([m,a,r,y],i)=>{m.renderOrder=0;cena.add(m);return{m,a,r,y,i}});

// ---------- camadas 2D ----------
const c=cv(W,H),x=c.getContext('2d'),peq=cv(270,480),px=peq.getContext('2d'),tmp=cv(W,H),tx=tmp.getContext('2d');
const tela=(X,Y,Z=0)=>{const v=new T.Vector3(X,Y,Z).project(cam);return[(v.x+1)*W/2,(1-v.y)*H/2]};
function legenda(f,ini,pal,y,ate=1e9){ // palavra por palavra, a ativa em amarelo
 const n=pal.findLastIndex(([,q])=>f>=ini+q);if(n<0)return;x.save();x.font='900 78px M';x.textBaseline='middle';x.lineJoin='round';
 const w=pal.map(([s])=>x.measureText(s).width),es=24;let X=(W-90)/2-(w.reduce((a,b)=>a+b)+es*(w.length-1))/2;
 pal.forEach(([s,q],i)=>{if(i<=n){const k=mix(.6,1,mola(cl((f-ini-q)/9)));x.save();x.translate(X+w[i]/2,y);x.scale(k,k);x.textAlign='center';x.lineWidth=18;x.strokeStyle=PT;x.strokeText(s,0,0);x.fillStyle=i==n&&f<ate?AM:BR;x.fillText(s,0,0);x.restore()}X+=w[i]+es});x.restore()}
function mono(s,X,Y,t=26,cor=BR,al='left'){x.font=`600 ${t}px J`;x.textAlign=al;x.textBaseline='alphabetic';x.fillStyle=cor;x.fillText(s,X,Y)}
const OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109];
const OE=[33,160,158,133,153,144],OD=[362,385,387,263,373,380],BOCA=[61,40,37,0,267,270,291,321,314,17,84,91],NAR=[168,6,197,195,5,4],SOB=[70,63,105,66,107],SO2=[300,293,334,296,336];
function rosto(f){const q=dados.rosto[f];if(!q)return;const P=q.map(([a,b])=>tela(...mundo(a,b))),t=f-80,e=sai(rampa(t,2,14)),fim=rampa(t,52,60);x.save();x.globalAlpha=1-fim;
 const X=P.map(p=>p[0]),Y=P.map(p=>p[1]),a=Math.min(...X)-60,b=Math.max(...X)+60,u=Math.min(...Y)-80,v=Math.max(...Y)+50,m=(1-e)*90;
 x.strokeStyle=BR;x.lineWidth=5;for(const[i,j,s,r]of[[a-m,u-m,1,1],[b+m,u-m,-1,1],[a-m,v+m,1,-1],[b+m,v+m,-1,-1]]){x.beginPath();x.moveTo(i+54*s,j);x.lineTo(i,j);x.lineTo(i,j+54*r);x.stroke()}
 const lin=u+(v-u)*vai(rampa(t,5,22));
 x.shadowColor=ROXO;x.shadowBlur=18;x.fillStyle='#cdb9ff';P.forEach((p,i)=>{if(i%2==0&&p[1]<lin){x.beginPath();x.arc(p[0],p[1],2.3,0,7);x.fill()}});
 const li=(ix,fe,d,cor,l)=>{const n=rampa(t,d,d+12)*(ix.length+(fe?1:0));if(n<=0)return;x.strokeStyle=cor;x.lineWidth=l;x.beginPath();for(let k=0;k<n;k++){const p=P[ix[k%ix.length]];k?x.lineTo(...p):x.moveTo(...p)}x.stroke()};
 li(OVAL,1,14,'#9a68ff',6);li(OE,1,20,BR,4);li(OD,1,20,BR,4);li(SOB,0,22,'#9a68ff',5);li(SO2,0,22,'#9a68ff',5);li(BOCA,1,24,'#9a68ff',5);li(NAR,0,24,BR,3);
 x.shadowBlur=0;if(t>5&&t<23){const g=x.createLinearGradient(0,lin-120,0,lin);g.addColorStop(0,'#7A36FF00');g.addColorStop(1,'#7A36FF88');x.fillStyle=g;x.fillRect(a,lin-120,b-a,120);x.fillStyle=BR;x.fillRect(a,lin,b-a,4)}
 mono('RASTREAMENTO DE ROSTO',a,u-232,34);mono(t<22?`VARRENDO ${String(Math.round(rampa(t,5,22)*100)).padStart(3,'0')}%`:`${q.length} PONTOS`,a,u-194,28,'#b794ff');
 // etiqueta presa à testa, inclinada junto com a cabeça
 const s=mola(rampa(t,24,38));if(s>0){const A=P[33],B=P[263],r=Math.atan2(B[1]-A[1],B[0]-A[0]);x.translate(...P[10]);x.rotate(r);x.scale(s,s);x.fillStyle=ROXO;x.beginPath();x.roundRect(-178,-176,356,84,20);x.fill();x.beginPath();x.moveTo(-20,-94);x.lineTo(20,-94);x.lineTo(0,-62);x.fill();x.font='800 38px M';x.textAlign='center';x.textBaseline='middle';x.fillStyle=BR;x.fillText('colado no rosto',0,-133)}x.restore()}

// papel da colagem
const papel=cv(W,H);{const q=papel.getContext('2d');q.fillStyle='#ECE9E1';q.fillRect(0,0,W,H);const d=q.getImageData(0,0,W,H);for(let i=0;i<d.data.length;i+=4){const n=(Math.random()-.5)*13;d.data[i]+=n;d.data[i+1]+=n;d.data[i+2]+=n}q.putImageData(d,0,0)}
const TI=[[PT,AM,'900 118px M'],[ROXO,BR,'118px P'],[BR,PT,'900 118px M'],[AM,PT,'118px P'],[PT,BR,'118px P'],[ROXO,AM,'900 118px M']];
function recorte(s,f,ini,y,sd){const L=[...s],n=Math.floor(f/5);let X=(W-70)/2-L.length*61;L.forEach((l,i)=>{const t=f-ini-i*1.6;if(t>0){const[bg,fg,ft]=TI[Math.floor(rnd(i*7+sd)*6)],k=mix(1.7,1,sai(cl(t/6)));x.save();x.translate(X+61,y+(rnd(i+sd)-.5)*26);x.rotate((rnd(i+sd*3)-.5)*.2+(rnd(i+n)-.5)*.03);x.scale(k,k);x.globalAlpha=cl(t/3);x.shadowColor='#0007';x.shadowBlur=12;x.shadowOffsetY=7;x.fillStyle=bg;x.beginPath();const w=62;x.moveTo(-w+rnd(i)*8,-76);x.lineTo(w-rnd(i+1)*9,-72-rnd(i+2)*8);x.lineTo(w,76);x.lineTo(-w,72+rnd(i+4)*8);x.fill();x.shadowColor='transparent';x.font=ft;x.textAlign='center';x.textBaseline='middle';x.fillStyle=fg;x.fillText(l,0,4);x.restore()}X+=122})}
function traco(p,n,cor,l,sd){const m=Math.floor(p.length*cl(n));if(m<2)return;x.strokeStyle=cor;x.lineWidth=l;x.lineCap=x.lineJoin='round';x.beginPath();for(let i=0;i<m;i++){const a=p[i][0]+(rnd(i*3+sd)-.5)*5,b=p[i][1]+(rnd(i*5+sd)-.5)*5;i?x.lineTo(a,b):x.moveTo(a,b)}x.stroke()}
async function colagem(f,im){const t=f-220,sd=Math.floor(f/4)*17,z=mix(1.42,1.52,t/60),dx=(650)*z,by=H-1080*z+10;
 x.drawImage(papel,0,0);const b=sai(rampa(t,3,14));x.fillStyle=ROXO;x.save();x.translate(W,300);x.rotate(.03);x.fillRect(-640*b,0,700,820);x.restore();x.fillStyle=AM;x.fillRect(0,1010,sai(rampa(t,8,18))*250,40);
 const C=dados.contorno[f].map(([a,b])=>[(a-650)*z+W/2,by+b*z]);
 x.save();x.beginPath();C.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.fillStyle='#fff';x.shadowColor='#0006';x.shadowBlur=26;x.shadowOffsetX=10;x.shadowOffsetY=12;x.fill();x.restore();
 x.filter='grayscale(1) brightness(1.75) contrast(1.25)';x.drawImage(im,W/2-dx,by,1300*z,1080*z);x.filter='none';
 traco(C,rampa(t,6,26),PT,7,sd);
 // rabiscos próprios: raio, asterisco e setas
 const R=(p,X,Y,s)=>p.map(([a,b])=>[X+a*s,Y+b*s]);const fino=p=>p.flatMap((q,i)=>i?[...Array(6)].map((_,k)=>[mix(p[i-1][0],q[0],(k+1)/6),mix(p[i-1][1],q[1],(k+1)/6)]):[q]);
 traco(fino(R([[10,-95],[-52,8],[-6,8],[-20,95],[52,-18],[6,-18],[34,-95],[10,-95]],150,520,1.15)),rampa(t,14,24),ROXO,11,sd);
 for(const[a,d]of[[0,20],[1.05,22],[2.1,24]])traco(fino(R([[-Math.cos(a)*46,-Math.sin(a)*46],[Math.cos(a)*46,Math.sin(a)*46]],910,430,1)),rampa(t,d,d+4),AM,12,sd);
 traco(fino(R([[-110,-60],[-60,-20],[-20,-55],[20,-10],[60,-50],[100,0]],860,980,1)),rampa(t,20,30),BR,10,sd);
 recorte('OUTRO',f,226,1220,3);recorte('ESTILO',f,237,1390,8)}

function final(f){const t=f-280;x.fillStyle=PT;x.fillRect(0,0,W,H);const p=.8+.2*Math.sin(f/12);let q=x.createRadialGradient(540,860,20,540,860,900);q.addColorStop(0,`rgba(122,54,255,${.42*p*rampa(t,0,14)})`);q.addColorStop(1,'rgba(122,54,255,0)');x.fillStyle=q;x.fillRect(0,0,W,H);
 const w=880,h=w*logo.height/logo.width,k=mix(1.5,1,sai(rampa(t,2,14)))*mix(1,1.035,t/80);x.save();x.translate(540,840);x.scale(k,k);x.globalAlpha=rampa(t,2,8);x.drawImage(logo,-w/2,-h/2,w,h);x.restore();
 x.globalAlpha=sai(rampa(t,16,26));x.textAlign='center';x.textBaseline='middle';x.font='600 44px M';x.fillStyle=BR;x.fillText('@vitorantonio.edita',540,1010+20*(1-x.globalAlpha));x.globalAlpha=1;
 const b=mola(rampa(t,26,44));if(b>0){x.save();x.translate(540,1150);x.scale(b,b);x.fillStyle=ROXO;x.beginPath();x.roundRect(-290,-58,580,116,58);x.fill();x.font='800 46px M';x.fillStyle=BR;x.fillText('Orçamento na DM',20,2);x.fillStyle=AM;x.beginPath();x.arc(-232,0,11,0,7);x.fill();x.restore()}}

const CORTES=[80,140,220,280];
async function quadro(f){x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.filter='none';x.globalCompositeOperation='source-over';
 const im=f<280?await img(`assets/p/${String(f).padStart(3,'0')}.png`):0,A=f<80,B=f>=80&&f<140,O=f>=140&&f<220;
 if(f<220){ptex.image=im;ptex.needsUpdate=true;
  letras.forEach(m=>m.visible=A);anel.visible=A;soltas.forEach(m=>m.visible=A);OBJ.forEach(o=>o.m.visible=O);
  let z=D,cx=0,cy=0,ax=0;
  if(A){const t=f/80;z=mix(D,D*.90,vai(t));ax=mix(-90,90,t);cy=mix(0,-30,t);let X=-lt/2;letras.forEach((m,i)=>{const k=mola(cl((f+4-i*2)/14));m.position.set(X+lw[i]/2,mix(180,452,k),-260);X+=lw[i];m.scale.set(EL,mix(.3,1.05,k),1);m.material.opacity=cl((f+5-i*2)/4)});
   const e=sai(rampa(f,8,26));anel.position.y=mix(-560,-330,e);anel.rotation.set(.13,3.34-f*.042,-.07,'ZXY');const s=mix(.7,1,e);anel.scale.set(s,1,s);af.material.opacity=e;at.material.opacity=e;
   soltas.forEach((m,i)=>{m.position.y=(rnd(i+40)-.35)*1500+f*(1+rnd(i)*1.5);m.material.opacity=.6*rampa(f,i*2,i*2+10)})}
  if(B){const q=dados.rosto[f]||dados.rosto[80],r=[0,1].map(k=>{let s=0,n=0;for(let i=-6;i<=6;i++){const v=dados.rosto[cl(f+i,80,144)];if(v){s+=v[4][k];n++}}return s/n}),[X,Y]=mundo(...r),t=(f-80)/60;z=D*mix(.60,.53,vai(t));cx=X+20;cy=Y-60;ax=mix(-40,40,t)}
  if(O){const t=(f-140)/80;z=D*mix(.96,.9,vai(t));cy=-20;ax=mix(70,-70,t);OBJ.forEach(({m,a,r,y,i})=>{const k=mola(rampa(f,140+i*1.7,158+i*1.7)),w=a+f*.034+.6;m.position.set(Math.sin(w)*r*.9*k,(y-(y<400?380*vai(cl(Math.cos(w)*1.6)):-40))*mix(.3,1,k)+40+Math.sin(f/13+i)*22,Math.cos(w)*r*.82);m.rotation.set(Math.sin(f/20+i)*.4,Math.sin(f/17+i*2)*.75,Math.sin(f/23+i)*.25);m.scale.setScalar(Math.max(.001,k*1.12))})}
  pm.uniforms.sat.value=A?0:1;pm.uniforms.luz.value=A?1.22:1.12;poeira.position.y=f*.7;
  cam.position.set(cx+ax,cy,z);cam.lookAt(cx,cy,0);cam.updateMatrixWorld();fundo.material.color.set(A?'#9a8fb5':'#ffffff');
  gl.render(cena,cam);x.drawImage(gl.domElement,0,0);
  if(B)rosto(f);
  px.filter='brightness(.75) contrast(1.6) blur(9px)';px.drawImage(c,0,0,270,480);x.globalCompositeOperation='lighter';x.globalAlpha=.28;x.imageSmoothingQuality='high';x.drawImage(peq,0,0,W,H);x.globalAlpha=1;x.globalCompositeOperation='source-over';
  if(B)legenda(f,84,[['PRESO',0],['NO',9],['ROSTO',16]],1420);
  if(O){const t=(f-140)/16;if(t<1){x.save();x.globalCompositeOperation='lighter';x.strokeStyle=`rgba(170,120,255,${1-t})`;x.lineWidth=70*(1-t);x.beginPath();x.arc(540,760,sai(t)*1150,0,7);x.stroke();x.restore()}legenda(f,146,[['OBJETOS',0],['3D',12]],1385,166);legenda(f,166,[['EM',0],['VOLTA',7]],1480)}
 }else if(f<280)await colagem(f,im);else final(f);
 // cortes: puxão de zoom com rastro + clarão curto
 for(const k of CORTES){const d=f-k;if(d>=-3&&d<4){const s=d<0?(d+4)*.05:(4-d)*.05;tx.globalAlpha=1;tx.drawImage(c,0,0);for(let i=1;i<=6;i++){const e=1+s*i/2;x.globalAlpha=1/(i+1);x.drawImage(tmp,540-540*e,860-860*e,W*e,H*e)}x.globalAlpha=1;if(d>=0&&d<3){x.fillStyle=`rgba(200,175,255,${.5-.17*d})`;x.fillRect(0,0,W,H)}}}
 if(f<220){const q=x.createRadialGradient(540,900,560,540,960,1230);q.addColorStop(0,'#0000');q.addColorStop(1,'rgba(4,3,8,.75)');x.fillStyle=q;x.fillRect(0,0,W,H)}}
window.jpg=async f=>{await quadro(f);return c.toDataURL('image/jpeg',.96).split(',')[1]};window.pronto=true;
