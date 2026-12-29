const {chromium,firefox,webkit}=require('playwright');
const fs=require('fs'),assert=require('assert');
(async()=>{
const engine=process.env.ENGINE||'chromium';
const browser=await ({chromium,firefox,webkit})[engine].launch({executablePath:process.env.EXE||(engine==='chromium'?'/usr/bin/chromium':undefined)});
try{
 console.log(engine,browser.version());
 for(const w of [320,342,390,720,768,801,1024,1440]){
 const p=await browser.newPage({viewport:{width:w,height:900},reducedMotion:'reduce'});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
 await p.goto(process.env.QA_ORIGIN);await p.evaluate(()=>document.fonts.ready);
 const width=await p.evaluate(()=>document.documentElement.scrollWidth);
 console.log(w,width,errors);
 assert.equal(width,w);assert(!errors.length);
 if(w===342||w===1440){
 await p.screenshot({path:'review/'+engine+w+'.png',fullPage:true});
 await p.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
 const a=await p.evaluate(async()=>{const r=await axe.run();return r.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])});console.log('axe',JSON.stringify(a));assert.equal(a.length,0);
 await p.keyboard.press('Tab');assert.equal(await p.evaluate(()=>document.activeElement.id),'cut');
 const report=JSON.parse(fs.readFileSync('site/audit.json','utf8'));
 const outputs=await p.evaluate(()=>Array.from({length:61},(_,n)=>{
   const cut=document.getElementById('cut');cut.value=n;cut.dispatchEvent(new Event('input'));
   return document.getElementById('weight').textContent
 }));
 assert.deepEqual(outputs,Object.values(report.thresholds).map(m=>m.weight.toFixed(2)+'%'));
 console.log('All 61 value thresholds agree with the report');
 await p.keyboard.press('End');assert.equal(await p.textContent('#weight'),'0.00%');
 await p.keyboard.press('Home');assert.equal(await p.textContent('#weight'),'100.00%');
 await p.click('#reset');assert.equal(await p.textContent('#weight'),'47.44%');
 await p.click('figure summary');
 assert.equal(await p.textContent('[data-segment=large]'),'54.09%');
 assert.equal(await p.textContent('[data-segment=small]'),'16.37%');
 await p.click('#late');assert.match(await p.textContent('#result'),/of 20 burns/);
 await p.click('#next');assert.match(await p.textContent('#result'),/^7/);
 await p.click('#miss');assert.match(await p.textContent('#result'),/of 4 burns/);assert.match(await p.textContent('#detail'),/transfer-block price/);
 await p.click('#example');assert.match(await p.textContent('#detail'),/Competing amount/);
 await p.click('#clear');await p.selectOption('#fund','OUSG');assert.match(await p.textContent('#result'),/of 26 burns/);
 assert.match(await p.textContent('#detail'),/Manager event/);
 await p.selectOption('#state','Additional candidate');assert.match(await p.textContent('#result'),/of 7 burns/);
 await p.fill('#query','unknown');assert.match(await p.textContent('#result'),/No matching/);
 await p.click('#clear');await p.click('[href="#case-26701123"]');await p.waitForFunction(()=>document.querySelector('#detail').textContent.includes('26701123'));
 if(w===1440){await p.evaluate(()=>document.body.style.zoom=2);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),w);await p.evaluate(()=>document.body.style.zoom=1)}
 for(const file of ['ustb-memo.pdf','ledger.csv','census.csv','inventory.csv','evidence.zip']){
 let dl=p.waitForEvent('download',{timeout:6000});await p.locator('[href="'+file+'"]').click();let d=await dl;assert(fs.readFileSync(await d.path()).equals(fs.readFileSync('site/'+file)))}
 console.log('threshold, filters, keyboard, empty state, deep link and downloads OK');
 }
 await p.close()
 }
 if(engine==='chromium'){
  const p=await browser.newPage({viewport:{width:390,height:844}});
  const c=await p.context().newCDPSession(p);
  await c.send('Network.enable');await c.send('Network.setCacheDisabled',{cacheDisabled:true});
  await c.send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:200000,uploadThroughput:90000});
  await p.goto(process.env.QA_ORIGIN);await p.evaluate(()=>document.fonts.ready);
  console.log('cold loopback 150ms 200000 B/s',await p.evaluate(()=>({ready:performance.now(),paints:performance.getEntriesByType('paint').map(e=>[e.name,e.startTime])})));
 }
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
