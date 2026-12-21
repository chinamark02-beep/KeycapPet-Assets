const fs=require('fs'),path=require('path'),{chromium}=require('playwright'),{pathToFileURL}=require('url')
const dest=path.resolve(__dirname,'../../../../../..')
const r=path.resolve(process.argv[2]);fs.mkdirSync(r,{recursive:true})
const set=process.argv[3]||'both'
const frames={
 typing:[207.5,65.4,-3,451,0,.55,2400,960],
 detail:[74,69,0,157,-.365,.47,1420,940],
 enter:[253,67,0,125,.30,.435,1420,940],
 num:[365,67,0,122,.29,.382,1420,940],
 angled:[207.5,65.4,-5,449,.404917,.440578,2280,985]
}
;(async()=>{
const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader']})
try{
 for(const [id,file] of [['light','Ancore-Light'],['stock','03']]){
  if(set!=='both'&&set!==id)continue
  const p=await browser.newPage({viewport:{width:1440,height:900}})
  const err=[]
  p.on('pageerror',e=>{console.log(e.message);err.push(e.message)})
  p.on('console',m=>{if(m.type()==='error'){console.log(m.text().slice(0,500));err.push(m.text())}})
  await p.goto(pathToFileURL(path.join(dest,'QK100Mk2-'+file+'.html')).href)
  await p.waitForFunction(()=>window.study)
  const log={}
  for(const [title,view] of Object.entries(frames)){
   if(set==='stock'&&title!=='typing')continue
   const rec=await p.evaluate(([x,y,z,W,yaw,tilt,width,height])=>{
    const a=study,c=a.camera,r=a.renderer
    const ct=Math.cos(tilt),st=Math.sin(tilt),cy=Math.cos(yaw),sy=Math.sin(yaw)
    c.position.set(x+620*sy,-y-620*cy*st,z+620*cy*ct)
    c.up.set(0,ct,st);c.lookAt(x,-y,z)
    c.left=-W/2;c.right=W/2;c.top=W*height/(width*2);c.bottom=-c.top
    c.updateProjectionMatrix();c.updateMatrixWorld()
    r.setPixelRatio(1);r.setSize(width,height,false)
    a.parts['touch.surface'].updateMatrixWorld()
    for(let i=0;i<9;i++)a.parts['level.'+i].material.color.setHex(i<6?0xd84c45:0x77382f)
    r.render(a.scene,c)
    return {image:r.domElement.toDataURL(),camera:c.matrixWorld.toArray(),projection:c.projectionMatrix.toArray(),ids:a.caps.children.map(k=>k.userData.libraryId||k.name)}
   },view)
   fs.writeFileSync(path.join(r,id+'-'+title+'.png'),Buffer.from(rec.image.split(',')[1],'base64'))
   delete rec.image; log[title]=rec
   console.log(id,title)
  }
  if(err.length)throw Error(err.join(' ').slice(0,1000))
  fs.writeFileSync(path.join(r,id+'.json'),JSON.stringify(log,null,2));await p.close()
 }
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})