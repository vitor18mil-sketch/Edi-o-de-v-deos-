// tempo do filme em segundos (musica: gravacao - 3,74 s)
const PI2=Math.PI*2,KB=.48667,K0=16.724,zx=(a,b,k)=>a*Math.pow(b/a,k),pul=(s,n,d=.18)=>s<n?0:Math.exp(-(s-n)/d);
const giro=o=>(s,w)=>{const a=s*PI2,r=1+w*(o.esp??.12),z=Math.sin(a);return[(o.x??540)+Math.cos(a)*o.rx*r*(1+z*.12),(o.y??960)+z*o.ry*r+Math.cos(a)*o.rx*(o.inc??0)+w*(o.alt??90),z]};
const TI=[8.81,12.48,16.724,16.724+4*KB,16.724+8*KB,22.5,24.48];
// 1. coruja: vira a cabeca, abre em leque, mergulha nas penas
async function coruja(s,fin){const D=TI[1]-TI[0];const k=mx(0,44,E.s(cl((s-.15)/1.65)))+Math.max(0,s-1.8)*20;const f=await qd('coruja',k),P=await pl('coruja');
 const e=R(s,D-.62,D+.1,'i'),z=zx(mx(.60,.67,cl(s/3)),4.4,e),g=e*.6+Math.sin(s*1.3)*.008,m=E.io(cl(e*2.4));const cx=mx(960,1180,m),cy=mx(1130,1600,m),sy=Math.max(mx(1922-1030*z,960,E.io(cl(e*1.9))),1922+cl(e*6)*230-(2160-cy)*z);
 const lq=R(s,1.62,2.15,'ox')*(1-R(s,2.72,3.06,'io')),G=giro({y:1230,rx:640,ry:220,inc:-.24,alt:130}),sh=t=>-.2+t*.62;
 const an=s<.75&&s>-.13?[0,1,2,3,4].map(j=>{const p=[],u=E.o(cl(s/.75)),w=(j-2)*(4+u*46),b=Math.pow(1-Math.max(0,s)/.75,1.6)*R(s,-.13,0,'i')*(j==2?2.4:1);for(let i=0;i<=120;i++){const a=i/120*PI2,r=1+u*1.15;p.push([540+Math.cos(a)*(470*r+w),1279+Math.sin(a)*(261*r+w*.6),.15+Math.sin(a),b,(j==2?9:5)*(1+u*.6)])}return p}):[];
 luz([...an,...fita(G,sh(s)-.95,sh(s),{br:1.7*cl(s*5)*(1-e)}),...faiscas(G,sh,s,{br:1.5*(1-e)}),...(lq>.01?fita((q,w)=>{const a=-Math.PI*(.02+.96*q),r=(980+w*70)*(.55+.45*lq);return[540+Math.cos(a)*r*.6,1480+Math.sin(a)*r,-.5]},0,cl((s-1.62)/.5),{n:4,w:11,br:1.1*lq}):[])]);
 const fl=pul(s,0,.25)*1.0+pul(s,1.62,.2)*.9+pul(s,2.95,.15)*.4;
 img(P,{bg:1,cx:960,cy:mx(1000,900,cl(s/3)),z:1.05*Math.pow(z/.6,.35),g:g*.4,amb:1.5+fl*1.2,sat:1.5,tin:[.7,1.15,.85],kl:.8});
 if(lq>.003)for(const[kf,X,Y,q,a]of[[17,560,300,.80,0],[6,250,500,.80,-.10],[30,835,500,.80,.10],[10,120,800,.84,-.16],[36,955,800,.84,.16]]){const F=await qd('coruja',kf),L=lq,h0=[540+(705-960)*z,sy+(620-1130)*z];img(F,{cx:705,cy:620,z:z*mx(1,q,L),g:a*L,sx:mx(h0[0],X,L),sy:mx(h0[1],Y,L),amb:mx(.75,.5,L)+fl*.5,kl:1.3,rim:2.2,bf:[60,500]})}
 brilho(0,1);img(f,{cx,cy,z,g,sy,amb:mx(.16,.95,Math.max(R(s,.9,1.8,'s')*.75,R(s,1.6,1.7),e))+fl*.5,kl:1.25,rim:1.8});brilho(1,1.05)}
// 2. tartaruga: passa por faixas de outros mundos
const cab=k=>{const T=[[0,800,1040],[16,860,1000],[32,948,940],[48,792,1160],[54,750,1240],[64,570,1260],[74,440,1160],[84,336,1000],[99,250,1000]];for(let i=1;i<T.length;i++)if(k<=T[i][0]){const t=(k-T[i-1][0])/(T[i][0]-T[i-1][0]);return[mx(T[i-1][1],T[i][1],E.s(t)),mx(T[i-1][2],T[i][2],E.s(t))]}return[250,1000]};
async function tartaruga(s,fin){const D=TI[2]-TI[1];const k=2+s*18.5,f=await qd('tartaruga',k),h=cab(k),h2=[mx(...[0,1].map(i=>cab(k-6+i*12)[0]),.5),1100];
 const e=1-R(s,-.12,.85,'o'),x=R(s,D-.6,D+.1,'i'),z=zx(zx(.9,4.4,e*e),4.6,x),g=-e*.5+x*.6+Math.sin(s)*.012,m=E.io(cl(x*2.4)),n=E.io(cl(e*1.6));
 const cx=mx(mx(h2[0]+300,860,n),h[0]+330,m),cy=mx(mx(1090,600,n),h[1]+10,m);
 const G=giro({y:880,rx:660,ry:310,inc:.3,alt:140}),sh=t=>.05+t*.5;luz([...fita(G,sh(s)-.95,sh(s),{br:1.7*(1-x)*(1-e)}),...faiscas(G,sh,s,{br:1.3*(1-x)*(1-e)})]);
 const fl=pul(s,.0,.2)*.5+pul(s,1.3,.2)*.3+pul(s,2.0,.2)*.45+pul(s,3.05,.2)*.4;
 const pr=.3*(1-cl(e*4))*(1-cl(x*4));img(f,{bg:1,cx:mx(cx,1000,pr),cy:mx(cy,1100,pr),z:z*1.03,g,amb:.52+fl*.3,tin:[.35,1.05,1.12],sat:1.35,kl:.7});
 // faixas
 const FX=[['f','arara',2050,1250,1.25],['c','camaleao',620,1200,1.05],['f','zebra',716,950,1.25],['f','leao',1050,1000,1.0],['c','pavao',420,1000,1.3]];
 for(let i=0;i<5;i++){const a=R(s,2.0+i*.075,2.42+i*.075,'ox')*(1-0),b=R(s,3.05+i*.06,3.4+i*.06,'i');if(a<=0||b>=1)continue;const q=FX[i],F=q[0]=='f'?await ft(q[1]):await qd(q[1],20);const X=108+i*216,dir=i%2?1:-1,Y=960+dir*1960*(1-a)-dir*1960*b;img(F,{bg:1,cx:q[2],cy:q[3]+s*40*dir,z:q[4],sx:X,sy:Y,amb:.62+fl*.5,sat:1.25,kl:1,jan:[X,Y,105,975]})}
 brilho(0,1);img(f,{cx,cy,z:z*1.07,g,amb:1.05+fl*.5,kl:1,rim:1.7,sat:1.15});brilho(1,1.05)}
// 3. camaleao: cada batida muda a cor da pele
async function camaleao(s,fin){const D=4*KB,f=await qd('camaleao',mx(4,46,cl(s/D)));const e=1-R(s,-.12,.5,'o'),x=R(s,D-.42,D+.1,'i'),z=zx(zx(.9,4.6,e*e),4.8,x),g=-e*.6+x*.6,m=E.io(cl(x*2.4)),n=E.io(cl(e*1.6));
 let bz=1;for(let i=0;i<4;i++)bz+=.05*pul(s,i*KB,.12);const Z=z*bz;const cx=mx(mx(1246,492,n),380,m),cy=mx(mx(1090,1148,n),1082,m),ce=[540+(1246-cx)*Z,960+(1082-cy)*Z];
 luz([...fita(giro({x:ce[0],y:ce[1],rx:430*Z/.9,ry:430*Z/.9,alt:20,esp:.22}),s*1.9-1,s*1.9-.1,{br:1.4*(1-x)*(1-e),n:9}),...[1,2,3].filter(i=>s>i*KB&&s<i*KB+.45).map(i=>{const a=(s-i*KB)/.45,p=[];for(let j=0;j<=80;j++){const t=j/80*PI2;p.push([ce[0]+Math.cos(t)*E.o(a)*1500,ce[1]+Math.sin(t)*E.o(a)*1500,1,1.1*(1-a),20*(1-a)+3])}return p})]);
 const H=[0,-.62,1.75,-1.35];let i=Math.min(3,Math.floor(s/KB+1e-6));if(i<0)i=0;const ant=i?H[i-1]:0,wr=i?E.o(cl((s-i*KB)/.45))*1650:0;
 const b0={bg:1,cx,cy,z:Z,g,amb:.92,sat:1.35,kl:.9};img(f,{...b0,hue:ant,wr:99999});if(i)img(f,{...b0,hue:H[i],wr:99999,cir:[...ce,wr]});
 brilho(0,.7);brilho(1,1)}
// 4. pavao: dois, quatro, um
async function pavao(s,fin){const D=4*KB,f=await qd('pavao',s*24),P=await pl('pavao');const e=1-R(s,-.12,.5,'o'),x=R(s,D-.30,D+.06,'i');
 const o1=R(s,KB,KB+.28,'ox')*(1-R(s,3*KB,3*KB+.25,'io')),o2=R(s,2*KB,2*KB+.28,'ox')*(1-R(s,3*KB,3*KB+.25,'io'));
 const z0=mx(.92,.66,o1),z=zx(zx(z0,4.6,e*e),3.2,x),g=-e*.5,n=E.io(cl(e*1.6)),m=E.io(cl(x*2));const cx=mx(mx(1190,492,n),1300,m),cy=mx(mx(1000,950,n),1000,m);
 const G=giro({y:1180,rx:610,ry:240,inc:-.34,alt:150}),sh=t=>.1+t*1.05;luz([...fita(G,sh(s)-.95,sh(s),{br:1.7*(1-e)*(1-x)}),...faiscas(G,sh,s,{br:1.4*(1-e)*(1-x)})]);const fl=pul(s,KB)*.5+pul(s,2*KB)*.5+pul(s,3*KB)*.5;
 img(P,{bg:1,cx:960,cy:1000,z:1.0+s*.05,amb:[.07+fl*.05,.12+fl*.1,.42+fl*.3],sat:.6,kl:.7});brilho(0,1);
 const sx=540-o1*-215,b={cx,cy,z,amb:1.05+fl*.5,kl:1,rim:1.8,sat:1.12};
 if(o2>.002)for(const q of[-1,1])img(f,{...b,cx:1190,cy:1000,z:z*.86,fx:-q,bf:[70,900],sx:540-q*mx(215,300,o2),sy:960-420*o2,amb:.5+fl*.4});
 if(o1>.002)img(f,{...b,cx:1190,cy:1000,fx:-1,bf:[70,700],sx:540-215*o1,sy:960+260*o1,g:.02});
 img(f,{...b,g,sx:mx(540,540+215,o1),sy:960+260*o1,bf:[o1>.01?70:0,mx(1,700,o1)]});brilho(1,1.05)}
// 5. rufada: um bicho sai de dentro do outro
const BI={tigre:[1640,850,.74,[.9,.42,.12]],betta:[1950,1050,.62,[1,.08,.05]],arara:[1330,900,.70,[.9,.1,.08]],zebra:[716,1050,.80,[.55,.62,.75]],flamingo:[1900,850,.60,[1,.12,.5]],onca:[1270,700,.86,[.85,.6,.25]],tucano:[1400,950,.62,[.15,.5,1]],leao:[1560,1180,.66,[1,.45,.08]]},OR=['tigre','betta','arara','zebra','flamingo','onca','tucano','leao'];
async function rufada(s,fin){const h=KB/2,G=giro({y:960,rx:560,ry:520,inc:-.2,alt:60}),sh=t=>t*1.5;const i=Math.max(0,Math.min(7,Math.floor(s/h+1e-6))),u=s/h-i;
 luz([...fita(G,sh(s)-.9,sh(s),{br:1.7,n:8}),...faiscas(G,sh,s+.5,{br:1.5,tx:110,v:700})]);const n=OR[i],B=BI[n],F=await ft(n),fl=Math.exp(-Math.max(0,u)*4)*.5;
 img(F,{bg:1,cx:B[0],cy:B[1],z:B[2]*(2.6+u*.25),g:.15+u*.03,amb:B[3].map(v=>v*(.16+fl*.12)),sat:.9,kl:.8});brilho(0,1);
 img(F,{cx:B[0],cy:B[1],z:B[2]*mx(.80,1.06,E.ox(cl(u+.05)))*(1+u*.05),g:mx(i%2?-.14:.14,0,E.ox(cl(u+.05))),amb:.98+fl,kl:1.1,rim:2,sat:1.15,bf:[60,120]});
 if(i>0&&u<.7){const a=OR[i-1],A=BI[a],FA=await ft(a),v=cl(u/.62);const r=-(1+E.i(v)*1500);const o={cx:A[0],cy:A[1],z:A[2]*zx(1.113,2.6,E.i(cl(.25+v*.75))),g:v*.2*(i%2?1:-1),kl:1,cir:[540,960,r]};img(FA,{bg:1,...o,cx:A[0],amb:A[3].map(x=>x*.16),z:A[2]*2.8*zx(1,1.6,v),sat:.9});img(FA,{...o,amb:.98,rim:1.5,sat:1.15,bf:[60,60]})}brilho(1,1.05)}
// 6. silencio (so contornos) e 7. todos juntos
const GR=[// nome,x,y,escala,flip,profundidade,grupo
['betta',735,215,.40,1,4,2],['pavao',215,420,.46,-1,3,1],['arara',880,440,.42,1,3,2],['zebra',545,560,.57,1,2.6,1],['flamingo',265,830,.30,1,2,2],['tucano',885,820,.34,1,2,1],['onca',905,1170,.58,1,1.5,2],['leao',590,1090,.36,1,.9,0],['coruja',165,1270,.42,1,.8,1],['tartaruga',800,1690,.44,-1,.6,1],['tigre',300,1640,.46,1,.5,2]];
async function todos(T,fin){const s=T-TI[5],d=T-TI[6],DR=d>=0,som=0,esc=R(d,3*KB,3*KB+.32,'o');const G=giro({y:1100,rx:mx(520,430,cl(s/2)),ry:360,inc:-.2,alt:70}),sh=t=>t*.42;const G2=giro({y:960,rx:mx(700,60,som),ry:mx(760,60,som),inc:-.15,alt:80*(1-som)});
 const G3=giro({y:mx(960,930,esc),rx:mx(700,560,esc),ry:mx(760,150,esc),inc:-.12*(1-esc)-.05,alt:mx(80,34,esc)});luz(DR?[...fita(G3,d*.9-.98,d*.9,{br:mx(2,1.7,esc),n:9,w:mx(15,10,esc)}),...fita(G3,d*.9-.48,d*.9+.5,{br:1.6*(1-esc),n:5}),...faiscas(G3,t=>t*.9,d,{br:1.9*(1-esc*.5),tx:160,v:mx(1500,500,esc),vi:1.1})]:[...fita(G,sh(s)-.8,sh(s),{br:1.35*cl(s*4+.4),n:6}),...faiscas(G,sh,s,{br:1,tx:40})]);
 const LE=await ft('leao');const q1=pul(s,1.34,.35)*.0,ac=[1,s>1.34?.6+pul(s,1.34,.25)*2.2:0,s>1.76?.6+pul(s,1.76,.25)*2.2:0];const fl=DR?pul(d,0,.3)*1.1+pul(d,KB,.18)*.6+pul(d,2*KB,.18)*.6:0;
 img(LE,{bg:1,cx:1000,cy:900,z:1.5+s*.05,amb:DR?[.12*(1-som)+fl*.1,.05*(1-som)+fl*.05,.2*(1-som)+fl*.16]:.02,sat:.5,kl:DR?.6*(1-som):.25});brilho(0,1);
 for(const[n,x,y,e,fx,p,qd_]of GR){const F=n in BI?await ft(n):await qd(n,n=='coruja'?50:n=='tartaruga'?40+s*6:n=='pavao'?20+s*8:20);const C=BI[n]??{pavao:[1150,800],coruja:[800,900],tartaruga:[1000,1050]}[n];
  const a0=DR?1:qd_?0:1;if(!DR&&(n=='zebra'||n=='betta'||qd_&&ac[qd_]<.01))continue;const at=p*.035,ex=DR?E.ox(cl((d+.10-at*.3)/.55)):0;
  let X=mx(540+(x-540)*.86,x,ex),Y=mx(1000+(y-1000)*.86,y,ex),z=e*mx(.86,1,ex)*(1+(DR?d:0)*.05/Math.sqrt(p));if(n=='leao'){const w=DR?1:0;X=mx(540,x,ex);Y=mx(1010,y,ex);z=mx(.62+s*.025,e*(1+Math.max(0,d)*.05),w?ex:0)}
  if(DR){const pu=(b,w)=>{const u=(d-b*KB)/w;return u<0||u>1?0:Math.sin(Math.PI*Math.pow(u,.45))*(1-esc)};const h=qd_==1?pu(1,.42):qd_==2?pu(2,.42):pu(1,.42)*.6+pu(2,.42)*.6;Y-=h*(n=='leao'?30:58);X+=h*(x<540?-22:x>600?22:0);z*=1+h*.05}
  const v=E.i(cl(som*1.35-p*.05));X=mx(X,540,v);Y=mx(Y,960,v);if(DR){Y+=esc*(y<900?-70:y>1200?70:0);z*=1+esc*.05}
  const amb=DR?mx(1,.72,cl((p-.5)/4))*(1.0+fl)*mx(1,n=='leao'?.05:.085,esc):(n=='leao'?.17:.085*ac[qd_]);img(F,{cx:C[0],cy:C[1],sx:X,sy:Y,z,fx,g:Math.sin(p*9+T*.7)*.02+v*(p*2-3),amb,kl:DR?mx(1.1,n=='leao'?.8:1.5,esc):(n=='leao'?4.6:3.4*ac[qd_]),rim:DR?2:(n=='tartaruga'?.4:4.5)*(n=='leao'?1:ac[qd_]),sat:1.15,bf:[90,n=='tartaruga'||n=='tigre'?60:420]})}
 if(DR&&d>3*KB){const q=d-3*KB;await marca('logo-com-nome-fundo-escuro.png',540,930,mx(800,850,E.o(cl(q/2.2))),R(q,.02,.14),R(q,.04,.6,'io'));await marca('arroba.png',540,1092,660,R(q,.35,.6)*.92,R(q,.3,.8,'io'))}brilho(1,DR?1.05:1)}
const CENAS=[coruja,tartaruga,camaleao,pavao,rufada],FIM=29;
let ATUAL=RA;const _luz=luz;luz=F=>{_luz(F);vai(ATUAL,1)};
const NS=t=>TI.slice(1,5).some(x=>t>x-.42&&t<x+.4)?7:t>20.6&&t<22.6?6:(t>14.4&&t<16)||(t>10.35&&t<11.95)||(t>17&&t<18.7)?4:t>24.4&&t<25?5:t>25.85&&t<26.4?5:3;
async function quadro(n,sub){const N=sub||NS(n/30);for(let i=0;i<N;i++){const t=(n+(i/N)*.5)/30;let k=0;while(k<5&&t>=TI[k+1]+(k<3?.05:0))k++;const vis=[];
 if(k>=5){ATUAL=RA;await todos(t);soma(RA,i,N);continue}
 const px=k<3?TI[k+1]:null,x=px?cl((t-(px-.09))/.14):0;ATUAL=RA;await CENAS[k](t-TI[k]);if(x>0){ATUAL=RB;await CENAS[k+1](t-TI[k+1]);mistura(x);soma(RM,i,N)}else soma(RA,i,N)}
 fim(n*.137%7);gl.finish()}
