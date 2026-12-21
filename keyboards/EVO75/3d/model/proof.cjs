const fs=require('fs'),path=require('path'),{chromium}=require('playwright'),{pathToFileURL}=require('url')
const out=path.resolve(__dirname,'../../../../../..'),review=path.resolve(__dirname,'../review')
const file='EVO75-Tyrian'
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
 for(const arg of process.argv.slice(2)){
  if(arg==='glb'){
   const {glb,...info}=await p.evaluate(()=>study.exportGLB())
   fs.writeFileSync(path.join(out,file+'.glb'),Buffer.from(glb,'base64'))
   fs.writeFileSync(path.join(review,'reload.json'),JSON.stringify(info))
   console.log(info);continue
  }
  if(arg==='ui'){
   await p.click('[data-pose="star"]');await p.click('#light');await p.keyboard.down('a')
   const info=await p.evaluate(()=>[study.caps.KeyA.position.z,study.state.led,study.state.pose])
   await p.keyboard.up('a');await p.click('#bare')
   info.push(...await p.evaluate(()=>[study.caps.KeyA.position.z,study.caps.KeyA.parent.visible]))
   await p.click('#bare');await p.click('#light')
   if(JSON.stringify(info)!==JSON.stringify([-3.35,true,'star',0,false]))throw Error('UI '+info)
   console.log('controls',info);continue
  }
  let [pose,w,h,pass='beauty',suffix]=arg.split(',')
  const bare=pose==='keybed'
  if(bare){pose='top';await p.evaluate(()=>study.bare())}
  if(pass==='lit'){await p.evaluate(()=>study.lighting());pass='beauty'}
  const png=await p.evaluate(par=>study.renderView(...par),[pose,+w,+h,pass])
  fs.writeFileSync(suffix?path.join(out,file+(suffix==='main'?'':'-'+suffix)+'.png'):path.join(review,(bare?'keybed':pose)+'-'+pass+'.png'),Buffer.from(png,'base64'))
  if(arg.includes('lit'))await p.evaluate(()=>study.lighting())
  if(bare)await p.evaluate(()=>study.bare())
  console.log('done',arg)
 }
 if(errors.length)throw Error(errors.length+' browser errors')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})