const fs=require('fs'),path=require('path'),{chromium}=require('playwright'),{pathToFileURL}=require('url')
const out=path.resolve(__dirname,'../../../../../../EVO75S-StarGrey'),review=path.resolve(__dirname,'review')
let file='EVO75S-StarGrey'
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 try{
 const p=await b.newPage({viewport:{width:1050,height:670}})
 const errors=[]
 p.on('pageerror',e=>{errors.push(e.message);console.log(e.message.slice(0,850))})
 p.on('console',m=>{if(m.type()==='error'){errors.push(m.text());console.log(m.text().slice(0,1000))}})
 await p.goto(pathToFileURL(path.join(out,file+'.html')).href)
 await p.waitForFunction(()=>!!window.study||window.startFailure,null,{timeout:80000})
 console.log(await p.evaluate(()=>window.startFailure||[study.meshes.length,Object.keys(study.caps).length]))
 const cameras=await p.evaluate(()=>{
  const cams={}
  for(const [name,w,h] of [['typing',2544,1220],['front',2560,1350],['left',2000,1020],['rear',2310,1160],['top',1830,872],['star',1550,970],['guide',1480,920],['bottom',1600,768],['port',1470,845],['legend',1610,920]]){
   const c=study.cameraFor(name,w/h,0,0,1)
   cams[name]={w,h,world:c.matrixWorld.toArray(),proj:c.projectionMatrix.toArray(),ortho:!!c.isOrthographicCamera}
  }
  return cams
 })
 fs.writeFileSync(path.join(review,'cameras.json'),JSON.stringify(cameras))
 for(const arg of process.argv.slice(2)){
  if(['stock','section6','insignia'].includes(arg)){
   const keys=await p.evaluate(id=>{study.edition(id);return Object.values(study.caps).map(o=>o.userData)},arg)
   file='EVO75S-'+({section6:'Section6',stock:'StarGrey',insignia:'Insignia'})[arg]
   fs.writeFileSync(path.join(review,file+'.json'),JSON.stringify(keys,null,2))
   continue
  }
  if(arg==='glb'){
   const {glb,...info}=await p.evaluate(()=>study.exportGLB())
   fs.writeFileSync(path.join(out,file+'.glb'),Buffer.from(glb,'base64'))
   fs.writeFileSync(path.join(review,file+'-reload.json'),JSON.stringify(info))
   console.log(info);continue
  }
  if(arg==='ui'){
   await p.click('[data-pose="star"]');await p.click('#light');await p.keyboard.down('a')
   const info=await p.evaluate(()=>[study.caps.KeyA.position.z,study.state.led,study.state.pose])
   await p.keyboard.up('a');await p.click('#bare')
   info.push(...await p.evaluate(()=>[study.caps.KeyA.position.z,study.caps.KeyA.parent.visible]))
   await p.click('#bare');await p.click('#light')
   if(JSON.stringify(info)!==JSON.stringify([-3.35,false,'star',0,false]))throw Error('UI '+info)
   console.log('controls',info);continue
  }
  let [pose,w,h,pass='beauty',suffix]=arg.split(',')
  const bare=pose==='keybed'
  if(bare){pose='top';await p.evaluate(()=>study.bare())}
  if(pass==='lit'){await p.evaluate(()=>study.lighting());pass='beauty'}
  const png=await p.evaluate(par=>study.renderView(...par),[pose,+w,+h,pass])
  fs.writeFileSync(suffix?path.join(out,file+(suffix==='main'?'':'-'+suffix)+'.png'):path.join(review,file+'-'+(bare?'keybed':pose)+'-'+pass+'.png'),Buffer.from(png,'base64'))
  if(arg.includes('lit'))await p.evaluate(()=>study.lighting())
  if(bare)await p.evaluate(()=>study.bare())
  console.log('done',arg)
 }
 if(errors.length)throw Error(errors.length+' browser errors')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})