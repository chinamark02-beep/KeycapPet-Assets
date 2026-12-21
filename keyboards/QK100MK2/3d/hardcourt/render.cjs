const {chromium}=require('playwright'),{pathToFileURL}=require('url'),fs=require('fs'),path=require('path')
async function main(){
 const src=path.resolve(process.argv[2]),dest=src.slice(0,-5)
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking','--allow-file-access-from-files']})
 try{
  for(const id of (process.argv.slice(3).length?process.argv.slice(3):['base','rally','stock'])){
   const p=await browser.newPage({offline:true,viewport:{width:1360,height:740}})
   const errors=[]
   p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
   p.on('console',msg=>{if(msg.type()==='error'){errors.push(msg.text());console.error(msg.text().slice(0,600))}})
   await p.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
   await p.goto(pathToFileURL(src).href+'#'+id)
   await p.waitForFunction(()=>!!window.study,null,{polling:150,timeout:85000})
   const setup=await p.evaluate(()=>study.caps.children.map(o=>({code:o.name,cap:o.userData.printId,row:o.userData.printRow,fitRow:o.userData.fitRow,profile:o.userData.profile})))
   if(setup.length!==100||new Set(setup.map(k=>k.code)).size!==100)throw Error('check layout')
   const pbt=['nova','skyline'].includes(id)
   if(id!=='stock'&&!pbt)fs.writeFileSync(path.join(__dirname,id+'-mapping.json'),JSON.stringify(setup,null,2))
   if(pbt){
    const fit=require('../pbt06/fit.json')[id]
    const ok=await p.evaluate(()=>study.caps.children.every(x=>{
     const m=x.children[0].material
     return m.name.startsWith('pbt-dye-sub/')&&m.metalness===0&&!m.clearcoat&&m.normalMap&&m.roughnessMap&&m.roughness>.48
    })&&study.parts.frame.material.metalness===.92)
    if(!ok||setup.some(x=>fit[x.code].art!==x.cap||fit[x.code].fitRow!==x.fitRow||fit[x.code].row!==x.row))throw Error('PBT material or mounting mismatch')
   }
   const silver=['section6','designer','admin'].includes(id)
   const shots=pbt?[
    ['typing',2700,1080,'-'+id],['front',2760,1190,'-'+id+'-Front'],
    ['top',2760,990,'-'+id+'-Top'],['front',1670,1000,'-'+id+'-Detail','KeyF'],
    ['typing',1670,1000,'-'+id+'-Panel','Delete'],['left',2640,1080,'-'+id+'-Left']
   ]:silver?[['typing',2440,970,'-'+id],['front',2370,1040,'-'+id+'-Front'],['top',2430,860,'-'+id+'-Top'],['front',1600,980,'-'+id+'-Detail','Enter']]:id==='base'?[['typing',2440,970,''],['front',2370,1040,'-Front'],['top',2430,860,'-Top'],['front',1600,980,'-Detail','Enter']]:[['typing',2440,970,id==='rally'?'-Rally':'-Stock']]
   for(const [pose,w,h,suffix,detail] of shots){
    const data=await p.evaluate(({pose,w,h,detail})=>{
     const a=study, r=a.renderer
     const c=a.cameraFor(pose,w/h)
     if((pose==='top')!==!!c.isOrthographicCamera)throw Error('projection')
     if(detail){
      const subject=a.caps.getObjectByName(detail)
      const v=subject.position.clone(); v.z=7;v.project(c)
      const scale=3.35
      c.setViewOffset(w*scale,h*scale,((1+v.x)*scale-1)*w/2,((1-v.y)*scale-1)*h/2,w,h)
     }
     r.setDrawingBufferSize(w,h,1)
     r.shadowMap.needsUpdate=true
     r.render(a.scene,c)
     const bg=document.createElement('canvas')
     bg.width=w;bg.height=h
     const g=bg.getContext('2d'),light=g.createRadialGradient(w*.44,h*.19,0,w*.46,h*.3,w*.65)
     light.addColorStop(0,'#f9fbfd');light.addColorStop(1,'#d8e2ed')
     g.fillStyle=light;g.fillRect(0,0,w,h);g.drawImage(r.domElement,0,0)
     return bg.toDataURL().split(',')[1]
    },{pose,w,h,detail})
    fs.writeFileSync(dest+suffix+'.png',Buffer.from(data,'base64'))
    console.log(id,pose,suffix,data.length)
   }
   if(errors.length)throw Error(errors.join(',').slice(0,520))
   await p.close()
  }
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
