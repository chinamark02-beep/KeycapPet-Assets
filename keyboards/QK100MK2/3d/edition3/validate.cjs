// Run with Node + Playwright, passing a new evidence directory.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),url=require('url'),assert=require('assert'),crypto=require('crypto')
;(async()=>{
 const file=path.resolve(__dirname,'../../../../../..','QK100Mk2-03.html')
 const dir=path.resolve(process.argv[2]);fs.mkdirSync(dir,{recursive:true})
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:1510,height:996}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,360))})
 p.setDefaultTimeout(40000)
 await p.goto(url.pathToFileURL(file).href)
 await p.waitForFunction(()=>window.study)
 const counts=await p.evaluate(()=>{
  const part=Object.keys(study.parts)
  const count=prefix=>part.filter(x=>x.startsWith(prefix)).length
  return [study.caps.children.length,part.length,count('pixel.'),part.filter(x=>/^level\.\d+$/.test(x)).length,count('control.'),count('grid.pill'),count('touch.surface')]
 })
 assert.deepEqual(counts,[100,138,25,9,2,1,1])
 const nav=async pose=>{await p.locator('#poses [value="'+pose+'"]').click();await p.waitForTimeout(250)}
 const state=()=>p.evaluate(()=>study.state)
 async function point(n,f=.5){
  return await p.evaluate(([name,a])=>{
    const o=study.parts[name],g=o.geometry
    g.computeBoundingBox();const b=g.boundingBox
    const P=b.min.clone().lerp(b.max,.5);P.z=b.max.z;P.x=b.min.x+(b.max.x-b.min.x)*a
    P.project(study.camera)
    const rect=document.querySelector('canvas').getBoundingClientRect()
    return [rect.left+(P.x+1)*rect.width/2,rect.top+(1-P.y)*rect.height/2]
  },[n,f])
 }
 const click=async(name,f)=>p.mouse.click(...await point(name,f))
 const pic=async name=>{await p.waitForTimeout(200);await p.screenshot({path:path.join(dir,name+'.png')})}
 await pic('whole')
 await click('rgb.button');assert((await state()).backlit);await click('rgb.button')
 await nav('panel');await pic('panel')
 await p.locator('aside [data-to="lcd"]').click()
 await click('control.0')
 assert.equal((await state()).mode,1)
 await click('control.1')
 assert.equal((await state()).detail,1)
 await click('control.1')
 assert.equal((await state()).detail,2)
 await click('control.0');assert.equal((await state()).mode,2)
 await click('control.1');assert.ok((await state()).counter>=56)
 await click('control.1');assert.equal((await state()).counter,0)
 await click('control.0');assert.equal((await state()).mode,0)
 await nav('grid')
 await p.keyboard.press('s');assert.equal((await state()).history,'KeyS')
 await pic('grid')
 await click('grid.pill');assert.equal((await state()).gridMode,1)
 await p.keyboard.press('k');assert.equal((await state()).gridMode,1)
 await click('grid.pill');assert.equal((await state()).gridMode,0)
 await nav('bar');await click('touch.surface',.1);assert(!(await state()).mute)
 await click('touch.surface');assert((await state()).mute)
 await click('touch.surface');assert(!(await state()).mute)
 const sweep=async(a,b)=>{
  await p.mouse.move(...await point('touch.surface',a));await p.mouse.down()
  await p.mouse.move(...await point('touch.surface',b),{steps:4});await p.mouse.up()
  return (await state()).volume
 }
 const down=await sweep(.85,.33),up=await sweep(.12,.79)
 assert(down<6 && up>down);await pic('strip')
 for(const name of ['bottom','badge','port','rear','esc']){await nav(name);await pic(name)}
 const travel=[]
 for(const [view,key,code,count] of [['mechanical','g','KeyG',6],['stabilizer','ShiftLeft','ShiftLeft',1],['whole','Enter','Enter',0]]){
  await nav(view)
  const sample=()=>p.evaluate(code=>{
   const u=study.mechanism.units[code],c=study.caps.children.find(o=>o.name===code)
   return [study.caps.children.filter(k=>!k.visible).length,c.position.z,u.moving.position.z,u.fixed.position.z,u.moving.children.length]
  },code)
  await p.keyboard.down(key);await p.waitForTimeout(360)
  const down=await sample()
  assert.deepEqual(down,[count,-3.6,-3.6,0,code==='KeyG'?1:3])
  if(count)await p.screenshot({path:path.join(dir,view+'-down.png')})
  await p.keyboard.up(key);await p.waitForTimeout(385)
  const up=await sample()
  assert.deepEqual(up,[count,0,0,0,code==='KeyG'?1:3])
  travel.push({view,code,down,up})
 }
 await nav('socket')
 await p.locator('#action').click()
 assert.equal((await state()).pose,'mechanical')
 await nav('panel');await p.locator('#styles [value="tone"]').click();await pic('tone')
 await p.locator('#styles [value="edge"]').click();await pic('edge')
 await p.locator('#styles [value="studio"]').click()
 await p.setViewportSize({width:390,height:810})
 await pic('phone')
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=390))
 assert.deepEqual(errors,[])
 const report={counts,travel,screen:'theme, status, timer toggle',dots:'last key S, rain, independent',volume:[6,down,up],centerOnly:true,errors,hash:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')}
 fs.writeFileSync(path.join(dir,'runtime.json'),JSON.stringify(report,null,2));console.log(report)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})