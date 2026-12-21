// Produce a self-contained Y-up glTF 2.0 model. The offline studio page is authoritative
// for the case, switch gear and display. Mounted caps retain the source GLB's original bytes.
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url')
const {execFileSync}=require('child_process'),{chromium}=require('playwright')
const sha=b=>require('crypto').createHash('sha256').update(b).digest('hex')
const insist=(ok,msg)=>{if(!ok)throw Error(msg)}
const cli=process.argv.slice(2)
if(cli.length<2)throw Error('node export.cjs <QK100.html> <assembly.glb> [optional proof.png] [mounted.glb] [URL hash]')
const [html,out,shot,input=path.join(__dirname,'assembled/qk100mk2-yakeylt.glb'),hash='']=cli
const pad=(b,byte=0)=>Buffer.concat([b,Buffer.alloc((-b.length)&3,byte)])
function readGLB(b){
 insist(b.readUInt32LE(0)===0x46546c67&&b.readUInt32LE(4)===2&&b.readUInt32LE(8)===b.length,'invalid glTF header')
 const end=20+b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,end))
 insist(b.readUInt32LE(end+4)===0x004e4942&&doc.buffers.length===1,'expected one BIN chunk')
 return {doc,bin:b.subarray(end+8,end+8+doc.buffers[0].byteLength)}
}
function writeGLB(doc,bin){
 const json=pad(Buffer.from(JSON.stringify(doc)),32),data=pad(bin)
 const head=Buffer.alloc(20),chunk=Buffer.alloc(8)
 head.write('glTF');head.writeUInt32LE(2,4);head.writeUInt32LE(28+json.length+data.length,8)
 head.writeUInt32LE(json.length,12);head.write('JSON',16)
 chunk.writeUInt32LE(data.length);chunk.write('BIN\0',4)
 return Buffer.concat([head,json,chunk,data])
}
function join(shell,caps,scene){
 const {doc:a,bin:b}=readGLB(shell),{doc:c,bin:d}=readGLB(caps)
 const size=pad(b).length,first=a.scenes[a.scene].nodes[0]
 const offsets={}
 for(const k of ['accessors','bufferViews','textures','images','samplers','meshes','nodes','materials']){
  offsets[k]=a[k]?.length||0
  ;(a[k]??=[]).push(...(c[k]||[]))
 }
 for(const x of c.bufferViews)x.byteOffset=(x.byteOffset||0)+size
 for(const x of c.accessors)x.bufferView+=offsets.bufferViews
 for(const x of c.textures){x.sampler+=offsets.samplers;x.source+=offsets.images}
 for(const x of c.images)x.bufferView+=offsets.bufferViews
 for(const m of c.materials){
  const p=m.pbrMetallicRoughness
  insist(p.metallicFactor===0&&m.normalTexture.texCoord===1&&p.metallicRoughnessTexture.texCoord===1,'PBT map mismatch')
  for(const t of [p.baseColorTexture,p.metallicRoughnessTexture,m.normalTexture])if(t)t.index+=offsets.textures
 }
 for(const mesh of c.meshes)for(const p of mesh.primitives){
  p.material+=offsets.materials
  if(p.indices!=null)p.indices+=offsets.accessors
  for(const k of Object.keys(p.attributes))p.attributes[k]+=offsets.accessors
 }
 const seen=new Set()
 for(const n of c.nodes){
  if(n.children)n.children=n.children.map(i=>i+offsets.nodes)
  if(n.mesh==null)continue
  n.mesh+=offsets.meshes
  const key=scene.positions[n.extras.id]
  insist(key&&!seen.has(n.extras.id)&&n.extras.sourceId===key.printId&&n.extras.row===key.fitRow,'keycap source mismatch '+n.name)
  insist(Math.hypot(n.translation[0]*1000-key.x,n.translation[2]*1000+key.y)<.001,'key position mismatch '+n.name)
  seen.add(n.extras.id)
 }
 insist(seen.size===100,'expected 100 physical keys')
 const sc=c.scenes[c.scene],group=a.nodes[sc.nodes[0]+offsets.nodes]
 // Source -Z faces the function keys. The Three.js assembly maps +Y to +Z
 // and lowers cap skirts by 1.1 mm relative to the deck datum.
 Object.assign(group,{name:'Keycaps / '+sc.name,scale:[1000,1000,1000],rotation:[Math.SQRT1_2,0,0,Math.SQRT1_2],translation:[0,0,-1.1],extras:sc.extras})
 a.nodes[first].children.push(sc.nodes[0]+offsets.nodes)
 a.scenes[a.scene].name=sc.name+' / Strawberry Pink'
 a.asset.extras={...c.asset.extras,assembly:'QK100 Mk2 / Strawberry Pink',mountedSHA256:sha(caps),unit:'metre',studio:'Static display, PBR materials. Live lighting, shader effects and key travel are in the companion HTML.'}
 a.extensionsUsed=[...new Set([...(a.extensionsUsed||[]),...(c.extensionsUsed||[])])]
 a.buffers[0].byteLength=size+d.length
 const result=writeGLB(a,Buffer.concat([pad(b),d]))
 const reread=readGLB(result)
 insist(reread.bin.subarray(size).equals(d),'embedded cap geometry or artwork changed')
 for(const img of reread.doc.images){
  const v=a.bufferViews[img.bufferView]
  insist(img.mimeType==='image/png'&&reread.bin.readUInt32BE(v.byteOffset||0)===0x89504e47,'missing embedded PNG')
 }
 return result
}
function bundle(){
 const tool=(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(fs.existsSync)||'esbuild'
 const source="export {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';export {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';export {Box3,Vector3,DataTexture,RepeatWrapping,LinearMipmapLinearFilter,LinearFilter} from 'three';"
 return execFileSync(tool,['--bundle','--global-name=Transfer','--minify','--target=es2021'],{cwd:__dirname,input:source,maxBuffer:8000000,encoding:'utf8',windowsHide:true})
}
async function exportCase(){
 const {Box3,Vector3,DataTexture,RepeatWrapping,LinearMipmapLinearFilter,LinearFilter,GLTFExporter}=Transfer
 const {caps,parts}=study,main=caps.parent,positions={}
 parts.frame.material.name='Strawberry Pink / shell'
 // Compare each decoded PNG to the live model. Pixel hashes are checks only.
 window.expectedMarks=caps.children.filter(k=>k.children[0].material.map).length
 window.liveCaps=new Map()
 window.textureHash=img=>{
  if(!img)return null
  const c=document.createElement('canvas');c.width=img.width;c.height=img.height
  const g=c.getContext('2d',{willReadFrequently:true})
  g.drawImage(img,0,0)
  const pixels=new Uint32Array(g.getImageData(0,0,c.width,c.height).data.buffer)
  let hash=2166136261
  for(let i=0;i<pixels.length;i++)hash=Math.imul(hash^pixels[i],16777619)
  return hash
 }
 window.materialSignature=m=>[m.metalness,m.roughness,m.normalScale.x,...['map','normalMap','roughnessMap'].map(k=>window.textureHash(m[k]?.image))].join('/')
 if(parts.frame.material.metalness!==.31||caps.children.length!==100)throw Error('expected full pink keyboard')
 for(const key of caps.children){
  if(!key.visible||key.position.z!==0)throw Error('key is hidden or pressed')
  window.liveCaps.set(key.name,{geometry:key.children[0].geometry,maps:window.materialSignature(key.children[0].material)})
  positions[key.name]={x:key.position.x,y:key.position.y,printId:key.userData.printId,fitRow:key.userData.fitRow}
 }
 // Convert the procedural single-channel rear relief to a periodic normal map.
 function rearNormal(m){
  const {width:w,height:h,data}=m.bumpMap.image
  const height=(i,j)=>data[((i+w)%w)+w*((j+h)%h)]/255
  const rgb=new Uint8Array(w*h*4)
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const dx=height(x+1,y)-height(x-1,y),dy=height(x,y+1)-height(x,y-1)
   const normal=new Vector3(-dx*3.5,-dy*3.5,1).normalize()
   rgb.set([...normal.toArray().map(v=>Math.round(127.5+127.5*v)),255],4*(y*w+x))
  }
  const map=new DataTexture(rgb,w,h)
  map.wrapS=map.wrapT=RepeatWrapping;map.generateMipmaps=true
  map.minFilter=LinearMipmapLinearFilter;map.magFilter=LinearFilter;map.needsUpdate=true
  m.bumpScale=1;m.bumpMap=null;m.normalMap=map
 }
 main.remove(caps)
 main.name='QK100 Mk2 / Strawberry Pink'
 main.traverse(o=>{
  // The web renderer stores live references under orig, which do not belong in JSON.
  const {role,key}=o.userData
  o.userData={role,key}
  if(!o.isMesh)return
  const m=o.material
  m.name||=role+' / '+o.name
  m.userData={}
  if(m.bumpMap)rearNormal(m)
 })
 main.scale.setScalar(.001)
 main.rotation.x=(7-90)*Math.PI/180
 main.updateMatrixWorld(true)
 const bounds=new Box3().setFromObject(main,true)
 const center=bounds.getCenter(new Vector3())
 main.position.set(-center.x,-bounds.min.y,-center.z)
 main.updateMatrixWorld(true)
 const raw=await new GLTFExporter().parseAsync(main,{binary:true,onlyVisible:true,trs:true})
 const bytes=new Uint8Array(raw)
 for(let i=0;i<bytes.length;i+=196608){
  let s=''
  for(let j=i;j<Math.min(i+196608,bytes.length);j+=16384)s+=String.fromCharCode(...bytes.subarray(j,j+16384))
  await window.saveChunk(btoa(s))
 }
 return {positions}
}
async function reopen(){
 const {GLTFLoader,Box3,Vector3}=Transfer
 const raw=Uint8Array.from(atob(window.modelBytes),c=>c.charCodeAt(0))
 window.modelBytes=''
 const loaded=await new GLTFLoader().parseAsync(raw.buffer,'')
 const root=loaded.scene.children[0],bounds=new Box3().setFromObject(root,true)
 const size=bounds.getSize(new Vector3()).multiplyScalar(1000)
 let maxDeviationMM=0
 const counts={meshes:0,keys:0,marks:0,display:0,dots:0,bars:0,switches:0,pink:false}
 root.traverse(o=>{
  if(!o.isMesh)return
  counts.meshes++
  const m=o.material,u=o.userData
  o.receiveShadow=true;o.castShadow=!m.transparent
  if(u.role==='display'&&m.map?.image)counts.display++
  if(u.role==='emitter')counts.dots++
  if(u.role==='lamp')counts.bars++
  if(u.role==='stem'&&u.key&&o.name.endsWith('cross'))counts.switches++
  if(m.name==='Strawberry Pink / shell'&&m.metalness===.31)counts.pink=true
  if(!u.id)return
  const p=o.getWorldPosition(new Vector3())
  if(!m.normalMap?.image||!m.roughnessMap?.image||m.metalness!==0||!Number.isFinite(p.x+p.y+p.z))throw Error('key '+o.name)
  const source=window.liveCaps.get(u.id)
  if(source.maps!==window.materialSignature(m))throw Error('diffuse, grain or finish changed at '+u.id+' '+source.maps+' '+window.materialSignature(m))
  const geom=o.geometry
  const pos=geom.getAttribute('position'),live=source.geometry.getAttribute('position')
  if(pos.count!==live.count)throw Error('vertex count changed at '+u.id)
  for(let i=0;i<pos.count;i++){
   maxDeviationMM=Math.max(maxDeviationMM,Math.abs(live.getX(i)-1000*pos.getX(i)),Math.abs(live.getY(i)+1000*pos.getZ(i)),Math.abs(live.getZ(i)+1.1-1000*pos.getY(i)))
  }
  if(m.map?.image&&(u.art||u.frontArt))counts.marks++
  counts.keys++
 })
 if(counts.keys!==100||counts.marks!==window.expectedMarks||counts.display!==1||counts.dots!==25||counts.bars!==9||!counts.pink||counts.switches!==100||size.x<410||size.x>420||Math.abs(bounds.min.y)>1e-5)throw Error(JSON.stringify({counts,size,min:bounds.min}))
 // Render only the decoded GLB with the page's photographic rig, no source objects.
 if(!(maxDeviationMM<.001))throw Error('geometry differs by '+maxDeviationMM+' mm')
 const original=study.parts.frame.parent
 if(original)study.scene.remove(original)
 root.scale.setScalar(1);root.rotation.set(0,0,0);root.position.set(0,0,0)
 study.scene.add(root)
 const renderer=study.renderer,c=study.cameraFor('typing',2.45)
 renderer.setDrawingBufferSize(1568,640,1)
 // Custom highlight roll-off lives in the web shaders. Adjust the rig for
 // this PBR readback only, leaving the model's albedo untouched.
 study.scene.traverse(o=>{if(o.isLight)o.intensity*=.69})
 renderer.shadowMap.needsUpdate=true
 renderer.render(study.scene,c)
 return {counts,matchedKeycapMaterialMaps:100,maxDeviationMM,dimensionsMm:size.toArray().map(x=>+x.toFixed(3)),proof:renderer.domElement.toDataURL('image/png').split(',')[1]}
}
async function run(){
 const mounted=fs.readFileSync(input);insist(fs.readFileSync(html,"utf8").includes(mounted.toString("base64")),"mounted GLB and HTML differ, rebuild the preview first"); const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking','--allow-file-access-from-files']})
 try{
  const page=await browser.newPage({offline:true,viewport:{width:900,height:500}})
  await page.addInitScript(()=>{window.requestAnimationFrame=()=>0;performance.now=()=>1240})
  page.on('pageerror',e=>console.error(e.message))
  await page.goto(pathToFileURL(path.resolve(html)).href+(hash?'#'+hash:''))
  await page.waitForFunction(()=>!!window.study,null,{polling:150,timeout:85000})
  await page.addScriptTag({content:bundle()})
  const chunks=[]
  await page.exposeFunction('saveChunk',s=>{chunks.push(Buffer.from(s,'base64'))})
  const scene=await page.evaluate(exportCase)
  const bytes=join(Buffer.concat(chunks),mounted,scene)
  await page.evaluate(()=>{window.modelBytes=''})
  for(let i=0;i<bytes.length;i+=786432)await page.evaluate(s=>{window.modelBytes+=s},bytes.subarray(i,i+786432).toString('base64'))
  const {proof,...report}=await page.evaluate(reopen)
  fs.writeFileSync(out,bytes)
  if(shot)fs.writeFileSync(shot,Buffer.from(proof,'base64'))
  console.log(JSON.stringify({...report,bytes:bytes.length,sha256:sha(bytes),matchedMountedBinary:true}))
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
