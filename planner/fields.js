// Gera o PDF e extrai a posição (em pt, relativa a cada página A4) de cada campo preenchível.
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
 const [html,pdf,json]=process.argv.slice(2);
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:794,height:1123}});
 await p.goto('file://'+html,{waitUntil:'load'}); await p.emulateMedia({media:'print'}); await p.evaluate(()=>document.fonts.ready);
 const out=await p.evaluate(()=>{
  const K=72/96, res=[];
  const pages=[...document.querySelectorAll('section.page')];
  pages.forEach((pg,pi)=>{
   const P=pg.getBoundingClientRect();
   const add=(el,type,opt={})=>{const r=el.getBoundingClientRect(); let x0=r.left-P.left,y0=r.top-P.top,x1=r.right-P.left,y1=r.bottom-P.top;
     if(opt.top!=null) y0=opt.top-P.top; if(opt.left!=null) x0=opt.left-P.left;
     if(x1-x0<6||y1-y0<6) return; res.push({p:pi,t:type,r:[x0*K,y0*K,x1*K,y1*K],fs:opt.fs||0});};
   const q=s=>[...pg.querySelectorAll(s)];
   q('.chk,.cells div,.prg').forEach(e=>add(e,'chk'));
   q('.ht td').forEach(e=>add(e,e.classList.contains('h')?'txt':'chk',{fs:8.5}));
   q('table:not(.ht) td').forEach(e=>{const t=e.textContent.trim(); if(e.querySelector('.chk')) return;
     if(t==='') add(e,'txt',{fs:12}); else if(t==='R$'){const rg=document.createRange(); rg.selectNodeContents(e); const tr=rg.getBoundingClientRect(); add(e,'txt',{left:tr.right+4,fs:10});}});
   q('.u').forEach(e=>{const r=e.getBoundingClientRect(); add(e,'txt',{top:r.bottom-15,fs:11});});
   q('.ln').forEach(e=>{const r=e.getBoundingClientRect(); add(e,'txt',{top:r.bottom-22,fs:12});});
   q('.lns').forEach(e=>add(e,'ml',{fs:12}));
   q('.cal div:not(.hd)').forEach(e=>add(e,'ml',{fs:7.5}));
   q('.box').forEach(e=>{ // caixa só com título: o resto vira área de texto
     const kids=[...e.children].filter(c=>!c.classList.contains('lbl')&&!c.classList.contains('sub'));
     const txt=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).length;
     if(kids.length||txt) return;
     const last=[...e.children].pop(); const lr=last?last.getBoundingClientRect():null;
     add(e,'ml',{top:lr?lr.bottom+2:null,fs:12});});
  });
  return res;});
 fs.writeFileSync(json,JSON.stringify(out));
 await p.pdf({path:pdf,format:'A4',printBackground:true,preferCSSPageSize:true});
 await b.close();})();
