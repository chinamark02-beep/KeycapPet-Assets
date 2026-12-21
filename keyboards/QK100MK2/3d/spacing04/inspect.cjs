// Compare the shipped standalone model with a new build at the same camera.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path')
const {pathToFileURL}=require('url')
const root=path.resolve(process.argv[2])
const dst=path.join(root,'detail')
fs.mkdirSync(dst,{recursive:true})
const pairs=[['Backspace','Delete'],['Backslash','PageUp'],['Enter','PageDown'],['ShiftRight','ArrowUp'],['ArrowLeft','ArrowDown'],['ArrowDown','ArrowRight'],['KeyA','KeyS'],['Fn','ArrowLeft']]
async function run(){
 const b=await chromium.launch({headless:true,executablePath:process.env.KEYCAPPET_BROWSER,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 try {
  let report={}
  for(const [file,slug,alias] of [['before/QK100Mk2-Studio','stock-silver','old'],['Studio','stock-silver','new'],['Studio','stock-blue','blue'],['Studio','stock-pink','pink'],['Studio','ancore-light','ancore'],['Silver','section6','section6'],['Silver','designer','designer'],['Silver','admin','admin'],['Blue','base','base'],['Blue','rally','rally']]){
   const p=await b.newPage({viewport:{width:1280,height:800},offline:true})
   const errors=[]
   p.on('pageerror',e=>errors.push(e.message))
   p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,400))})
   await p.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
   await p.goto(pathToFileURL(path.join(root,file+'.html')).href+'#'+slug)
   await p.waitForFunction(()=>!!window.study,null,{polling:120,timeout:32000}).catch(e=>{throw Error(errors.join(';')||e.message)})
   const result=await p.evaluate(({pairs,alias})=>{
    const {caps,mechanism,renderer:r,scene,cameraFor,layout}=study
    scene.updateMatrixWorld(true)
    const bounds={},round=n=>+n.toFixed(5)
    for(const k of caps.children){
     let x=Infinity,X=-Infinity
     const v=k.position.clone()
     k.traverse(o=>{
      if(!o.isMesh)return
      const pos=o.geometry.attributes.position
      for(let i=0;i<pos.count;i++){
       v.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
       x=Math.min(x,v.x);X=Math.max(X,v.x)
      }
     })
     bounds[k.name]=[x,X].map(round)
    }
    const gaps=pairs.map(([a,b])=>round(bounds[b][0]-bounds[a][1]))
    const coords=Object.fromEntries(layout.keys.map(k=>[k.code,[k.x,k.y]]))
    const png={}
    const save=(name,pose,width,height,cx,cy,span,angle=0,tilt=0,down=[])=>{
     const c=cameraFor(pose,width/height,angle,tilt)
     if(cx){
      const target=c.position.clone().set(cx,-cy,4)
      c.position.add(target.sub(c.position.clone().fromArray(c.userData.center)))
      if(c.isOrthographicCamera){
       c.left=-span/2;c.right=span/2;c.top=span*height/width/2;c.bottom=-c.top
      }else c.fov=360/Math.PI*Math.atan(span*height/(2*width*c.userData.range))
      c.updateProjectionMatrix();c.updateMatrixWorld()
     }
     for(const k of caps.children)k.position.z=mechanism.units[k.name].moving.position.z=down.includes(k.name)?-3.6:0
     r.setDrawingBufferSize(width,height,1.5)
     r.setClearColor(0xf5f6f8,1)
     r.shadowMap.needsUpdate=true
     r.render(scene,c)
     const q=document.createElement('canvas')
     q.width=width;q.height=height
     const ctx=q.getContext('2d')
     ctx.imageSmoothingQuality='high';ctx.drawImage(r.domElement,0,0,width,height)
     png[name]=q.toDataURL().split(',')[1]
    }
    if(['new','old'].includes(alias)){
     save('top','top',1050,1360,296.75,65.405,105)
     save('typing','typing',1450,1120,289,68,155)
    }
    if(alias==='new'){
     save('reverse','typing',1450,1100,293,63,143,-.59,.18,['PageUp','Enter','ArrowUp'])
     save('whole','typing',2600,1115)
    }
    if(['blue','ancore','pink','section6','base','admin','designer','rally'].includes(alias))
     save('top','top',504,650,296.75,65.405,105)
    return {png,geometry:{bounds,coords,gaps}}
   },{pairs,alias})
   if(errors.length)throw Error(errors.join('\n'))
   report[alias]=result.geometry
   console.log(alias,JSON.stringify(result.geometry.gaps))
   for(const [key,v] of Object.entries(result.png))fs.writeFileSync(path.join(dst,alias+'-'+key+'.png'),Buffer.from(v,'base64'))
   fs.writeFileSync(path.join(dst,'measure.json'),JSON.stringify({pairs,report},null,2))
   await p.close()
  }
 }finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
