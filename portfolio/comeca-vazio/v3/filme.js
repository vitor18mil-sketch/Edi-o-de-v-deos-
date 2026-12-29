// motor de cenas: bicho recortado + fundo + fita de luz que ilumina a imagem
const W=1080,H=1920,gl=document.getElementById('c').getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,alpha:false});
gl.getExtension('EXT_color_buffer_float');gl.getExtension('OES_texture_float_linear');gl.getExtension('EXT_float_blend');
const QV=`#version 300 es
in vec2 a;out vec2 l;void main(){l=a;gl_Position=vec4(a*2.-1.,0.,1.);}`;
// imagem: v=centro na foto(px),zoom,giro ; s=centro na tela
const LZ=`vec3 lz(sampler2D L,vec2 u,float d){vec2 e=vec2(exp2(d))/vec2(540.,960.)*.6;return(textureLod(L,u+e,d).rgb+textureLod(L,u-e,d).rgb+textureLod(L,u+vec2(e.x,-e.y),d).rgb+textureLod(L,u+vec2(-e.x,e.y),d).rgb)*.25;}`;
const IF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D t,m,L;uniform vec4 v;uniform vec4 s;uniform vec2 sz;uniform int bg;uniform vec3 amb,tin;uniform float kl,sat,con,al,rim,hue,wr,ww;uniform vec4 jan;uniform vec2 ce;uniform float fx;uniform vec3 cir;uniform vec2 bf;
${LZ}
vec3 hr(vec3 c,float a){const vec3 k=vec3(.57735);float x=cos(a);return c*x+cross(k,c)*sin(a)+k*dot(k,c)*(1.-x);}
float rr(vec2 q,vec2 b,float k){vec2 d=abs(q)-b+k;return length(max(d,0.))+min(max(d.x,d.y),0.)-k;}
void main(){vec2 p=vec2(l.x*1080.,(1.-l.y)*1920.);vec2 q=p-s.xy;q.x*=fx;float c=cos(v.w),n=sin(v.w);q=vec2(c*q.x+n*q.y,-n*q.x+c*q.y)/v.z;vec2 S=v.xy+q,u=S/sz;
 vec2 um=1.-abs(fract(u*.5)*2.-1.);vec3 k=pow(texture(t,um).rgb,vec3(2.2));float ins=step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);
 float a=1.;vec2 e=1.6/sz/min(v.z,1.);float M=texture(m,um).r;if(bg==0){a=smoothstep(.04,.96,M)*ins;if(bf.x>0.)a*=smoothstep(0.,bf.x,S.x)*smoothstep(0.,bf.x,sz.x-S.x)*smoothstep(0.,bf.x,S.y)*smoothstep(0.,bf.y,sz.y-S.y);}
 float g=dot(k,vec3(.25,.6,.15));k=max(mix(vec3(g),k,sat),0.);k=k*mix(1.,smoothstep(0.,.35,g)*1.5,con);
 if(hue!=0.||ww>0.){float d=length((p-ce)*vec2(1.,1.))+(g-.2)*220.;float w=1.-smoothstep(wr-90.,wr+90.,d);k=max(hr(k,hue*w),0.);k*=1.+ww*exp(-pow((d-wr)/70.,2.));}
 vec4 Q=texture(L,l);float f=Q.x;vec2 dL=Q.yz;
 // relevo da propria foto virado para a luz
 float gx=fx*dot(texture(t,um+vec2(e.x*2.,0.)).rgb-texture(t,um-vec2(e.x*2.,0.)).rgb,vec3(.33)),gy=dot(texture(t,um+vec2(0.,e.y*2.)).rgb-texture(t,um-vec2(0.,e.y*2.)).rgb,vec3(.33));
 float rel=1.-dot(vec2(gx,gy),dL)*2.6;vec3 luz=vec3(.62,.36,1.)*1.0+vec3(.25);
 vec3 r=k*amb*tin+k*f*kl*luz*max(rel,.25);
 if(bg==0&&rim>0.){vec2 z=26./sz/v.z*.9;float mb=(texture(m,um+z*dL).r+texture(m,um+z*dL*.5).r+texture(m,um+z*dL*1.5).r)/3.;float ed=clamp(M-mb,0.,1.);r+=(k*.8+.05*g+.03)*ed*rim*(f*2.4+.15)*mix(vec3(1.),luz,.6)*3.;}
 if(jan.z>0.){float d=rr(p-jan.xy,jan.zw,18.);a*=1.-smoothstep(-1.,1.,d);}
 if(cir.z>0.){float d=length(p-cir.xy)+(g-.25)*260.;a*=1.-smoothstep(cir.z-60.,cir.z+60.,d);}else if(cir.z<0.){float d=length((p-cir.xy)*vec2(1.25,.9))+(g-.25)*330.;a*=smoothstep(-cir.z-50.,-cir.z+50.,d);r+=k*3.*exp(-pow((d+cir.z-70.)/60.,2.))*vec3(.7,.45,1.);}
 a*=al;o=vec4(r*a,a);}`;
const CV=`#version 300 es
in vec4 a;in vec2 b;out vec2 k;out float f;void main(){k=b;f=a.w;gl_Position=vec4(a.x/540.-1.,1.-a.y/960.,0.,1.);}`;
const CF=`#version 300 es
precision highp float;in vec2 k;in float f;out vec4 o;void main(){float x=k.x;float g=exp(-x*x*5.)*(1.-smoothstep(.8,1.,abs(x)))*k.y;o=f>0.?vec4(g,0.,0.,1.):vec4(0.,g,0.,1.);}`;
const GF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D L,Hh;uniform float fr,k;
${LZ}
void main(){vec2 c=(l-.5)*.006;float i=dot(textureLod(L,l,0.).rg,vec2(fr,1.-fr)),r=dot(textureLod(L,l-c,0.).rg,vec2(fr,1.-fr)),b=dot(textureLod(L,l+c,0.).rg,vec2(fr,1.-fr));
 vec2 w=vec2(fr,1.-fr);float h=dot(texture(Hh,l).rg,w);
 vec3 v=vec3(.40,.13,1.);vec3 x=v*(i*1.1+h*1.25)+vec3(r,i,b)*vec3(r,i,b)*2.2;o=vec4(x*k,0.);}`;
const LQ=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D L;uniform int m;
${LZ}
void main(){if(m==1){o=vec4(lz(L,l,2.).rg*.5+lz(L,l,3.5).rg*.55+lz(L,l,5.).rg*.6,0.,1.);return;}vec3 L4=lz(L,l,4.),L6=lz(L,l,6.);float f=L4.r*.8+L6.r*2.2+L4.g*.35+L6.g*1.5;float dx=.03;vec2 a=textureLod(L,l+vec2(dx,0.),5.).rg,b=textureLod(L,l-vec2(dx,0.),5.).rg,c=textureLod(L,l+vec2(0.,dx),5.).rg,d=textureLod(L,l-vec2(0.,dx),5.).rg;vec2 dL=vec2(a.r+a.g-b.r-b.g,-(c.r+c.g-d.r-d.g));dL/=length(dL)+.02;o=vec4(f,dL,1.);}`;
const MF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D A,B;uniform float x;void main(){vec3 a=texture(A,l).rgb,b=texture(B,l).rgb;float g=pow(clamp(dot(a,vec3(.3,.6,.1)),0.,1.),.45);float w=smoothstep(g-.22,g+.22,x*1.44-.22);o=vec4(mix(a,b,w),1.);}`;
const AF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D A;uniform float w;void main(){o=vec4(min(texture(A,l).rgb,6.)*w,1.);}`;
const OF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D A;uniform float sd,cl;float h(vec2 p){p=fract(p*vec2(123.34,456.21)+sd);p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 b(float d){vec2 e=exp2(d)/vec2(1080.,1920.)*.6;return(textureLod(A,l+e,d).rgb+textureLod(A,l-e,d).rgb+textureLod(A,l+vec2(e.x,-e.y),d).rgb+textureLod(A,l+vec2(-e.x,e.y),d).rgb)*.25;}
void main(){vec3 c=texture(A,l).rgb;c+=max(b(3.)-.55,0.)*.16+max(b(5.)-.4,0.)*.2;c+=cl;c*=1.12;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14)*1.0;c=pow(clamp(c,0.,1.),vec3(1./2.2));vec2 q=l-.5;c*=1.-.42*dot(q,q);c+=(h(gl_FragCoord.xy)-.5)*.022;o=vec4(c,1.);}`;
const sh=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);gl.attachShader(p,x)}gl.bindAttribLocation(p,0,'a');gl.bindAttribLocation(p,1,'b');gl.linkProgram(p);const u={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const n=gl.getActiveUniform(p,i).name;u[n]=gl.getUniformLocation(p,n)}p.u=u;return p};
const PI_=sh(QV,IF),PC=sh(CV,CF),PG=sh(QV,GF),PM=sh(QV,MF),PA=sh(QV,AF),PO=sh(QV,OF),PQ=sh(QV,LQ);
const vq=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vq);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),gl.STATIC_DRAW);const vb=gl.createBuffer();
const alvo=(w,h,mip)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,mip?9:1,gl.RGBA16F,w,h);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f,W:w,H:h}};
const LU=alvo(540,960,1),LI=alvo(135,240),HA=alvo(270,480),RA=alvo(W,H),RB=alvo(W,H),AC=alvo(W,H,1);
const vai=(t,limpa)=>{gl.bindFramebuffer(gl.FRAMEBUFFER,t?t.f:null);gl.viewport(0,0,t?t.W:W,t?t.H:H);if(limpa){gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT)}};
const lig=(n,t)=>{gl.activeTexture(gl.TEXTURE0+n);gl.bindTexture(gl.TEXTURE_2D,t)};
const tela=()=>{gl.bindBuffer(gl.ARRAY_BUFFER,vq);gl.enableVertexAttribArray(0);gl.disableVertexAttribArray(1);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)};
const T=new Map();async function tex(u){if(T.has(u)){const x=T.get(u);x.z=++T.n;return x}const i=new Image();i.src=u;await i.decode();const t=gl.createTexture();lig(0,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,i);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);const x={t,w:i.width,h:i.height,z:++T.n};T.set(u,x);if(T.size>26){let m=null;for(const[k,v]of T)if(!m||v.z<m[1].z)m=[k,v];gl.deleteTexture(m[1].t);T.delete(m[0])}return x}T.n=0;
const z3=n=>String(n).padStart(3,'0');const NQ={coruja:85,tartaruga:100,camaleao:50,pavao:50};
async function ft(n){return{t:await tex(`cl/f/${n}.jpg`),m:await tex(`cl/f/m_${n}.jpg`)}}async function pl(n){return{t:await tex(`cl/${n}/placa.jpg`),m:await tex(`cl/${n}/m000.jpg`)}}
async function qd(n,k){k=Math.max(0,Math.min(NQ[n]-1,Math.round(k)));return{t:await tex(`cl/${n}/${z3(k)}.jpg`),m:await tex(`cl/${n}/m${z3(k)}.jpg`)}}
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mx=(a,b,t)=>a+(b-a)*t,E={io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,o:x=>1-Math.pow(1-x,3),i:x=>x*x*x,ox:x=>x>=1?1:1-Math.pow(2,-10*x),i4:x=>x*x*x*x,s:x=>x*x*(3-2*x),b:x=>1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2)},R=(t,a,b,e='io')=>E[e](cl((t-a)/(b-a)));
// desenha camada
function img(f,o){gl.useProgram(PI_);const u=PI_.u,d=Object.assign({cx:960,cy:1080,z:.9,g:0,sx:540,sy:960,bg:0,amb:[1,1,1],tin:[1,1,1],kl:1,sat:1.1,con:0,al:1,rim:1,hue:0,wr:0,ww:0,jan:[0,0,0,0],ce:[540,960],fx:1,cir:[0,0,0],bf:[0,1]},o);if(d.al<.003)return;
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);lig(2,LI.t);lig(1,f.m.t);lig(0,f.t.t);gl.uniform1i(u.t,0);gl.uniform1i(u.m,1);gl.uniform1i(u.L,2);gl.uniform4f(u.v,d.cx,d.cy,d.z,d.g);gl.uniform4f(u.s,d.sx,d.sy,0,0);gl.uniform2f(u.sz,f.t.w,f.t.h);gl.uniform1i(u.bg,d.bg);const v3=x=>typeof x=='number'?[x,x,x]:x;gl.uniform3fv(u.amb,v3(d.amb));gl.uniform3fv(u.tin,v3(d.tin));for(const k of['kl','sat','con','al','rim','hue','wr','ww'])gl.uniform1f(u[k],d[k]);gl.uniform4fv(u.jan,d.jan);gl.uniform2fv(u.ce,d.ce);gl.uniform1f(u.fx,d.fx);gl.uniform3fv(u.cir,d.cir);gl.uniform2fv(u.bf,d.bf);if(!d.bg){const c=Math.cos(d.g),n=Math.sin(d.g);let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const[X,Y]of[[0,0],[f.t.w,0],[0,f.t.h],[f.t.w,f.t.h]]){const a=(X-d.cx)*d.z,b=(Y-d.cy)*d.z,x=d.sx+(c*a-n*b)*d.fx,y=d.sy+n*a+c*b;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}x0=Math.max(0,Math.floor(x0));x1=Math.min(1080,Math.ceil(x1));y0=Math.max(0,Math.floor(y0));y1=Math.min(1920,Math.ceil(y1));if(x1<=x0||y1<=y0)return;gl.enable(gl.SCISSOR_TEST);gl.scissor(x0,1920-y1,x1-x0,y1-y0)}
 if(d.jan[2]>0){gl.enable(gl.SCISSOR_TEST);gl.scissor(Math.floor(d.jan[0]-d.jan[2]-2),Math.floor(1920-d.jan[1]-d.jan[3]-2),Math.ceil(d.jan[2]*2+4),Math.ceil(d.jan[3]*2+4))}tela();gl.disable(gl.SCISSOR_TEST)}
// fita: lista de fios, cada fio = pontos [x,y,z,brilho,largura]
var luz=function(F){vai(LU,1);gl.useProgram(PC);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1);
 for(const p of F){const v=[];const n=p.length;for(let i=0;i<n;i++){const A=p[Math.max(0,i-1)],B=p[Math.min(n-1,i+1)],C=p[i];let dx=B[0]-A[0],dy=B[1]-A[1],k=Math.hypot(dx,dy)||1;dx*=C[4]/2/k;dy*=C[4]/2/k;for(const s of[1,-1])v.push(C[0]-dy*s,C[1]+dx*s,0,C[2]>=0?1:-1,s,C[3])}gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STREAM_DRAW);gl.vertexAttribPointer(0,4,gl.FLOAT,false,24,0);gl.vertexAttribPointer(1,2,gl.FLOAT,false,24,16);gl.drawArrays(gl.TRIANGLE_STRIP,0,n*2)}
 lig(0,LU.t);gl.generateMipmap(gl.TEXTURE_2D);gl.disable(gl.BLEND);gl.useProgram(PQ);gl.uniform1i(PQ.u.L,0);vai(LI);lig(0,LU.t);gl.uniform1i(PQ.u.m,0);tela();vai(HA);gl.uniform1i(PQ.u.m,1);tela()}
function brilho(fr,k=1){gl.useProgram(PG);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);lig(1,HA.t);lig(0,LU.t);gl.uniform1i(PG.u.L,0);gl.uniform1i(PG.u.Hh,1);gl.uniform1f(PG.u.fr,fr);gl.uniform1f(PG.u.k,k);tela()}
function mistura(x){vai(RM);gl.disable(gl.BLEND);gl.useProgram(PM);lig(0,RA.t);lig(1,RB.t);gl.uniform1i(PM.u.A,0);gl.uniform1i(PM.u.B,1);gl.uniform1f(PM.u.x,x);tela()}const RM=alvo(W,H);
function soma(t,i,n){vai(AC,!i);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.useProgram(PA);lig(0,t.t);gl.uniform1i(PA.u.A,0);gl.uniform1f(PA.u.w,1/n);tela()}
function fim(sd,clr=0){lig(0,AC.t);gl.generateMipmap(gl.TEXTURE_2D);vai(null);gl.disable(gl.BLEND);gl.useProgram(PO);gl.uniform1i(PO.u.A,0);gl.uniform1f(PO.u.sd,sd);gl.uniform1f(PO.u.cl,clr);tela()}
// caminho em volta do bicho: fios finos com cabeca clara e cauda
function fita(fn,s0,s1,o={}){const F=[],N=o.n??7,M=o.m??90;for(let j=0;j<N;j++){const p=[],w=(j-(N-1)/2)/N;for(let i=0;i<=M;i++){const k=i/M,s=mx(s0,s1,k),q=fn(s,w*(o.ab??1)*(1.2-k*.7),j);const b=Math.pow(k,1.3)*(1-Math.pow(k,60))*(j==(N>>1)?1:.3+.3*Math.abs(Math.sin(j*7.3)))*(o.br??1);p.push([q[0],q[1],q[2],b*(.75+.25*Math.sin(s*31+j*2)),(o.w??13)*(j==(N>>1)?1:.45)*(.5+.5*k)*Math.sqrt(1-Math.pow(k,24)+1e-4)*(1+q[2]*.35)])}F.push(p)}return F}

const ale=i=>{const x=Math.sin(i*127.1+3.7)*43758.5453;return x-Math.floor(x)};
function faiscas(fn,sh,t,o={}){const F=[],tx=o.tx??70,vi=o.vi??.9;for(let i=Math.max(0,Math.floor((t-vi)*tx));i<t*tx;i++){const t0=i/tx,a=t-t0;if(a<0||t0<0)continue;const q=fn(sh(t0),(ale(i)-.5)*.8,0),an=ale(i+.3)*6.283,v=60+ale(i+.7)*(o.v??420),k=1-Math.exp(-a*3);const x=q[0]+Math.cos(an)*v*k/3*1.6,y=q[1]+Math.sin(an)*v*k/3*1.6+160*a*a,b=Math.pow(1-a/vi,2)*(.4+ale(i+.9))*(o.br??1.3),w=3+ale(i+.5)*5;const dx=Math.cos(an)*3+.5,dy=Math.sin(an)*3+.5;F.push([[x-dx,y-dy,q[2],b,w],[x+dx,y+dy,q[2],b,w]])}return F}
const LFz=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D t;uniform vec4 r;uniform float a,x;void main(){vec2 p=vec2(l.x*1080.,(1.-l.y)*1920.);vec2 u=(p-r.xy)/r.zw+.5;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)discard;vec4 k=texture(t,u);float g=smoothstep(x*1.3-.3,x*1.3,1.-u.x*.6-u.y*.4);float A=k.a*a*(1.-g);k.rgb=pow(k.rgb,vec3(2.2));o=vec4(k.rgb*A*1.25+k.a*a*exp(-pow((1.-u.x*.6-u.y*.4-x*1.3+.15)*9.,2.))*vec3(.8,.55,1.)*2.*(1.-step(1.29,x*1.3)),A);}`;const PZ=sh(QV,LFz);
async function marca(u,x,y,w,a,rev){const t=await tex(u);gl.useProgram(PZ);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);lig(0,t.t);gl.uniform1i(PZ.u.t,0);gl.uniform4f(PZ.u.r,x,y,w,w*t.h/t.w);gl.uniform1f(PZ.u.a,a);gl.uniform1f(PZ.u.x,rev);tela()}
