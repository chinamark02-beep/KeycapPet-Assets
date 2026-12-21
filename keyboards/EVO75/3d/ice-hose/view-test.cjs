const fs=require('fs'),assert=require('node:assert/strict'),path=require('path')
const {chromium}=require(require.resolve('playwright-core',{paths:[__dirname,path.join(require('os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]}))
const {pathToFileURL}=require('node:url')
const start='ice'
const outputs=path.resolve(__dirname,'../../../../../..'),out=path.join(outputs,'../work/ice-hose/viewer')
fs.mkdirSync(out,{recursive:true})
async function test(){
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader']})
 try{
  const page=await browser.newPage({offline:true,viewport:{width:1380,height:816}})
  const errors=[]
  page.on('pageerror',err=>{console.log(err.message.slice(0,180));errors.push(err.message.slice(0,180))})
  page.on('console',msg=>{if(msg.type()==='error'){console.log(msg.text().slice(0,180));errors.push(msg.text().slice(0,180))}})
  page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push('Remote resource')})
  await page.goto(pathToFileURL(path.join(outputs,'EVO75-Hose','Preview.html')).href)
  await page.waitForFunction(which=>window.live?.kit()===which,start,{timeout:55000})
  const results={}
  for(const kit of await page.locator('select option').evaluateAll(a=>a.map(e=>e.value))){
   if(kit!==start)await page.selectOption('select',kit)
   await page.waitForFunction(which=>window.live.kit()===which,kit,{timeout:40000})
   const r=await page.evaluate(()=>{
    const {caps,followers,camera,travel,stroke,root}=window.live
    const world=o=>o.matrixWorld.elements.slice(12,15)
    const d=(x,y)=>Math.hypot(...x.map((z,i)=>z-y[i]))*1000
    const m=camera().matrixWorld.elements
    root.updateMatrixWorld(true)
    let maxError=0,n=0
    for(const [key,c] of caps){
     const slider=followers.get(key).obj
     const start=world(c.obj),stem=world(slider)
     for(const t of [.5,1,0]){
      travel(key,t)
      c.obj.updateMatrixWorld(true);slider.updateMatrixWorld(true)
      maxError=Math.max(maxError,Math.abs(d(world(c.obj),start)-stroke*t),Math.abs(d(world(slider),stem)-stroke*t))
     }
     n++
    }
    return {n,stroke,maxError,azimuth:Math.atan2(m[8],m[10])*180/Math.PI,elevation:Math.asin(m[9])*180/Math.PI,roll:Math.atan2(m[1],m[5])*180/Math.PI}
   })
   console.log(kit,r);results[kit]=r
   assert(r.n===80&&r.maxError<.0001&&r.stroke===3.35)
   assert(Math.abs(r.azimuth+31.78)<.001&&Math.abs(r.elevation-49)<.001&&Math.abs(r.roll-20)<.001)
   await page.screenshot({path:path.join(out,kit+'.png')})
   await page.keyboard.down('a')
   await page.waitForFunction(()=>live.caps.get('KeyA').v>.95)
   await page.keyboard.up('a')
   await page.waitForFunction(()=>live.caps.get('KeyA').v===0)
  }
  await page.click('[data-shot="novelty"]')
  await page.screenshot({path:path.join(out,'novelty.png')})
  await page.click('[data-shot="detail"]')
  const before=await page.evaluate(()=>window.live.camera().matrixWorld.elements)
  await page.selectOption('select',start)
  await page.waitForFunction(which=>live.kit()===which,start)
  assert.deepEqual(before,await page.evaluate(()=>live.camera().matrixWorld.elements))
  await page.screenshot({path:path.join(out,'detail.png')})
  await page.click('[data-shot="bottom"]')
  await page.screenshot({path:path.join(out,'bottom.png')})
  await page.setViewportSize({width:390,height:844})
  await page.click('[data-shot="typing"]')
  assert(await page.evaluate(()=>document.body.scrollWidth<=innerWidth))
  assert.equal(Object.keys(results).length,6);assert.deepEqual(errors,[])
  fs.writeFileSync(path.join(out,'tested.json'),JSON.stringify(results,null,2))
  console.log('PASS')
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e.message.slice(0,360));process.exitCode=1})
