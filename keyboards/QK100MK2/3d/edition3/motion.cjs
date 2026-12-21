// Drive the actual preview at a fixed delta. Screen, button, stem and cap all use the same clock.
const fs=require('fs'),path=require('path'),url=require('url'),{chromium}=require('playwright')
const dir=path.resolve(process.argv[2])
const file=path.resolve(__dirname,'../../../../../..','QK100Mk2-03.html')
fs.mkdirSync(dir,{recursive:true})
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:1480,height:900}})
 p.on('pageerror',e=>console.log(e.message))
 await p.addInitScript(()=>{
  window.zero=1250
  window.tasks=[]
  window.requestAnimationFrame=fn=>tasks.push(fn)
  performance.now=()=>zero
 })
 await p.goto(url.pathToFileURL(file).href)
 await p.waitForFunction(()=>window.study,null,{polling:100})
 await p.addStyleTag({content:'canvas{width:1440px!important;height:720px!important;}'})
 await p.evaluate(()=>{
  study.renderer.setPixelRatio(1);study.resize()
  const canvas=document.createElement('canvas')
  canvas.width=1440;canvas.height=720
  window.frameCtx=canvas.getContext('2d')
 })
 const shots=[
  ['whole',40,[[7,'KeyQ'],[14,'KeyK'],[21,'Digit1'],[28,'Digit0'],[35,'Digit0']]],
  ['mechanical',45,[[5,'KeyR'],[15,'KeyH'],[24,'KeyG',12]]],
  ['stabilizer',33,[[5,'ShiftLeft',7],[20,'ShiftLeft',5]]],
  ['panel',49,[[1,'KeyQ'],[12,'KeyK'],[23,'Digit1'],[34,'Digit0'],[43,'Digit0']]],
  ['grid',38,[[0,'KeyS'],[13,'KeyA'],[25,'KeyW']]]
 ]
 let ix=0
 for(const [shot,n,events] of shots){
  for(let f=0;f<n;f++){
   const b64=await p.evaluate(([shot,f,ix,events,n])=>{
    const a=study
    window.zero=1250+ix*1000/24
    if(f===0){
     if(shot==='panel'){a.modes.panel[3]=350;a.modes.panel[5]=158;a.modes.panel[6]=134}
     a.activate(shot)
    }
    // Re-aim the camera on the panel so the narrow display occupies the central strip.
    if(shot==='panel'||shot==='mechanical'||shot==='stabilizer'||shot==='grid'){
      const cam=a.camera
      const [x,y,z,w,tilt,x0,delta]=({
       panel:[343,65,0,256,.32,-.21,.44],
       mechanical:[121,68,-2,95,.545,.16,.24],
       stabilizer:[25.44,96.65,-3,57,.19,-.13,.25],
       grid:[322,90,-.2,62,.38,.23,-.35]
      })[shot]
      const yaw=x0+delta*(.5-.5*Math.cos(Math.PI*f/(n-1)))
      cam.position.set(x+620*Math.sin(yaw),-y-620*Math.cos(yaw)*Math.sin(tilt),z+620*Math.cos(yaw)*Math.cos(tilt))
      cam.up.set(0,Math.cos(tilt),Math.sin(tilt));cam.lookAt(x,-y,z)
      cam.left=-w/2;cam.right=w/2;cam.top=w/4;cam.bottom=-w/4
      cam.updateProjectionMatrix();cam.updateMatrixWorld()
    }
    for(const [fi,code,hold] of events){
     if(fi===f){if(!hold)a.tap(code);else window.dispatchEvent(new KeyboardEvent('keydown',{code}))}
     if(hold&&fi+hold===f)window.dispatchEvent(new KeyboardEvent('keyup',{code}))
    }
    const count=a.renderer.info.render.frame
    tasks.splice(0).forEach(fn=>fn(zero))
    if(a.renderer.info.render.frame===count)a.renderer.render(a.scene,a.camera)
    const c=frameCtx
    const g=c.createLinearGradient(0,0,280,720)
    g.addColorStop(0,'#f4e9e6');g.addColorStop(1,'#decbca')
    c.fillStyle=g;c.fillRect(0,0,1440,720);c.drawImage(a.renderer.domElement,0,0)
    return c.canvas.toDataURL('image/png').split(',')[1]
   },[shot,f,ix,events,n])
   fs.writeFileSync(path.join(dir,String(ix++).padStart(4,'0')+'.png'),Buffer.from(b64,'base64'))
  }
  console.log(shot,ix)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
