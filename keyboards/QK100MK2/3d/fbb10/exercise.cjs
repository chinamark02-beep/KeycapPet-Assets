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
  {
   const i=0,id=process.argv[4]+'-silver',tint='silver'
   await p.waitForFunction(()=>!!window.fbb,null,{polling:150, timeout:65000})
   const active=await p.locator('.tag').innerText()
   assert.ok(active.includes(({red:'红警',french:'法语',geometry:'几何'})[process.argv[4]]))
   const detail=await p.evaluate(id=>{
    const {caps,tap,mechanism,parts,cameraFor}=study, all=caps.children
    const body=parts.frame.material
    const checks={visible:all.length,pose:study.state.pose,metalness:body.metalness,roughness:body.roughness,frame:'#'+body.color.getHexString(),palette:fbb.palette}
    const left=cameraFor('left',1680/720)
    checks.leftView=left.userData.leftView
    checks.leftMatrix=left.matrixWorld.toArray()
    for(const group of all){
     const m=group.children[0].material
     if(!m.normalMap||m.metalness!==0||m.clearcoat||m.roughness!==.565||Math.abs(m.specularIntensity-.315)>1e-6)throw Error(group.name+' PBT '+m.name)
    }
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
   assert.equal(detail.travel,100);assert.equal(detail.atRest,100)
   await p.screenshot({path:path.join(dest,id+'-screen.png')})
   console.log(id,detail)
   assert.equal(detail.metalness,tint==='silver'?.92:.31)
   assert.equal(detail.frame,detail.palette)
   assert.equal(detail.pose,i?'left':'typing')
   assert.deepEqual(detail.leftView,{azimuth:-31.78,elevation:49,roll:20})

   if(!i){
    await p.locator('#poses button').nth(3).click()
    await p.evaluate(()=>window.advance(1690))
    assert.equal(await p.evaluate(()=>study.state.pose),'left')
   }
   results[id]={active,...detail}
  }
  assert.deepEqual(errors,[])
  fs.writeFileSync(path.join(dest,process.argv[4]+'-interaction.json'),JSON.stringify(results,null,2))
 }finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})