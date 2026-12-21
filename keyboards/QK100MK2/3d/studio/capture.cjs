const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),url=require('url'),crypto=require('crypto')
;(async()=>{
 const file=path.resolve(__dirname,'../../../../../..',process.env.BASELINE?'QK100Mk2-Pink.html':'QK100Mk2-Studio.html')
 const dir=path.resolve(process.argv[2]);fs.mkdirSync(dir,{recursive:true})
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:1510,height:996}})
 p.on('pageerror',e=>console.log('ERROR',e.message))
 p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,1200))})
 await p.goto(url.pathToFileURL(file).href)
 await p.waitForFunction(()=>window.study,null,{timeout:18000})
 if(process.env.QK_STILL)await p.addStyleTag({content:'#caption,#readout{visibility:hidden}'})
 const report={artifact:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')}
 const poses=process.argv.slice(3)
 for(const pose of poses){
  const [name,style='studio',condition='normal']=pose.split('-')
  const data=await p.evaluate(async([name,style,condition])=>{
   const a=study;const base=!a.modes
   if(!base&&condition==='opposite'){a.modes[name][7]=-.42;a.modes[name][8]=.725}
   if(!base&&condition==='glance'){a.modes[name][7]=.50;a.modes[name][8]=.75}
   if(!base&&condition==='low'){a.modes[name][7]=.09;a.modes[name][8]=1.28;a.modes[name][6]=89}
   if(!base&&condition==='match'){a.modes[name][7]=({bar:-.04,grid:.12,lcd:-.10,panel:0})[name];a.modes[name][8]=({bar:.27,grid:.21,lcd:.17,panel:0})[name]}
   a.activate(name); if(a.state.style!==style)a.drawStyle(style)
   if(name==='grid')a.tap('KeyS')
   if(name==='panel')a.tap('KeyQ')
   if(name==='bar'&&!a.state.manualBar)document.getElementById('action').click()
   await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
   return [a.camera.matrixWorld.toArray(),a.camera.projectionMatrix.toArray()]
  },[name,style,condition])
  report[pose]=data
  await p.waitForTimeout(245)
  await p.screenshot({path:path.join(dir,pose+'.png')})
  console.log(pose)
 }
 fs.writeFileSync(path.join(dir,'cameras.json'),JSON.stringify(report,null,2))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})