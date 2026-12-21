// Re-render the same studio and physical geometry in each pass. No image grading.
const { chromium }=require('playwright'),fs=require('fs'),path=require('path')
const {pathToFileURL}=require('url')
const [source,dir,...views]=process.argv.slice(2)
fs.mkdirSync(dir,{recursive:true})
async function probe(){
 const b=await chromium.launch({headless:true,executablePath:process.env.KEYCAPPET_BROWSER,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 try{
  const p=await b.newPage({viewport:{width:1440,height:770},offline:true})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1700))})
  await p.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
  await p.goto(pathToFileURL(path.resolve(source)).href+'#'+(process.env.QK_SKU||'stock-silver'))
  await p.waitForFunction(()=>!!window.study,null,{polling:100,timeout:33000}).catch(e=>{throw Error(errors.join('\n')||e.message)})
  const meta={}
  for(const pose of views.length?views:['typing','front','top','rear','left','detail','edge']){
   const out=await p.evaluate(pose=>{
    const {scene,renderer:r,parts,caps,cameraFor}=study
    const [view,W,H,cx,cy,zoom,az,el]=({
     detail:['typing',1460,950,334,36,3.15,.27,.15],
     edge:['front',1500,750,348,113,3.13,.13,.02],
     hero:['front',2920,1250,null,null,1,-.18,.22],
     full:['typing',2880,1130],
     reverse:['left',2380,1020,null,null,1,.09,.10],
     underside:['rear',2580,1030,null,null,1,-.36,.36],
     angle:['typing',2700,1050,null,null,1,.12,.19]
    })[pose]||[pose,1680,720]
    const camera=cameraFor(view,W/H,az||0,el||0)
    if(cx){
     const target=camera.position.clone().set(cx,-cy,0).project(camera)
     camera.setViewOffset(W*zoom,H*zoom,W/2*((target.x+1)*zoom-1),H/2*((1-target.y)*zoom-1),W,H)
    }
    const canvas=document.createElement('canvas')
    canvas.width=W;canvas.height=H
    const ctx=canvas.getContext('2d')
    ctx.imageSmoothingQuality='high'
    r.setDrawingBufferSize(W,H,1.5)
    for(const o of scene.children)if(o.isMesh&&o.material.isShadowMaterial)o.visible=false
    r.setClearColor(0,0)
    function draw(){
     r.render(scene,camera);ctx.clearRect(0,0,W,H);ctx.drawImage(r.domElement,0,0,W,H)
     return canvas.toDataURL().split(',')[1]
    }
    r.shadowMap.needsUpdate=true
    const image=draw()
    const mat=parts.frame.material,meta={pose,view,W,H,projection:camera.projectionMatrix.elements,viewMatrix:camera.matrixWorldInverse.elements,rig:camera.userData,albedo:mat.color.getHexString(),roughness:mat.roughness,metalness:mat.metalness}
    if(['full','hero','angle','reverse','underside'].includes(pose))return {image,meta}
    const Basic=parts['display.active'].material.constructor
    const masks=[0,0xff0000,0x00ff00,0x0000ff,0xffff00,0x00ffff,0xff00ff].map(color=>new Basic({color,toneMapped:false,side:2}))
    const changes=[]
    scene.traverse(o=>{
     if(!o.isMesh)return
     changes.push([o,o.material])
     if(o.name==='frame'||o.name==='lower.base'||o.name==='lower.hatch'){
      const mask=new Basic({color:0xffffff,toneMapped:false})
      mask.onBeforeCompile=s=>{
       s.vertexShader='varying vec3 n;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nn=normal;')
       s.fragmentShader='varying vec3 n;\n'+s.fragmentShader.replace('#include <opaque_fragment>','vec3 a=normalize(n); gl_FragColor=vec4(a.z>.99?vec3(1,0,0):a.y<-.98?vec3(0,1,0):abs(a.x)>.99?vec3(0,0,1):vec3(1,1,0),1.);')
      }
      o.material=mask
     }else o.material=masks[o.name==='lower.weight'?5:o.userData.role==='key'?6:0]
    })
    const mask=draw()
    for(const [o,m] of changes)o.material=m
    return {image,meta,mask}
   },pose)
   if(errors.length)throw Error(errors.join('\n'))
   meta[pose]=out.meta
   for(const key of ['image','mask'])if(out[key])fs.writeFileSync(path.join(dir,pose+(key==='mask'?'-mask':'')+'.png'),Buffer.from(out[key],'base64'))
   console.log(pose,out.meta.albedo,out.meta.metalness,out.meta.roughness)
  }
  fs.writeFileSync(path.join(dir,'capture.json'),JSON.stringify(meta,null,2))
 }finally{await b.close()}
}
probe().catch(e=>{console.error(e);process.exitCode=1})
