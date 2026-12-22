// Marionete: malha com ossos sobre a arte pronta, desenhada em WebGL. Ângulos: 0 = para baixo, + = para a direita da tela.
const N=['front','wave','point','jump','pixel-art','editorial','comic-pop','3d-cinema-1','3d-cinema-2','3d-cinema-3'];const B={};const CW=2000,CH=2200;
let c,gl,pr,lo={};const cache=new Map();
const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x};
export async function carrega(){c=document.createElement('canvas');c.width=CW;c.height=CH;gl=c.getContext('webgl',{alpha:true,premultipliedAlpha:true,preserveDrawingBuffer:true,antialias:false});pr=gl.createProgram();
 gl.attachShader(pr,sh(gl.VERTEX_SHADER,`attribute vec2 p,t;varying vec2 v;uniform vec2 r;void main(){v=t;gl_Position=vec4(p/r*2.-1.,0,1);gl_Position.y*=-1.;}`));
 gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,`precision highp float;varying vec2 v;uniform sampler2D s;void main(){if(v.x<0.||v.y<0.||v.x>1.||v.y>1.)discard;gl_FragColor=texture2D(s,v);}`));gl.linkProgram(pr);gl.useProgram(pr);
 for(const k of['p','t'])lo[k]=gl.getAttribLocation(pr,k);lo.r=gl.getUniformLocation(pr,'r');gl.uniform2f(lo.r,CW,CH);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
 await Promise.all(N.map(async n=>{const d=await(await fetch(`assets/bon/${n}.json`)).json();const im=await createImageBitmap(await(await fetch(`assets/bon/${n}.png`)).blob());const k=d.ossos.length,nv=d.v.length/2;
  d.id={};d.ossos.forEach((o,i)=>d.id[o[0]]=i);d.par=d.ossos.map(o=>o[1]?d.id[o[1]]:-1);d.ang=d.ossos.map(o=>Math.atan2(o[4]-o[2],o[5]-o[3]));d.nv=nv;d.k=k;d.P=Float32Array.from(d.p);d.out=new Float32Array(nv*2);
  d.tb=gl.createBuffer();const uv=new Float32Array(nv*2);for(let i=0;i<nv;i++){uv[i*2]=d.v[i*2]/d.w;uv[i*2+1]=d.v[i*2+1]/d.h}gl.bindBuffer(gl.ARRAY_BUFFER,d.tb);gl.bufferData(gl.ARRAY_BUFFER,uv,gl.STATIC_DRAW);d.vb=gl.createBuffer();
  {const dm=[];for(let i=0;i<nv;i++){let m=0;for(let j=1;j<k;j++)if(d.p[i*k+j]>d.p[i*k+m])m=j;dm.push(m)}d.sus=[];d.t0=new Uint16Array(d.t);d.t1=new Uint16Array(d.t);const L=(a,b)=>Math.hypot(d.v[a*2]-d.v[b*2],d.v[a*2+1]-d.v[b*2+1]);for(let q=0;q<d.t.length;q+=3){const T=[d.t[q],d.t[q+1],d.t[q+2]];let s=0;for(let e=0;e<3;e++){const a=dm[T[e]],b=dm[T[(e+1)%3]];const A=d.ossos[a][0],Z=d.ossos[b][0],br=x=>/^[bm][ED]/.test(x),pe=x=>/^(c|p|pe)[ED]\d?$/.test(x);if(a!=b&&d.par[a]!=b&&d.par[b]!=a&&(br(A)!=br(Z)||(pe(A)&&pe(Z)&&n!='comic-pop'&&n!='editorial'&&A.slice(-1)!=Z.slice(-1))))s=1}if(s)d.sus.push([q,...T,L(T[0],T[1]),L(T[1],T[2]),L(T[2],T[0])])}}
  d.ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,d.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,d.t0,gl.DYNAMIC_DRAW);
  d.tx={};for(const f of['l','n']){const t=d.tx[f]=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);const q=f=='n'?gl.NEAREST:gl.LINEAR;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,q);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,q)}
  d.pes=[];for(const b of['peE','peD','pE','pD']){const j=d.id[b];for(let i=0;i<nv;i++)if(d.p[i*k+j]>.55)d.pes.push(i)}B[n]=d}));B['3d-cinema']=B['3d-cinema-1'];B['3d-cinema'].cam=['3d-cinema-1','3d-cinema-2','3d-cinema-3'].map(k=>B[k])}
export const info=n=>B[n];
// pose: {rel:{osso:giro}, abs:{osso:ângulo final}, mund:{osso:giro no mundo}, larg, alt}. devolve vértices em px da arte
function resolve(d,po){const W=[],M=[];d.ossos.forEach((o,i)=>{const p=d.par[i],b=o[0];let w=p<0?0:W[p];if(po.abs&&b in po.abs)w=d.ang[i]-po.abs[b];else if(po.mund&&b in po.mund)w=po.mund[b];else if(po.rel&&b in po.rel)w+=po.rel[b];W[i]=w;
  const jx=o[2],jy=o[3];let px=jx,py=jy;if(p>=0){const m=M[p];px=m[0]*jx+m[2]*jy+m[4];py=m[1]*jx+m[3]*jy+m[5]}
  const e=po.est?.[b]||1,cs=Math.cos(w),sn=Math.sin(w),an=d.ang[i],ux=Math.sin(an),uy=Math.cos(an);
  // esticada ao longo do osso
  const a=1+(e-1)*ux*ux,h=(e-1)*ux*uy,q=1+(e-1)*uy*uy;const m0=cs*a-sn*h,m2=cs*h-sn*q,m1=sn*a+cs*h,m3=sn*h+cs*q;M[i]=[m0,m1,m2,m3,px-m0*jx-m2*jy,py-m1*jx-m3*jy]});
 const{nv,k,P,v,out}=d;for(let i=0;i<nv;i++){const x=v[i*2],y=v[i*2+1];let X=0,Y=0;for(let j=0;j<k;j++){const w=P[i*k+j];if(w<.002)continue;const m=M[j];X+=w*(m[0]*x+m[2]*y+m[4]);Y+=w*(m[1]*x+m[3]*y+m[5])}out[i*2]=X;out[i*2+1]=Y}return M}
// desenha em g. (x,y): chão sob o quadril; s: altura final em px da figura de pé (equivale à altura da arte)
export function boneco(g,n,o={}){const D0=B[n],PS=D0.cam||[D0],{x=540,y=1500,s=1,pose={},flip=0,nearest=0,rot=0,sx=1,sy=1,solo=1,al=1,filtro}=o;let M,low=-1e9;for(const d of PS){M=resolve(d,pose);for(const i of d.pes)low=Math.max(low,d.out[i*2+1])}
 const pv=D0.ossos[0],px=M[0][0]*pv[2]+M[0][2]*pv[3]+M[0][4],py=M[0][1]*pv[2]+M[0][3]*pv[3]+M[0][5],ky=solo?low+(o.suav?(py+o.perna-low)*o.suav:0):py,q=Math.min(s,1);
 gl.viewport(0,0,CW,CH);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
 for(const d of PS){const O=new Float32Array(d.out.length);for(let i=0;i<O.length;i+=2){O[i]=(d.out[i]-px)*q+CW/2;O[i+1]=(d.out[i+1]-py)*q+CH*.52}
 gl.bindTexture(gl.TEXTURE_2D,d.tx[nearest?'n':'l']);gl.bindBuffer(gl.ARRAY_BUFFER,d.vb);gl.bufferData(gl.ARRAY_BUFFER,O,gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(lo.p);gl.vertexAttribPointer(lo.p,2,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ARRAY_BUFFER,d.tb);gl.enableVertexAttribArray(lo.t);gl.vertexAttribPointer(lo.t,2,gl.FLOAT,false,0,0);
 // pele esticada entre partes que não se ligam (braço e tronco, perna e perna) é cortada
 {const D=(a,b)=>Math.hypot(d.out[a*2]-d.out[b*2],d.out[a*2+1]-d.out[b*2+1]);for(const[i,a,b,e,x1,x2,x3]of d.sus){const r=D(a,b)>x1*1.75||D(b,e)>x2*1.75||D(e,a)>x3*1.75;d.t1[i]=a;d.t1[i+1]=r?a:b;d.t1[i+2]=r?a:e}}
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,d.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,d.t1,gl.DYNAMIC_DRAW);gl.drawElements(gl.TRIANGLES,d.t.length,gl.UNSIGNED_SHORT,0)}
 const e=s/q;g.save();g.translate(x,y);g.rotate(rot);g.scale((flip?-1:1)*sx*e,sy*e);g.globalAlpha*=al;if(filtro)g.filter=filtro;g.drawImage(c,-CW/2,-CH*.52-(solo?(ky-py)*q:0));g.restore();return{h:(ky-py)*s}}
// ponto (px da arte) depois da pose, relativo ao quadril/chão, já em px de tela
export function ponto(n,osso,o){const d=B[n];const M=resolve(d,o.pose||{});let low=-1e9;for(const i of d.pes)low=Math.max(low,d.out[i*2+1]);const b=d.ossos[d.id[osso]],m=M[d.id[osso]],pv=d.ossos[0],f=(m,x,y)=>[m[0]*x+m[2]*y+m[4],m[1]*x+m[3]*y+m[5]];const a=f(m,b[4],b[5]),p=f(M[0],pv[2],pv[3]);return[o.x+(o.flip?-1:1)*(a[0]-p[0])*o.s,o.y+(a[1]-(o.solo===0?p[1]:low))*o.s]}
const PI=Math.PI,cos=Math.cos,sin=Math.sin;
// giro que deixa cada sola no chão, por desenho
const SOLA={walk:{D:.24,E:-.62},editorial:{D:.24,E:-.6},'3d-cinema':{D:.28,E:-.42},'comic-pop':{D:.66,E:-1.15}};
export function andar(n,f,o={}){const{A=.44,K=.95,braco=.4,corre=0,incl=0}=o;const L={abs:{},mund:{pelve:incl*.3,tronco:incl+.02*sin(f*2)},rel:{cabeca:-.02*sin(f*2+.6)-incl*.6}};
 for(const[s,p]of[['D',f],['E',f+PI]]){const c=cos(p),sw=Math.max(0,-sin(p));const th=A*c+(corre?.22*sw+.12:.05);const fl=corre?.25+K*1.35*Math.pow(sw,1.1)+.35*Math.max(0,-c)*(.4+sw):.07+K*Math.pow(sw,1.25)+.10*Math.max(0,sin(p));
  L.abs['c'+s]=th;L.abs['p'+s]=th-fl;const st=sin(p)>=0;let pit=c>0?-.32*Math.pow(c,3):.0;if(c<0)pit+=.62*Math.pow(-c,2)*(st?1:1);pit+=.35*sw*(1-Math.max(0,c));if(corre)pit*=1.25;L.mund['pe'+s]=SOLA[n][s]+pit}
 L.amp=braco;return L}
