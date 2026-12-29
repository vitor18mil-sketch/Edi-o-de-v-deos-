const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});const u='file://'+__dirname+'/';
await p.goto(u+'ed.html?v=1');await p.waitForTimeout(400);await p.screenshot({path:'a_vazio.png'});
await p.goto(u+'ed.html?t=2.1');await p.waitForTimeout(500);for(let i=0;i<12;i++){await p.evaluate(t=>quadro(t),2.12+i*.0016);await p.waitForTimeout(60);await p.screenshot({path:`sb${i}.png`})}
await p.goto(u+'fim.html');await p.waitForTimeout(400);await p.screenshot({path:'a_fim.png'});await b.close()})()
