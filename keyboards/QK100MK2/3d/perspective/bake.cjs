// Bake the approved, offline edition, retaining the WebGL shadow field and z-testing
// each independent cap, slider and stabilizer against the immobile housing.
const fs=require('fs'),path=require('path'),url=require('url'),crypto=require('crypto')
const {execFileSync}=require('child_process'),{chromium}=require('playwright')
const root=path.resolve(__dirname,'../../../../../..'),name=process.argv[2]||'stock-pink'
const raw=path.resolve(process.argv[3]),dest=path.resolve(raw,'../builds',name,'baked')
const order=path.join(root,'KeycapPet/src/three/bake/order.py')
const pbt={'silver-supernova':'nova','silver-skyline':'skyline','silver-hose':'hose'}[name]
if(!pbt&&!['stock-pink','ancore-light','stock-blue','stock-silver'].includes(name))throw Error(name)
const file=path.resolve(raw,pbt==='hose'?'../Hose.html':pbt?'../QK100.html':'../Studio.html')
const poses=['typing','top','front','left','rear']
const hash=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')
function prepare({pose,quick}){
 const a=study,r=a.renderer,scene=a.scene,W=1680,H=720
 const cam=a.cameraFor(pose,W/H)
 const container=a.caps.parent
 if(!!cam.isOrthographicCamera!==(pose==='top')||cam.userData.lamps.length!==5)throw Error('Incorrect lens or lights')
 // Hold the factory lighting at a common clock. Exclude the studio floor.
 for(const o of scene.children)if(o.isMesh&&o.material.isShadowMaterial)o.visible=false
 const sections=[],keys=new Map(),fixed=[],colors={}
 const Basic=a.parts['display.active'].material.constructor
 const flat=(color)=>new Basic({color,toneMapped:false})
 const block=new Basic({colorWrite:false,side:2,depthWrite:true})
 function height(red){
  const mat=flat(0)
  mat.customProgramCacheKey=()=>'fixedMask'+red
  mat.onBeforeCompile=s=>{
   s.vertexShader='varying float worldZ;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nworldZ=(modelMatrix*vec4(position,1.)).z;')
   s.fragmentShader='varying float worldZ;\n'+s.fragmentShader.replace('#include <colorspace_fragment>', 'gl_FragColor=vec4('+red+'.0,(worldZ+10.)*12./255.,0.,1.);')
  }
  return mat
 }
 const Zero=flat(0),One=height(1),shell=flat(0xe0e0e0)
 const V=cam.position.constructor
 function encode(isStem){
  const mat=flat(0xffffff)
  mat.customProgramCacheKey=()=>isStem?'sliderMask':'skirtMask'
  mat.onBeforeCompile=s=>{
   s.vertexShader='varying vec2 region;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nregion=vec2(position.z,normal.z);')
   s.fragmentShader='varying vec2 region;\n'+s.fragmentShader.replace('#include <colorspace_fragment>',
    'gl_FragColor=vec4((region.x+10.)*12./255., (1.-region.y)*110./255., '+(isStem?'1.':'0.')+', 1.);')
  }
  return mat
 }
 const stem=encode(true),skirt=encode(false)
 for(const k of a.caps.children){
  const col=(keys.size+1)*0x010101
  const slot={code:k.name,cap:k,slide:a.mechanism.units[k.name].moving,frames:[],flat:flat(col),rect:[W,H,0,0]}
  keys.set(k.name,slot);colors[col.toString(16).padStart(6,'0')]=k.name
 }
 container.traverse(o=>{
  if(!o.isMesh)return
  const role=o.userData.role
  const entry={o,orig:o.material,order:o.renderOrder,part:role==='key'||role==='stem'?keys.get(o.userData.key):null,role}
  if(!entry.part)fixed.push(entry)
  sections.push(entry)
 })
 const v=new V(),down=new V(0,0,-3.6)
 scene.updateMatrixWorld(true)
 const M=cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse)
 const row=i=>[0,4,8,12].map(j=>M.elements[i+j]),q=row(3)
 const matrix=[row(0).map((n,j)=>(n+q[j])*W/2),row(1).map((n,j)=>(q[j]-n)*H/2),q]
 function screen(x,y,z){
  v.set(x,y,z).applyMatrix4(M)
  return [(v.x+1)*W/2,(1-v.y)*H/2]
 }
 // Bound every moving vertex at both ends of its real travel. The projection
 // of a segment remains a segment while it is in front of the near plane.
 const point=new V()
 for(const {o,part} of sections){
  if(!part)continue
  const pos=o.geometry.getAttribute('position'),rc=part.rect
  for(let i=0;i<pos.count;i++){
   point.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
   for(const z of [point.z,point.z+down.z]){
    const [x,y]=screen(point.x,point.y,z)
    rc[0]=Math.min(rc[0],x);rc[1]=Math.min(rc[1],y)
    rc[2]=Math.max(rc[2],x);rc[3]=Math.max(rc[3],y)
   }
  }
 }
 const batches=[],list=[...keys.values()]
 for(const k of list){
  k.rect=k.rect.map((x,i)=>i<2?Math.floor(x)-2:Math.ceil(x)+2)
  k.depth=-k.cap.getWorldPosition(new V()).applyMatrix4(cam.matrixWorldInverse).z
  if(k.rect[0]<0||k.rect[2]>W||k.rect[1]<0||k.rect[3]>H)throw Error(k.code+' outside '+k.rect)
 }
 list.sort((l,m)=>m.depth-l.depth||l.code.localeCompare(m.code))
 for(const k of list){
  const [x,y,X,Y]=k.rect
  let g=batches.find(b=>b.every(({rect:t})=>t[0]>=X||t[1]>=Y||t[2]<=x||t[3]<=y))
  if(!g){g=[];batches.push(g)}g.push(k)
 }
 const image=(w,h)=>{
  const c=document.createElement('canvas')
  c.width=w;c.height=h
  const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingQuality='high';return g
 }
 const ctx=image(W,H),aux=image(W,H)
 const png=ctx=>ctx.canvas.toDataURL().split(',')[1]
 r.setDrawingBufferSize(W,H,1.5);r.setClearColor(0,0)
 const draw=(g=ctx)=>{r.render(scene,cam);g.clearRect(0,0,W,H);g.drawImage(r.domElement,0,0,W,H)}
 function move(only,step=0){
  for(const k of list){
   k.cap.visible=k.slide.visible=!only||only.includes(k)
   k.cap.position.z=k.slide.position.z=-step*.6
  }
 }
 function change(mode){
  for(const {o,orig,role,part,order} of sections){
   o.renderOrder=order;o.material=orig
   if(mode==='ids')o.material=part?part.flat:shell
   if(mode==='plate')o.material=role==='switch'||role==='plate'||role==='wire'?One:Zero
   if(mode==='color'||mode==='mask'){
    if(!part){o.renderOrder=-100;o.material=block}
    else if(mode==='mask')o.material=role==='stem'?stem:skirt
   }
  }
 }
 const dump={}
 move(null);r.shadowMap.needsUpdate=true;draw();dump.rest=png(ctx)
 if(quick){window.baker={dump};return {pose,projection:cam.type,matrix,...cam.userData}}
 change('ids');draw();dump.ids=png(ctx)
 move([]);change('plate');draw();dump.plate=png(ctx)
 change('case');draw();dump.case=png(ctx)
 // All the pattern frames are rendered behind the key layer. Reuse the
 // released shader and physical cover, including the individual LED bleed.
 const codes=a.layout.keys.map(k=>k.code).filter(s=>/^(Key[A-Z]|Digit\d|Numpad\d|Arrow\w+|Space|Enter|NumpadEnter)$/.test(s))
 const corners=[]
 for(const x of [317.55,330.1])for(const y of [-96,-84.32])for(const z of [-1.02,-.35])corners.push(screen(x,y,z))
 const px=Math.floor(Math.min(...corners.map(c=>c[0])))-2,py=Math.floor(Math.min(...corners.map(c=>c[1])))-2
 const pw=Math.ceil(Math.max(...corners.map(c=>c[0])))-px+2,ph=Math.ceil(Math.max(...corners.map(c=>c[1])))-py+2
 const panel=pose==='rear'?undefined:{x:px,y:py,width:pw,height:ph,codes}
 function glyphs(){
  change('case');move([])
  const out=image(pw,ph*codes.length)
  const {dots,hot}=a.parts['grid.cover'].material.userData
  const chips=Array.from({length:25},(_,i)=>a.parts['pixel.'+i].material)
  // Confine expensive plate draws to a small rectangle and preserve the shadow pass.
  const cache=chips.map(m=>m.color.clone())
  const dark=0x473a43,red=0xff3627
  const viewport=r.getDrawingBufferSize(new cam.position.constructor().set(0,0,0))
  const k=1.5
  r.setScissor(px,H-py-ph,pw,ph);r.setScissorTest(true)
  for(const [j,code] of codes.entries()){
   hot.value=1
   const glyph=window.glyphForBake(code)
   chips.forEach((m,i)=>{const on=glyph[Math.floor(i/5)]&(16>>(i%5));m.color.setHex(on?red:dark);dots.value[i]=on?1:0})
   r.render(scene,cam)
   out.drawImage(r.domElement,px*k,py*k,pw*k,ph*k,0,ph*j,pw,ph)
  }
  r.setScissorTest(false);hot.value=0;dots.value.fill(1)
  chips.forEach((m,i)=>m.color.copy(cache[i]))
  return png(out)
 }
 const images=[]
 function record(step){
  for(const batch of batches){
   move(batch,step)
   change('color');draw();change('mask');draw(aux)
   for(const k of batch){
    const [X,Y,u,v]=k.rect,w=u-X,h=v-Y,src=ctx.getImageData(X,Y,w,h).data
    let l=w,b=h,t=-1,o=-1
    for(let i=0;i<h;i++)for(let j=0;j<w;j++)if(src[4*(i*w+j)+3]>0){
     l=Math.min(l,j);b=Math.min(b,i);t=Math.max(t,j);o=Math.max(o,i)
    }
    if(t<l){k.frames[step]=null;continue}
    const x=X+l,y=Y+b,ww=t-l+1,hh=o-b+1
    const tile={x,y,w:ww,h:hh,c:ctx.getImageData(x,y,ww,hh),m:aux.getImageData(x,y,ww,hh)}
    images.push(tile);k.frames[step]=tile
   }
  }
 }
 function pack(){
  images.sort((a,b)=>b.h-a.h)
  const aw=2048
  let x=1,y=1,line=0
  for(const it of images){
   if(x+it.w+1>aw){x=1;y+=line+2;line=0}
   it.sx=x;it.sy=y;x+=it.w+2;line=Math.max(line,it.h)
  }
  const atlas=image(aw,y+line+1),mask=image(aw,y+line+1)
  for(const it of images){atlas.putImageData(it.c,it.sx,it.sy);mask.putImageData(it.m,it.sx,it.sy)}
  const keys=list.map(k=>({code:k.code,frames:k.frames.some(Boolean)?k.frames.map(t=>t?[t.sx,t.sy,t.w,t.h,t.x,t.y]:[0,0,1,1,0,0]):[]}))
  return {atlas:png(atlas),mask:png(mask),view:{version:1,width:W,height:H,keys,panel}}
 }
 window.baker={dump,record,pack,glyphs}
 return {width:W,height:H,matrix,projection:cam.type,plateHeight:true,fov:cam.fov,...cam.userData,colors,pose,batches:batches.length,keys:list.map(({code,depth,rect})=>({code,depth,rect}))}
}
async function bake(){
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 try{
  const glyphSource=fs.readFileSync(path.join(__dirname,'../edition3/surfaces.js'),'utf8').split('const glyphs=')[1]
  const schedule=process.argv.slice(4)
  for(const pose of schedule.length?schedule:poses){
   const dir=path.join(dest,pose),extra=path.join(raw,name,pose)
   for(const d of [dir,extra])fs.mkdirSync(d,{recursive:true})
   const png=(d,f,data)=>fs.writeFileSync(path.join(d,f+'.png'),Buffer.from(data,'base64'))
   const errors=[]
   const p=await browser.newPage({viewport:{width:1380,height:900},offline:true})
   p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)});p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,280))})
   await p.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
   await p.goto(url.pathToFileURL(file).href+'#'+(pbt||name))
   await p.waitForFunction(()=>window.study,null,{polling:100,timeout:45000})
   await p.addScriptTag({content:'(()=>{const glyphs='+glyphSource.replace('export function glyph','function glyph')+'\nwindow.glyphForBake=glyph})()'})
   if(pbt){
    const picked=(pbt==='hose'?require('../hose09/fit.json'):require('../pbt06/fit.json'))[pbt]
    const check=await p.evaluate(picked=>study.caps.children.length===100&&study.parts.frame.material.metalness===.92&&study.caps.children.every(k=>{
     const m=k.children[0].material
     return k.userData.printId===picked[k.name].art&&k.userData.fitRow===picked[k.name].fitRow&&m.name.startsWith('pbt-dye-sub/')&&!m.clearcoat&&!m.metalness&&m.roughness===.565
    }),picked)
    if(!check)throw Error('Incorrect keyset, PBT or case '+pbt)
   }
   const meta=await p.evaluate(prepare,{pose,quick:!!process.env.PREVIEW})
   meta.sha256=hash
   for(const f of ['geometry','camera'])fs.writeFileSync(path.join(extra,f+'.json'),JSON.stringify(meta))
   for(const [key,data] of Object.entries(await p.evaluate(()=>baker.dump)))png(key==='case'?dir:extra,key,data)
   console.log(pose,meta.projection,meta.batches||'proof')
   if(errors.length)throw Error(errors.join('\n'))
   if(process.env.PREVIEW){await p.close();continue}
   if(pose!=='rear')png(dir,'panel',await p.evaluate(()=>baker.glyphs()))
   for(let step=0;step<=6;step++)await p.evaluate(s=>baker.record(s),step)
   const {atlas,mask,view}=await p.evaluate(()=>baker.pack())
   if(pose==='left')view.leftView=meta.leftView
   png(dir,'atlas',atlas);png(extra,'mask',mask)
   fs.writeFileSync(path.join(dir,'view.json'),JSON.stringify(view))
   if(errors.length)throw Error(errors.join('\n'))
   execFileSync(process.env.PYTHON||'python',[order,dir,extra])
   await p.close();console.log(name,pose,'OK')
  }
 }finally{await browser.close()}
}
bake().catch(e=>{console.error(e);process.exitCode=1})