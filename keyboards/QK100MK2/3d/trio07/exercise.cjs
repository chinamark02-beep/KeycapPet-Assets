// Offline test of the delivered viewer: switch kit, verify SKU, move every cap and stem.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('node:assert/strict')
const [file,dest]=process.argv.slice(2)
async function run(){
 const b=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 const p=await b.newPage({offline:true,viewport:{width:1350,height:790}})
 const errors=[],results={}
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,500))})
 await p.addInitScript(()=>{
   window.requestAnimationFrame=f=>{window.advance=f;return 1}
   performance.now=()=>1240
 })
 try{
  await p.goto(pathToFileURL(path.resolve(file)).href)
  for(const [i,id] of ['admin','hard','taro-a','taro-b','stock'].entries()){
   if(i){
    const loaded=p.waitForEvent('load',{timeout:50000})
    await p.locator('.tag button').nth(i).click()
    await loaded
   }
   await p.waitForFunction(()=>!!window.study||document.querySelector('#caption')?.textContent.includes('Error'),null,{polling:150,timeout:35000})
   const active=await p.locator('.tag button[aria-pressed=true]').innerText()
   assert(active.includes(['管理员','硬地','芋泥啵啵 A','芋泥啵啵 B','原配'][i]),active)
   const detail=await p.evaluate(id=>{
    const {caps,tap,mechanism,parts,cameraFor}=study, all=caps.children
    const checks={visible:all.length,pose:study.state.pose,silver:parts.frame.material.metalness}
    if(id==='stock')return checks
    for(const group of all){
     const m=group.children[0].material
     if(group.userData.sourceKit==='stock-silver'){
      if(!group.name.startsWith('Num')||!m.name.includes('ABS'))throw Error('wrong pad '+group.name)
      checks.originalPad=(checks.originalPad||0)+1
      continue
     }
     if(!m.normalMap||m.metalness!==0||m.clearcoat||m.roughness!==.565||Math.abs(m.specularIntensity-.315)>1e-6)throw Error(group.name+' PBT '+m.name)
    }
    if((checks.originalPad||0)!==(id.startsWith('taro')?17:0))throw Error('pad count '+id)
    const old=study.renderer.render.bind(study.renderer)
    study.renderer.render=()=>{}
    for(const group of all)tap(group.name)
    window.advance(1310)
    checks.travel=all.filter(k=>k.position.z===-3.6&&mechanism.units[k.name].moving.position.z===k.position.z).length
    window.advance(1560)
    checks.atRest=all.filter(k=>k.position.z===0&&mechanism.units[k.name].moving.position.z===0).length
    study.renderer.render=old
    return checks
   },id)
   if(i<4){
    assert.equal(detail.travel,100);assert.equal(detail.atRest,100)
    await p.screenshot({path:path.join(dest,id+'-screen.png')})
    await p.locator('#poses button').nth(2).click()
    await p.evaluate(()=>window.advance(1690))
    assert.equal(await p.evaluate(()=>study.state.pose),'front')
   }
   assert.equal(detail.silver,.92)
   assert.equal(detail.pose,i?'front':'typing')
   results[id]={active,...detail}
   console.log(id,detail)
  }
  assert.deepEqual(errors,[])
  fs.writeFileSync(path.join(dest,'interaction.json'),JSON.stringify(results,null,2))
 }finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})