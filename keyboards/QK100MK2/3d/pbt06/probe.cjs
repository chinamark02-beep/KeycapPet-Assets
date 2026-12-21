// Sample unprinted crown patches under the locked silver rig. Compare finish trials, never alter output PNGs.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url')
async function main(){
 const [html,file,flag]=process.argv.slice(2)
 const b=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 const stats={}
 try{
  for(const id of ['nova','skyline']){
   const page=await b.newPage({viewport:{width:1280,height:760},offline:true})
   await page.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
   const errs=[];page.on('pageerror',e=>errs.push(e.message))
   await page.goto(pathToFileURL(path.resolve(html)).href+'#'+id)
   await page.waitForFunction(()=>!!window.study,null,{polling:180,timeout:49000})
   const samples=await page.evaluate(trial=>{
    const {caps,renderer:r,cameraFor,scene}=study
    const w=1650,h=660
    const raw=document.createElement('canvas');raw.width=w;raw.height=h
    const g=raw.getContext('2d',{willReadFrequently:true})
    const result=[]
    const effect={value:[1,1]}
    if(trial)for(const m of new Set(caps.children.map(k=>k.children[0].material))){
     const old=m.onBeforeCompile.bind(m)
     m.onBeforeCompile=s=>{
      old(s)
      s.uniforms.testParams=effect
      s.fragmentShader='uniform vec2 testParams;\n'+s.fragmentShader.replace('= totalDiffuse + totalSpecular + totalEmissiveRadiance;', '= totalDiffuse*testParams.x + totalSpecular*testParams.y + totalEmissiveRadiance;')
     }
     m.customProgramCacheKey=()=> 'trial'
     m.needsUpdate=true
    }
    r.setDrawingBufferSize(w,h,1)
    for(const pose of ['typing','top','front']){
     const c=cameraFor(pose,w/h)
     r.shadowMap.needsUpdate=true
     for(const params of (trial?[[1,1],[1,.45],[.94,.27],[.9,.45]]:[[1,1]])){
      effect.value=params
      r.render(scene,c);g.drawImage(r.domElement,0,0,w,h)
      const row={pose,params,keys:{}}
      for(const k of caps.children){
       if(!/^(Key[A-Z]|Digit[0-9]|F[1-9]|Escape)$/.test(k.name))continue
       const geom=k.children[0].geometry
       geom.computeBoundingBox()
       const at=k.position.clone()
       at.x+=2.44; at.y-=.43;at.z=geom.boundingBox.max.z-.85
       at.project(c)
       const buf=g.getImageData(Math.round((at.x+1)*w/2)-3,Math.round((1-at.y)*h/2)-3,7,7).data
       row.keys[k.name]=[0,1,2].map(ch=>buf.filter((_,i)=>i%4===ch).sort()[24])
      }
      result.push(row)
     }
    }
    return result
   },flag==='trial')
   stats[id]=samples
   console.log(id,samples.length)
   if(errs.length)throw Error(errs.join(' / '))
   await page.close()
  }
  fs.writeFileSync(file,JSON.stringify(stats))
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
