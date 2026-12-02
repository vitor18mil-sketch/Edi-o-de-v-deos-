const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for (const [h,o] of [[process.argv[2],process.argv[3]]]){await p.goto('file://'+h,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:o,format:'A4',printBackground:true,preferCSSPageSize:true});}
await b.close();})();
