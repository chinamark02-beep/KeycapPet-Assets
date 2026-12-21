// Reproject the release viewer using a single orthographic fit to 12.jpg.
// px = (366,318) + ((8.9724,1.64,-3.4784),(0,-8.8296,-4.163)) * XYZ
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{chromium}=require('playwright'),crypto=require('crypto')
const output=path.resolve(__dirname,'../../../../../..')
const local=p=>pathToFileURL(p).href
const original=path.resolve(__dirname,'../../originals/official/12.jpg')
const file=path.join(output,'QK100Mk2-Studio.html')
const work=path.resolve(process.argv[2])
fs.mkdirSync(work,{recursive:true})
const samples=[
 ['right',2730,245,1472,1296,820,'双屏与声律灯'],
 ['esc',440,330,680,283,820,'Esc 与灯光键'],
 ['whole',47,240,4212,1404,1300,'整机']
]
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:1500,height:920}})
 await p.goto(local(file))
 await p.waitForFunction(()=>window.study)
 let log={hash:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')}
 for(const [name,x,y,w,h,disp] of samples){
  const {src,matrix,projection}=await p.evaluate(async({x,y,w,h,disp})=>{
   const a=study
   a.activate('whole')
   const s=9.761800977,cy=.404917242,ct=.440578174
   const v=(y+h/2-318)/8.82960018
   const u=(x+w/2-366+1.64*v)/8.97241296
   const cam=a.camera
   cam.position.set(u+620*Math.sin(cy),-v-620*Math.cos(cy)*Math.sin(ct),620*Math.cos(cy)*Math.cos(ct))
   cam.up.set(0,Math.cos(ct),Math.sin(ct))
   cam.lookAt(u,-v,0);cam.left=-w/(2*s);cam.right=-cam.left;cam.top=h/(2*s);cam.bottom=-cam.top
   cam.updateProjectionMatrix();cam.updateMatrixWorld()
   a.renderer.setPixelRatio(1);a.renderer.setSize(disp*2,Math.round(2*disp*h/w),false)
   a.renderer.render(a.scene,cam)
   return {src:a.renderer.domElement.toDataURL(),matrix:cam.matrixWorld.toArray(),projection:cam.projectionMatrix.toArray()}
  },{x,y,w,h,disp})
  fs.writeFileSync(path.join(work,name+'-render.png'),Buffer.from(src.split(',')[1],'base64'))
  log[name]={x,y,w,h,disp,matrix,projection}
 }
 fs.writeFileSync(path.join(work,'fit12.json'),JSON.stringify(log,null,2))
 const row=([name,x,y,w,h,width,title],single=false)=>{
  const ref='<div style="width:'+width+'px;height:'+Math.round(h/w*width)+'px"><img src="'+local(original)+'" width="5000" height="5000" style="transform:scale('+width/w+') translate('+(-x)+'px,'+(5000-y)+'px) rotate(-90deg)"></div>'
  const view='<div style="width:'+width+'px;height:'+Math.round(h/w*width)+'px"><img src="'+name+'-render.png" width="'+width+'"></div>'
  return single?'<h3>官方草莓粉</h3>'+ref+'<h3>03D　/　模型同角度投影</h3>'+view:('<main>'+ref+view+'</main>')
 }
 const html=(content,caption)=>`<!DOCTYPE html><meta charset="utf-8"><style>
 *{box-sizing:border-box}body{margin:0;background:#f7f3f1;color:#423237;font:18px "Segoe UI","Microsoft YaHei",sans-serif;padding:34px}
 header,main{display:flex;align-items:center;justify-content:space-between}
 header{border-bottom:1px solid #d8c9c8;padding-bottom:19px;margin-bottom:14px}
 span{font-size:16px;color:#8a5f6e;letter-spacing:.5px}strong{font-size:30px;letter-spacing:-.8px}
 h3{font-size:18px;margin:10px 0 13px;font-weight:550}div{overflow:hidden;background:#eadedb;border-radius:10px;position:relative}
 img{transform-origin:0 0;display:block}main{margin-bottom:18px}footer{font-size:15px;color:#7e5c67;margin-top:22px;line-height:1.5}
 </style><header><strong>QK100 Mk2　草莓粉</strong><span>${caption}</span></header>${content}
 <footer>参考图取自 Qwertykeys 草莓粉产品页。按外框投影对齐，灯效、屏幕内容和布光为本地模拟。</footer>`
 const tw=html('<main style="margin-bottom:0"><h3 style="width:820px">官方草莓粉</h3><h3 style="width:820px">模型同角度投影</h3></main>'+row(samples[0])+row(samples[1]),'金属、镜片与灯窗　/　02')
 const ww=html(row(samples[2],true).replace('03D　/　',''),'整机　/　02')
 for(const [tag,str,W] of [['Compare',tw,1728],['Overview',ww,1368]]){
  const f=path.join(work,tag+'.html')
  fs.writeFileSync(f,str)
  await p.setViewportSize({width:W,height:500})
  await p.goto(local(f))
  await p.evaluate(()=>Promise.all(Array.from(document.images).map(im=>im.decode())))
  await p.screenshot({path:path.join(output,'QK100Mk2-'+tag+'.png'),fullPage:true})
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})