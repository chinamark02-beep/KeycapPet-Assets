const {chromium}=require(require.resolve('playwright-core',{paths:[__dirname,require('path').join(require('os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]}))
const {pathToFileURL}=require('node:url'),path=require('path'),assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true})
 try{
 const page=await browser.newPage({offline:true,viewport:{width:1390,height:874}})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('requestfailed',q=>errors.push(q.url()))
 await page.goto(pathToFileURL(path.resolve('outputs/EVO75-Hose/Gallery.html')).href)
 await page.selectOption('select','1')
 const verify=()=>page.evaluate(()=>Promise.all(Array.from(document.querySelectorAll('img:not([hidden])'),img=>img.decode().then(()=>img.naturalWidth))))
 const main=page.locator('main')
 const rect=await main.boundingBox()
 await page.mouse.move(rect.x+rect.width/2,rect.y+90)
 await page.mouse.down();await page.mouse.move(rect.x+rect.width*.35,rect.y+85);await page.mouse.up()
 assert.equal(await page.inputValue('input'),'35')
 await page.screenshot({path:'work/ice-hose/viewer/gallery.png'})
 for(let i=0;i<Number(process.argv[2]||6);i++){
  await page.locator('nav button').nth(i).click()
  for(const btn of await page.locator('section button').all()){
   await btn.click()
   assert.deepEqual(await verify(),[2240,2240])
  }
 }
 await page.selectOption('select','')
 assert.deepEqual(await verify(),[2240])
 await page.setViewportSize({width:390,height:795})
 await page.selectOption('select','0')
 assert(await page.evaluate(()=>document.body.scrollWidth<=innerWidth))
 await page.screenshot({path:'work/ice-hose/viewer/phone.png'})
 assert.deepEqual(errors,[])
 console.log('Gallery PASS',process.argv[2]||6)
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
