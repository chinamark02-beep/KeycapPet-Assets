const {chromium}=require('playwright'),{pathToFileURL}=require('url'),fs=require('fs'),path=require('path')
async function main(){
 const src=path.resolve(process.argv[2]),dest=src.slice(0,-5)
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking','--allow-file-access-from-files']})
 try{
  for(const id of (process.argv.slice(3).length?process.argv.slice(3):['yakeylt-pink'])){
   const p=await browser.newPage({offline:true,viewport:{width:1360,height:740}})
   const errors=[]
   p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
   p.on('console',msg=>{if(msg.type()==='error'){errors.push(msg.text());console.error(msg.text().slice(0,600))}})
   await p.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
   await p.goto(pathToFileURL(src).href+'#'+id)
   await p.waitForFunction(()=>!!window.study||document.querySelector('#caption')?.textContent.includes('Error'),null,{polling:150,timeout:85000})
   if(errors.length||!await p.evaluate(()=>!!window.study))throw Error((await p.locator('#caption').innerText())+' '+errors.join(',').slice(0,520))
   const setup=await p.evaluate(()=>study.caps.children.map(o=>({code:o.name,cap:o.userData.printId,row:o.userData.printRow,fitRow:o.userData.fitRow,profile:o.userData.profile})))
   if(setup.length!==100||new Set(setup.map(k=>k.code)).size!==100)throw Error('check layout')
   {
    const [sku,tint]=id.split('-')
    const fit=require('./assembled/'+sku+'-fit.json')
    const ok=await p.evaluate(()=>study.caps.children.every(x=>{
     const m=x.children[0].material
     return m.name.startsWith('pbt-dye-sub/')&&m.metalness===0&&!m.clearcoat&&m.normalMap&&m.roughnessMap&&m.roughness===.565
    })&&study.parts.frame.material.color.getHexString()===yak.palette.slice(1))
    const meta=await p.evaluate(()=>({...yak,metalness:study.parts.frame.material.metalness,roughness:study.parts.frame.material.roughness}))
    if(meta.id!==sku||meta.tint!==tint||meta.metalness!==(.31))throw Error('shell '+JSON.stringify(meta))
    if(!ok||setup.some(x=>fit[x.code].art!==x.cap||fit[x.code].fitRow!==x.fitRow||fit[x.code].row!==x.row))throw Error('Satin PBT material or mounting mismatch')
   }
   const configs={}
   const shots=[
    ['typing',2700,1080,''],['front',2760,1190,''+'-Front'],
    ['top',2760,990,''+'-Top'],['front',1670,1000,''+'-Detail','Enter'],
    ['typing',1670,1000,''+'-Panel','Delete'],['left',2640,1080,''+'-Left'],
    ['front',1670,1000,''+'-Alpha','KeyF'],
    ['top',1380,1070,'-Pad','Numpad5'],
    ['left',1590,965,'-Esc','Digit1'],['front',1640,850,'-Row','MetaLeft'],
    ['typing',2000,975,'-Print','KeyV'],['typing',2040,940,'-Space','Space'],
    ['typing',1760,1490,'-Macro','Backslash']
   ]
   const subset=process.env.YAK_SHOTS?shots.filter(s=>process.env.YAK_SHOTS.split(',').includes(s[3]||'main')):shots
   for(const [pose,w,h,suffix,detail] of subset){
    const {data,config}=await p.evaluate(({pose,w,h,detail})=>{
     const a=study, r=a.renderer
     const c=a.cameraFor(pose,w/h,detail==='Backslash'?.32:0,detail==='Backslash'?.12:detail==='KeyV'?.42:detail==='Space'?.22:0)
     if((pose==='top')!==!!c.isOrthographicCamera)throw Error('projection')
     if(pose==='left'){
      const a=c.userData.desk
      const az=Math.atan2(a[0],-a[1])*180/Math.PI,el=Math.asin(a[2])*180/Math.PI
      const up=c.up.clone(),d=c.position.clone().fromArray(c.userData.dir),r=d.clone().crossVectors(up,d).normalize()
      const current=r.clone().setFromMatrixColumn(c.matrixWorld,0)
      const z=Math.atan2(current.dot(d.clone().cross(r)),current.dot(r))*180/Math.PI
      if(Math.abs(az+31.78)>.0001||Math.abs(el-49)>.0001||Math.abs(z-20)>.0001)throw Error('incorrect camera pose')
     }
     if(detail){
      if(detail==='Backslash'){c.rotateZ(.355);c.updateMatrixWorld()}
      const subject=a.caps.getObjectByName(detail)
      const v=subject.position.clone(); v.z=7;if(detail==='Backslash'){v.y-=6;v.x-=2}v.project(c)
      const scale=detail==='Backslash'?5.12:detail==='KeyV'?3.55:detail==='Space'?2.32:['Digit1','MetaLeft'].includes(detail)?4.55:detail==='Numpad5'?3.11:3.35
      c.setViewOffset(w*scale,h*scale,((1+v.x)*scale-1)*w/2,((1-v.y)*scale-1)*h/2,w,h)
     }
     r.setDrawingBufferSize(w,h,1)
     r.shadowMap.needsUpdate=true
     r.render(a.scene,c)
     const bg=document.createElement('canvas')
     bg.width=w;bg.height=h
     const g=bg.getContext('2d'),light=g.createRadialGradient(w*.44,h*.19,0,w*.46,h*.3,w*.65)
     light.addColorStop(0,'#fffdfa');light.addColorStop(1,'#ebe5e2')
     g.fillStyle=light;g.fillRect(0,0,w,h);g.drawImage(r.domElement,0,0)
     const samples={}
     if(!detail){
      for(const k of a.caps.children){
       const geom=k.children[0].geometry
       geom.computeBoundingBox()
       const at=k.position.clone()
       at.x+=2.3; at.y-=.2;at.z=geom.boundingBox.max.z-.85
       at.project(c)
       const u=Math.round((at.x+1)*w/2),v=Math.round((1-at.y)*h/2)
       const pixels=g.getImageData(u-5,v-4,11,9).data
       samples[k.name]=[0,1,2].map(ch=>pixels.filter((_,i)=>i%4===ch).sort()[49])
      }
     }
     return {data:bg.toDataURL().split(',')[1],config:{world:c.matrixWorld.toArray(),projection:c.projectionMatrix.toArray(),rig:c.userData.lamps,samples}}
    },{pose,w,h,detail})
    configs[suffix+'.png']=config
    fs.writeFileSync(dest+suffix+'.png',Buffer.from(data,'base64'))
    console.log(id,pose,suffix,data.length)
   }
   if(errors.length)throw Error(errors.join(',').slice(0,520))
   fs.writeFileSync(path.join(process.env.YAK_SHOTS?path.dirname(src):__dirname,'views-'+id+'.json'),JSON.stringify(configs))
   await p.close()
  }
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
