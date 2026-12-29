// motor 2.5D em WebGL2: quadros no espaco, letra, pontos, curvas, borrao de movimento e brilho
export const W=1080,H=1920,D=2600;
export let gl,S=1,TX={};
const VS=`#version 300 es
in vec2 a;uniform vec3 C,U,V;uniform vec3 cp;uniform mat3 cr;uniform float cz;out vec2 l;
void main(){l=a;vec3 p=C+U*(a.x-.5)+V*(a.y-.5)-cp;p=cr*p;p*=cz;float w=(${D}.-p.z)/${D}.;gl_Position=vec4(p.x/540.,-p.y/960.,0.,w);}`;
const FS=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D t0,t1;uniform int m;uniform vec4 c,c2,uv,p,clip;uniform vec2 sz;uniform float r,bw,ad;
float rr(vec2 q,vec2 b,float k){vec2 d=abs(q)-b+k;return length(max(d,0.))+min(max(d.x,d.y),0.)-k;}
void main(){vec2 q=(l-.5)*sz;vec4 k=c;float a=1.;float aa=max(fwidth(q.x)+fwidth(q.y),1e-4)*.6;
if(m==0){vec2 u=mix(uv.xy,uv.zw,l);vec4 t=texture(t0,u);k=t*vec4(mix(c.rgb,c2.rgb,l.y),1.)*c.a;float g=dot(k.rgb,vec3(.3,.59,.11));k.rgb=max(mix(vec3(g),k.rgb,p.x),0.)*p.y;
 if(r>0.){a=1.-smoothstep(-aa,aa,rr(q,sz*.5,r));}}
else if(m==1){float d=rr(q,sz*.5,r);a=1.-smoothstep(-aa,aa,d);if(bw>0.)a*=smoothstep(-aa,aa,d+bw);k=vec4(mix(c.rgb,c2.rgb,l.y)*c.a,c.a);}
else if(m==2){float d=length(q);float R=sz.x*.5*p.x;a=(bw>0.)?1.-smoothstep(bw*.5-aa,bw*.5+aa,abs(d-R)):1.-smoothstep(R-aa,R+aa,d);if(p.y<1.){float an=atan(q.x,-q.y)/6.28318+.5;a*=step(an,p.y);}k=vec4(c.rgb*c.a,c.a);}
else if(m==3){ // tecido: revela pelo caminho e ondula
 vec2 u=l;float s=texture(t1,u).r;float on=smoothstep(.02,.5,s);u.y+=sin(s*19.-p.y*5.2)*.0105*on*p.z;u.x+=cos(s*15.-p.y*4.3)*.006*on*p.z;s=texture(t1,u).r;
 vec4 t=texture(t0,u);float bo=p.x+.012*sin(l.x*70.+l.y*90.)+.008*sin(l.y*210.);float w=1.-smoothstep(bo-.03,bo,s);k=t*w*c.a;k.rgb*=1.+.16*sin(s*24.-p.y*5.2)*on*p.z;}
else if(m==4){float d=length(l-.5)*2.;a=exp(-d*d*5.5)*(1.-smoothstep(.75,1.,d));k=vec4(c.rgb*c.a,c.a);}
else if(m==5){ // roda de cor
 float d=length(q)/(sz.x*.5);float an=atan(q.y,q.x)/6.28318+p.x;vec3 h=clamp(abs(fract(an+vec3(0.,.6667,.3333))*6.-3.)-1.,0.,1.);float e=aa/(sz.x*.5);a=(1.-smoothstep(1.-e,1.+e,d))*smoothstep(p.y-e,p.y+e,d);k=vec4(mix(vec3(1.),h,.82)*c.a,c.a);}
if(clip.w>1.5)a*=1.-smoothstep(-1.5,1.5,length(vec2(l.x*1080.,l.y*1920.)-clip.xy)-clip.z);else if(clip.w>.5){a*=smoothstep(-1.,1.,dot(vec2(l.x*1080.,l.y*1920.),clip.xy)-clip.z);}
k*=a;k.a*=1.-ad;o=k;}`;
const PV=`#version 300 es
in vec4 a;in vec4 b;uniform vec3 cp;uniform mat3 cr;uniform float cz,S;out vec4 k;void main(){k=b;vec3 p=cr*(a.xyz-cp)*cz;float w=(${D}.-p.z)/${D}.;gl_Position=vec4(p.x/540.,-p.y/960.,0.,w);gl_PointSize=clamp(a.w*S*cz/max(w,.05),1.,180.);if(w<.12)gl_PointSize=0.;}`;
const PF=`#version 300 es
precision highp float;in vec4 k;out vec4 o;uniform float ad;void main(){float d=length(gl_PointCoord-.5)*2.;float a=exp(-d*d*3.2)*(1.-smoothstep(.8,1.,d))*k.a;o=vec4(k.rgb*a,a*(1.-ad));}`;
const LF=`#version 300 es
precision highp float;in vec4 k;out vec4 o;void main(){o=vec4(k.rgb*k.a,k.a);}`;
const QV=`#version 300 es
in vec2 a;out vec2 l;void main(){l=a;gl_Position=vec4(a*2.-1.,0.,1.);}`;
const AF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D t;uniform float w;void main(){vec3 c=min(texture(t,l).rgb,1.);o=vec4(c*c*w,1.);}`;
const BF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D t;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float n=0.;for(int i=-9;i<=9;i++){float w=exp(-float(i*i)/28.);vec3 c=texture(t,l+d*float(i)).rgb;if(th>0.)c=max(sqrt(c)-th,0.)/(1.-th);s+=c*w;n+=w;}o=vec4(s/n,1.);}`;
const OF=`#version 300 es
precision highp float;in vec2 l;out vec4 o;uniform sampler2D t,b;uniform float bl,sd,vg;float h(vec2 p){p=fract(p*vec2(123.34,456.21)+sd);p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){vec3 c=sqrt(max(texture(t,l).rgb,0.));vec3 g=texture(b,l).rgb*bl;c=1.-(1.-min(c,1.))*(1.-min(g,1.));vec2 q=l-.5;c*=1.-vg*dot(q,q);c+=(h(gl_FragCoord.xy)-.5)*.018;o=vec4(c,1.);}`;
let vaz,P,PP,PL,PA,PB,PO,vq,pb,U={},acc,b1,b2,cam;
const sh=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);gl.attachShader(p,x)}gl.bindAttribLocation(p,0,'a');gl.bindAttribLocation(p,1,'b');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw gl.getProgramInfoLog(p);
 const u={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const n=gl.getActiveUniform(p,i).name;u[n]=gl.getUniformLocation(p,n)}p.u=u;return p};
export function alvo(w,h,fl){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);fl?gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,w,h,0,gl.RGBA,gl.HALF_FLOAT,null):gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f,w,h,W:w,H:h,rt:1}}
export function sobe(im,lin){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return{t,w:im.width,h:im.height}}
export async function inicia(cv,s,lista){S=s;cv.width=W*s;cv.height=H*s;gl=cv.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,alpha:false});gl.getExtension('EXT_color_buffer_float');gl.getExtension('EXT_color_buffer_half_float');
 P=sh(VS,FS);PP=sh(PV,PF);PL=sh(PV,LF);PA=sh(QV,AF);PB=sh(QV,BF);PO=sh(QV,OF);vq=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vq);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),gl.STATIC_DRAW);pb=gl.createBuffer();
 vaz=alvo(2,2);acc=alvo(W*s,H*s,1);b1=alvo(W/4,H/4,1);b2=alvo(W/4,H/4,1);
 const f=new FontFace('M','url(t/mo.woff2)',{weight:'100 900'});await f.load();document.fonts.add(f);
 await Promise.all(lista.map(async n=>{const i=new Image();i.src='t/'+n;await i.decode();TX[n.split('.')[0]]=sobe(i)}))}
export const mR=(rx=0,ry=0,rz=0)=>{const a=Math.cos(rx),b=Math.sin(rx),c=Math.cos(ry),d=Math.sin(ry),e=Math.cos(rz),f=Math.sin(rz);// Rz*Rx*Ry em colunas
 const Y=[[c,0,-d],[0,1,0],[d,0,c]],X=[[1,0,0],[0,a,b],[0,-b,a]],Z=[[e,f,0],[-f,e,0],[0,0,1]];const M=(A,B)=>B.map(v=>[0,1,2].map(i=>A[0][i]*v[0]+A[1][i]*v[1]+A[2][i]*v[2]));return M(Z,M(X,Y))};
const U3=p=>{gl.uniform3fv(p.u.cp,cam.p);gl.uniformMatrix3fv(p.u.cr,false,cam.r);gl.uniform1f(p.u.cz,cam.z)};
export function camera(o={}){cam={p:[o.x??540,o.y??960,o.zz??0],r:mR(o.rx,o.ry,o.rz).flat(),z:o.zoom??1}}
let curT;
export function passe(t,c){curT=t;gl.bindFramebuffer(gl.FRAMEBUFFER,t.f);gl.viewport(0,0,t.W,t.H);if(c){gl.clearColor(c[0],c[1],c[2],c[3]??1);gl.clear(gl.COLOR_BUFFER_BIT)}camera();gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)}
export const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
const cz=c=>typeof c=='string'?hex(c):c;
// q: desenha um retangulo centrado em x,y,z
export function q(o){const a=o.a??1;if(a<=.002||o.w==0||o.h==0)return;gl.useProgram(P);const u=P.u;gl.bindBuffer(gl.ARRAY_BUFFER,vq);gl.enableVertexAttribArray(0);gl.disableVertexAttribArray(1);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);U3(P);
 let R=mR(o.rx,o.ry,o.rz),w=o.w,h=o.h,x=o.x,y=o.y,z=o.z??0;gl.uniform3f(u.C,x,y,z);gl.uniform3f(u.U,R[0][0]*w,R[0][1]*w,R[0][2]*w);gl.uniform3f(u.V,R[1][0]*h,R[1][1]*h,R[1][2]*h);
 const m=o.m??(o.t?0:1),c=cz(o.c??[1,1,1]),c2=cz(o.c2??o.c??[1,1,1]);gl.uniform1i(u.m,m);gl.uniform4f(u.c,...c,a);gl.uniform4f(u.c2,...c2,1);gl.uniform2f(u.sz,Math.abs(w),Math.abs(h));gl.uniform1f(u.r,o.r??0);gl.uniform1f(u.bw,o.bw??0);gl.uniform1f(u.ad,o.add?1:0);
 const rt=o.t?.rt,uv=o.uv??[0,0,1,1];gl.uniform4f(u.uv,uv[0],rt?1-uv[1]:uv[1],uv[2],rt?1-uv[3]:uv[3]);gl.uniform4f(u.p,...(o.p??[1,1,1,1]));gl.uniform4f(u.clip,...(o.clip??o.circ??[0,0,0]),o.clip?1:o.circ?2:0);
 gl.uniform1i(u.t0,0);gl.uniform1i(u.t1,1);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,(o.t1??vaz).t);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,(o.t??vaz).t);
 gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
function arr(p,v,n,modo){gl.useProgram(p);U3(p);if(p.u.S)gl.uniform1f(p.u.S,curT.W/W);gl.bindBuffer(gl.ARRAY_BUFFER,pb);gl.bufferData(gl.ARRAY_BUFFER,v,gl.STREAM_DRAW);gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(0,4,gl.FLOAT,false,32,0);gl.vertexAttribPointer(1,4,gl.FLOAT,false,32,16);gl.drawArrays(modo,0,n)}
export function pontos(L,add=1){if(!L.length)return;gl.useProgram(PP);gl.uniform1f(PP.u.ad,add);arr(PP,new Float32Array(L.flat()),L.length,gl.POINTS)}
export function curva(p,w,c,a=1,z=0){if(p.length<2)return;c=cz(c);const v=[];for(let i=0;i<p.length;i++){const A=p[Math.max(0,i-1)],B=p[Math.min(p.length-1,i+1)];let dx=B[0]-A[0],dy=B[1]-A[1],n=Math.hypot(dx,dy)||1;dx*=w/2/n;dy*=w/2/n;for(const s of[1,-1])v.push(p[i][0]-dy*s,p[i][1]+dx*s,p[i][2]??z,1,c[0],c[1],c[2],a)}arr(PL,new Float32Array(v),v.length/8,gl.TRIANGLE_STRIP)}
export const seg=(x0,y0,x1,y1,w,c,a=1,z=0)=>curva([[x0,y0],[x1,y1]],w,c,a,z);
const TC={};export function txt(s,px,wt=500,sp=-.03){const k=[s,px,wt,sp].join();if(TC[k])return TC[k];const c=document.createElement('canvas'),g=c.getContext('2d'),F=`${wt} ${px}px M`;g.font=F;g.letterSpacing=px*sp+'px';const w=Math.ceil(g.measureText(s).width+px*.3),h=Math.ceil(px*1.5);c.width=w;c.height=h;g.font=F;g.letterSpacing=px*sp+'px';g.fillStyle='#fff';g.textBaseline='alphabetic';g.fillText(s,px*.15,px*1.1);const t=sobe(c);t.adv=w-px*.3;t.px=px;return TC[k]=t}
// letra solta por letra: devolve posicoes com espacamento correto
export function palavra(s,larg,wt=500,sp=-.045){const c=document.createElement('canvas').getContext('2d');c.font=`${wt} 400px M`;c.letterSpacing=400*sp+'px';const tot=c.measureText(s).width-400*sp,k=larg/tot,px=400*k;return{px,L:[...s].map((l,i)=>({l,x:(c.measureText(s.slice(0,i+1)).width-c.measureText(l).width)*k,w:(c.measureText(l).width-400*sp)*k,t:txt(l,Math.round(px),wt,0)}))}}
export function letra(L,px,x,base,o={}){const s=o.s??1;q({t:L.t,w:L.t.w*s,h:L.t.h*s,x:x+(-px*.15+L.t.w/2)*1,y:base+(-px*1.1+L.t.h/2),...o})}
export function escreve(s,x,y,px,o={}){const t=txt(s,px,o.wt??600,o.sp??-.01),e=o.e??1;const xx=o.al=='c'?x:o.al=='d'?x-(t.adv/2)*e:x+(t.adv/2)*e;q({t,w:t.w*e,h:t.h*e,x:xx,y:y+(-px*1.1+t.h/2+px*.36)*e,...o})}
let nsub=1;const tela=(p,f)=>{gl.useProgram(p);gl.bindBuffer(gl.ARRAY_BUFFER,vq);gl.enableVertexAttribArray(0);gl.disableVertexAttribArray(1);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);f&&f(p.u);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)};
export function soma(t,i,n){gl.bindFramebuffer(gl.FRAMEBUFFER,acc.f);gl.viewport(0,0,acc.W,acc.H);if(!i){gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT)}gl.blendFunc(gl.ONE,gl.ONE);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t.t);tela(PA,u=>{gl.uniform1i(u.t,0);gl.uniform1f(u.w,1/n)})}
export function revela(sd,bl=.5,vg=.35){gl.disable(gl.BLEND);gl.activeTexture(gl.TEXTURE0);const B=(d,s,x,y,th)=>{gl.bindFramebuffer(gl.FRAMEBUFFER,d.f);gl.viewport(0,0,d.W,d.H);gl.bindTexture(gl.TEXTURE_2D,s.t);tela(PB,u=>{gl.uniform1i(u.t,0);gl.uniform2f(u.d,x,y);gl.uniform1f(u.th,th)})};
 B(b1,acc,1.6/270/1,0,.72);B(b2,b1,0,1.6/480,0);B(b1,b2,3.4/270,0,0);B(b2,b1,0,3.4/480,0);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,W*S,H*S);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,b2.t);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,acc.t);tela(PO,u=>{gl.uniform1i(u.t,0);gl.uniform1i(u.b,1);gl.uniform1f(u.bl,bl);gl.uniform1f(u.sd,sd);gl.uniform1f(u.vg,vg)})}
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mx=(a,b,t)=>a+(b-a)*t;
export const E={io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,o:x=>1-Math.pow(1-x,3),i:x=>x*x*x,ox:x=>x>=1?1:1-Math.pow(2,-10*x),ix:x=>x<=0?0:Math.pow(2,10*x-10),b:x=>1+2.4*Math.pow(x-1,3)+1.4*Math.pow(x-1,2),l:x=>x,s:x=>x*x*(3-2*x),q5:x=>x<.5?16*x**5:1-Math.pow(-2*x+2,5)/2};
export const R=(b,a,z,e='io')=>E[e](cl((b-a)/(z-a)));
export const rnd=s=>{let x=s;return()=>(x=(x*16807+7)%2147483647)/2147483647};
