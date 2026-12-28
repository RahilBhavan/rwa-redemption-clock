const {chromium}=require('playwright');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium'});
 try{
  const page=await browser.newPage();
  await page.goto(require('node:url').pathToFileURL(path.resolve(process.argv[2])).href);
  await page.evaluate(()=>document.fonts.ready);
  if(!await page.evaluate(()=>Array.from(document.fonts).every(f=>f.status==='loaded')))throw Error('missing font');
  await page.pdf({path:process.argv[3],tagged:true,outline:true,printBackground:true,preferCSSPageSize:true});
 } finally {await browser.close()}
})();
