const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict'),sharp=require('sharp')
const root=path.resolve(process.argv[2]),work=path.resolve(process.argv[3])
fs.copyFileSync(path.join(__dirname,'gallery.html'),path.join(root,'index.html'))
async function run(){
 const b=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--disable-background-networking']})
 try{
  const p=await b.newPage({offline:true,viewport:{width:1460,height:850},deviceScaleFactor:2})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))})
  await p.goto(pathToFileURL(path.join(root,'index.html')).href)
  const wait=()=>p.evaluate(()=>Promise.all([...document.querySelectorAll('article img')].map(i=>i.decode())))
  for(let n=0;n<8;n++){
   await p.locator('nav button').nth(n).click();await wait()
   await p.locator('article button').nth(1).click()
   await p.locator('#swap-case').click()
   await p.evaluate(()=>document.querySelector('#photo').decode())
   assert.match(await p.locator('#photo').getAttribute('src'),/bird-silver/)
   await p.locator('#swap-keys').click()
   await p.evaluate(()=>document.querySelector('#photo').decode())
   assert.match(await p.locator('#photo').getAttribute('src'),/calkis-silver/)
   await p.keyboard.press('Escape')
  }
  await p.evaluate(()=>view(0));await wait()
  for(const width of [375,720,945,1260,1550]){
   await p.setViewportSize({width,height:820})
   assert.equal(await p.evaluate(()=>document.body.scrollWidth>innerWidth),false)
  }
  await p.setViewportSize({width:1500,height:760})
  await p.evaluate(()=>{document.activeElement.blur();document.body.classList.add('sheet')})
  for(const [n,tag] of [[0,''],[1,'-Left']]){
   await p.evaluate(n=>view(n),n);await wait()
   const file=path.join(root,'Compare'+tag+'.png')
   await p.screenshot({path:file,fullPage:true})
   await sharp(file).resize(1130).png().toFile(path.join(work,'compare'+tag+'.png'))
  }
  assert.deepEqual(errors,[])
  console.log('verified 32 offline photos, 5 responsive sizes, both native comparison sheets')
 }finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
