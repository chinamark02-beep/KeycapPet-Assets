// EVO75 / Spray-coated Nova White. Retain CAD placements, switch mounts and individual print UVs.
const fs=require('fs'), path=require('path'), sharp=require('sharp'), crypto=require('crypto')
const {execFileSync}=require('child_process')
const outputs=path.resolve(__dirname,'../../../../../..'), app=path.join(outputs,'KeycapPet')
const dir=path.join(outputs,'EVO75-White','models'), kitDir=path.join(app,'library/keycaps/EVO75-Tyrian')
fs.mkdirSync(dir,{recursive:true})
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
const linear=s=>[...s.match(/../g).map(x=>parseInt(x,16)/255).map(c=>c<=.04045?c/12.92:((c+.055)/1.055)**2.4),1]
const recipe={
 'anod':['f0f0ee',0,.56,'Powder | Nova crown'],
 'base.bottom':['f0f0ee',0,.56,'Powder | Nova waist'],
 'matrixCover':['9f312d',.52,.35],matrix:['471517',.06,.52],
 bright:['ad2724',.62,.30],brushed:['d5d6d6',.72,.32],chrome:['eeeeee',.87,.23],
 halo:['480d11',.15,.32],violet:['a19e9b',.73,.285,'Steel | button socket'],
 engraving:['9d342f',.54,.344],light:['441316',.10,.35],
 'brushed.bottom':['b4322b',.48,.33],'chrome.bottom':['babbbd',.68,.31],
 'rubber.bottom':['cacac8',.0,.57],'sole.bottom':['d5d5d4',.0,.56],
 'mirror.bottom':['ffffff',.982,.70]
}
function pack(j,parts){
 const payload=[];let n=0
 for(let i=0;i<parts.length;i++){
  const b=parts[i],pad=Buffer.alloc((4-b.length%4)%4)
  j.bufferViews[i].byteOffset=n;j.bufferViews[i].byteLength=b.length
  payload.push(b,pad);n+=b.length+pad.length
 }
 j.buffers[0].byteLength=n
 const s=Buffer.from(JSON.stringify(j)),data=Buffer.concat([s,Buffer.alloc((4-s.length%4)%4,32)])
 const head=new Uint32Array([0x46546c67,2,28+data.length+n,data.length,0x4e4f534a])
 return Buffer.concat([Buffer.from(head.buffer),data,Buffer.from(new Uint32Array([n,0x004e4942]).buffer),...payload])
}
async function coating(j,chunks){
 let state=76311;const rand=()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/4294967296)
 const w=512,r=Buffer.alloc(3*w*w),a=Buffer.alloc(3*w*w)
 for(let i=0;i<r.length;i+=3){
  const x=(rand()+rand()-1)*.14,y=(rand()+rand()-1)*.14
  r[i]=255;r[i+1]=198+(rand()+rand()-1)*34;r[i+2]=0
  a[i]=Math.round(127.5*(1+x));a[i+1]=Math.round(127.5*(1+y));a[i+2]=Math.round(127.5*(1+Math.sqrt(1-x*x-y*y)))
 }
 async function texture(buf){
  const png=await sharp(buf,{raw:{width:w,height:w,channels:3}}).png().toBuffer()
  const bufferView=chunks.length;chunks.push(png);j.bufferViews.push({buffer:0})
  const source=j.images.push({bufferView,mimeType:'image/png'})-1
  return j.textures.push({source,sampler:0})-1
 }
 const rough=await texture(r),normal=await texture(a)
 for(const m of j.materials){
  const data=recipe[m.name];if(!data)continue
  const [hex,metallicFactor,roughnessFactor,name]=data
  Object.assign(m.pbrMetallicRoughness,{baseColorFactor:linear(hex),metallicFactor,roughnessFactor})
  if(name)m.name=name
  if(m.name.startsWith('Powder |')){
   m.pbrMetallicRoughness.metallicRoughnessTexture={index:rough}
   m.normalTexture={index:normal,scale:.53}
   m.extensions={KHR_materials_specular:{specularFactor:.66}}
  }
 }
 // Reuse the laser legend coverage only. Neutral silver has no colour tint.
 const weight=j.materials.find(m=>m.name==='mirror.bottom').pbrMetallicRoughness
 const image=j.images[j.textures[weight.baseColorTexture.index].source].bufferView
 const data=await sharp(chunks[image]).removeAlpha().raw().toBuffer({resolveWithObject:true})
 const {width,height}=data.info
 for(let i=0;i<data.data.length;i+=3) {
  const etch=Math.min(1,Math.max(0,(data.data[i]-69)/60))
  const gray=Math.round(108+etch*66)
  data.data.fill(gray,i,i+3)
 }
 chunks[image]=await sharp(data.data,{raw:{width,height,channels:3}}).png().toBuffer()
 const reassign=(node,material)=>{
  const n=j.nodes.find(n=>n.name===node),i=j.materials.findIndex(m=>m.name===material)
  if(!n||i<0)throw new Error(node)
  j.meshes[n.mesh].primitives[0].material=i
 }
 for(const n of j.nodes){
  if(n.name.startsWith('04.stud.'))reassign(n.name,'brushed')
  n.name=n.name.replaceAll('Anodized Ice Blue','Spray-coated Nova White').replaceAll('Ice Blue','Nova White')
 }
 reassign('04.plunger','bright')
}
async function make(sky){
 const src=path.join(outputs,'BlueStudio/models/EVO75-'+(sky?'skyline':'ice')+'.glb')
 const b=fs.readFileSync(src),n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n)),bin=b.subarray(28+n)
 const chunks=j.bufferViews.map(v=>bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength))
 const title='EVO75-Nova-'+(sky?'Skyline':'Stock')
 j.asset.generator='KeycapPet / '+title
 await coating(j,chunks)
 const base=JSON.parse(fs.readFileSync(path.join(kitDir,'kit.json'),'utf8'))
 const keys={}
 for(const k of base.keys){
  const o=j.nodes.find(m=>m.extras?.role==='key'&&m.name===k.id)
  const m=j.materials[j.meshes[o.mesh].primitives[0].material],p=m.pbrMetallicRoughness
  if(!sky){
   const accent=['Enter','Delete'].includes(k.id)
   const alpha=k.line>0&&k.line<5&&/^(Digit.|Key.|Bracket.*|Backquote|Minus|Equal|Backslash|Semicolon|Quote|Comma|Period|Slash)$/.test(k.id)
   const tone=accent?'red':(alpha||k.id==='Space')?'milk':'grey'
   const fill={red:'ad302f',milk:'f7f6f5',grey:'b9b9b8'}[tone],ink=accent?'fff5ed':'c32929'
   m.name='pbt-dye-sub/'+tone+'/'+k.id
   if(k.art){
    const v=j.images[j.textures[p.baseColorTexture.index].source].bufferView
    const box=await sharp(chunks[v]).metadata()
    const svg=fs.readFileSync(path.join(kitDir,'2d',k.art),'utf8').replace(/fill="#[0-9a-f]{6}"/gi,'fill="#'+ink+'"')
    if(!svg.includes('fill="#'+ink+'"'))throw Error(k.id)
    const png=execFileSync(path.join(app,'vendor/resvg/resvg.exe'),['--skip-system-fonts','--resources-dir',path.join(kitDir,'2d','art'),'-w',String(Math.round(box.width*15/16)),'-','-c'],{input:svg,windowsHide:true})
    const a=await sharp(png).metadata()
    chunks[v]=await sharp({create:{width:box.width,height:box.height,channels:4,background:'#'+fill}}).composite([{input:png,left:Math.floor((box.width-a.width)/2),top:Math.floor((box.height-a.height)/2)}]).png().toBuffer()
   }else p.baseColorFactor=linear(fill)
  }
  keys[k.id]=m.name
 }
 const glb=pack(j,chunks)
 fs.writeFileSync(path.join(dir,title+'.glb'),glb)
 fs.writeFileSync(path.join(__dirname,title+'.json'),JSON.stringify({title,base:sha(b),model:sha(glb),keys,recipe},null,2))
 console.log(title,glb.length,Object.keys(keys).length)
}
module.exports={outputs,dir,sha,linear,pack,coating}
if(require.main===module)make(true).then(()=>make(false)).catch(e=>{console.error(e);process.exitCode=1})
