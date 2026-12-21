// Move the diffusion frame without changing the camera or any material.
const {chromium}=require('playwright'),path=require('path'),url=require('url'),fs=require('fs')
const folder=path.resolve(process.argv[2])
;(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.KEYCAPPET_BROWSER,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 try{
  const page=await b.newPage({offline:true})
  await page.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
  await page.goto(url.pathToFileURL(path.join(folder,'Studio.html')).href)
  const result=await page.evaluate(()=>{
   const {renderer:r,scene,cameraFor,layout}=study
   const w=1680,h=720,cam=cameraFor('typing',w/h)
   const target=document.createElement('canvas')
   target.width=w;target.height=h
   const ctx=target.getContext('2d',{willReadFrequently:true})
   let lamp
   scene.traverse(o=>{
    if(o.isMesh&&o.material.isShadowMaterial)o.visible=false
    if(o.isRectAreaLight&&o.width===142)lamp=o
   })
   r.setDrawingBufferSize(w,h,1.5)
   const read=()=>{
    r.render(scene,cam);ctx.drawImage(r.domElement,0,0,w,h)
    const samples={}
    for(const code of ['KeyA','KeyH','Quote','Numpad6']){
     const k=layout.keys.find(k=>k.code===code)
     const p=cam.position.clone().set(k.x+2,-k.y,6).project(cam)
     const pixels=ctx.getImageData(Math.round((1+p.x)*w/2)-6,Math.round((1-p.y)*h/2)-4,12,9).data
     const values=[]
     for(let i=0;i<pixels.length;i+=4)values.push(.2126*pixels[i]+.7152*pixels[i+1]+.0722*pixels[i+2])
     samples[code]=Math.round(values.sort((a,b)=>a-b)[54]*10)/10
    }
    return samples
   }
   const before=read()
   lamp.position.x+=185
   const after=read()
   lamp.position.x-=185
   return {before,after,restored:read()}
  })
  console.log(result)
  if(JSON.stringify(result.before)!==JSON.stringify(result.restored)||result.before.KeyH-result.after.KeyH<8||result.after.Numpad6-result.before.Numpad6<8)throw Error('Check scrim position and response')
  fs.writeFileSync(path.join(folder,'scrim.json'),JSON.stringify(result,null,2))
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
