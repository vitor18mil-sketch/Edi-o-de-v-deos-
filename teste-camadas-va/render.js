// node render.js still pasta t1,t2   |   node render.js video quadro0 quadro1 saida.mp4
const http=require('http'),fs=require('fs'),path=require('path'),{spawn}=require('child_process'),{chromium}=require('playwright');
const MT={'.js':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png'};
(async()=>{
 const s=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURI(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':MT[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage();let erro=0;p.on('pageerror',e=>{erro=1;console.error('ERRO',e.stack)});p.on('console',m=>m.type()=='error'&&console.error(m.text()));
 await p.goto(`http://127.0.0.1:${s.address().port}/index.html`);await p.waitForFunction('window.pronto',null,{timeout:30000});
 const q=async i=>Buffer.from(await p.evaluate(i=>jpg(i),i),'base64');const a=process.argv.slice(2);
 if(a[0]=='still'){fs.mkdirSync(a[1],{recursive:true});for(const t of a[2].split(','))fs.writeFileSync(`${a[1]}/${t.padStart(5,'0')}.jpg`,await q(Math.round(t*30)))}
 else{const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv420p','-vf','scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',a[3]],{stdio:['pipe','inherit','inherit']});
  for(let i=+a[1];i<+a[2];i++)if(!f.stdin.write(await q(i)))await new Promise(r=>f.stdin.once('drain',r));f.stdin.end();await new Promise(r=>f.on('close',r))}
 await b.close();s.close();process.exit(erro)})().catch(e=>{console.error(e);process.exit(1)});
