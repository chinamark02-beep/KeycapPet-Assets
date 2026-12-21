// Assemble EVO75 OEM ANSI colours without touching the validated geometry or UVs.
// Run with node series.cjs [destination] [slug...].
const fs=require('fs'),path=require('path'),crypto=require('crypto'),sharp=require('sharp')
const {execFileSync}=require('child_process')
const base=path.resolve(__dirname,'../../../../../..')
const kitPath=path.join(base,'KeycapPet/library/keycaps/EVO75-Tyrian')
const out=path.resolve(process.argv[2]||path.join(base,'../work/series/evo'))
const resvg=path.join(base,'KeycapPet/vendor/resvg/resvg.exe')
const kit=JSON.parse(fs.readFileSync(path.join(kitPath,'kit.json'),'utf8'))
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
const variants={
 basalt:{name:'Basalt Grey',cn:'阳极灰',input:'EVO75-Basalt-04/EVO75-Basalt.glb'},
 tyrian:{name:'Tyrian',cn:'阳极紫',input:'EVO75-Studio/EVO75-Tyrian.glb'},
 ice:{name:'Ice Blue',cn:'冰蓝',shell:'b1d0e0',base:'a6c6d8',vent:'eac1ca',rim:'e6edf5',button:'edcbd7',star:'cbd7dc',slider:'e2bbc9',side:'b6cad7',
  colors:{rose:['f4dfe8','61442f'],blue:['dbe0ec','61442f'],cream:['f7f4ed','634632']}},
 light:{name:'First Light',cn:'暖银',shell:'c9bfb8',base:'c1b5ac',vent:'f1e4d3',rim:'e8c89a',button:'efd9c6',star:'d1a974',slider:'d4b39b',side:'cdbdb0',
  colors:{sand:['d8c0ad','896548'],oat:['d7d0ca','8c6448'],porcelain:['f7f3ee','8e6445']}},
 sage:{name:'Light Sage',cn:'浅绿',shell:'bacfae',base:'b1c9a4',vent:'bf965b',rim:'e2e6dc',button:'e4bd7e',star:'c1cabe',slider:'e0b064',side:'b2c5a5',
  colors:{milk:['f1eee5','344c22'],sage:['c9dfbd','294918'],bud:['d6e4c8','2d4a1b'],pear:['e1e8d3','31471e']}},
 gold:{name:'Sand Gold',cn:'砂金',shell:'c9b3a1',base:'bfa793',vent:'d2b9a5',rim:'cfb8a4',button:'d5b88d',star:'ae917a',slider:'99765d',side:'bea58e',
  colors:{honey:['bc9b74','38281a'],cocoa:['826e61','fffbf6'],porcelain:['f5f2ed','37271f']}}
}
function group(slug,k){
 const id=k.id, arrow=id.startsWith('Arrow'),nav=['Home','PageUp','PageDown'].includes(id)
 const core=k.color==='iris'||k.color==='lilac'||id==='Backslash'
 switch(slug){
  case 'ice':
   if(['Delete','Enter','Escape','Space'].includes(id))return 'rose'
   if(['F5','F6','F7','F8'].includes(id))return 'cream'
   return core||nav||id==='Backquote'?'blue':'cream'
  case 'sage':
   if(arrow||['Enter','Escape','Delete'].includes(id))return 'milk'
   if((core||id==='Backquote')&&k.line<=2)return 'sage'
   return core&&k.line===3?'bud':'pear'
  case 'gold':
   if(arrow||['Escape','Enter'].includes(id))return 'honey'
   return core?'porcelain':'cocoa'
  case 'light':
   if(arrow||id==='Escape')return 'sand'
   return core?'porcelain':'oat'
 }
}
const fromSrgb=hex=>[...hex.match(/../g).map(s=>parseInt(s,16)/255).map(c=>c<.04045?c/12.92:((c+.055)/1.055)**2.4),1]
function glb(input){
 const raw=fs.readFileSync(input),size=raw.readUInt32LE(12)
 const json=JSON.parse(raw.subarray(20,20+size).toString())
 const bin=raw.subarray(28+size)
 const chunks=json.bufferViews.map(v=>bin.subarray(v.byteOffset,v.byteOffset+v.byteLength))
 return {raw,json,chunks}
}
function exportGlb(json,chunks){
 let offset=0
 const p=[]
 for(let [i,b] of chunks.entries()){
  let v=json.bufferViews[i]
  v.byteOffset=offset; v.byteLength=b.length
  const pad=(-b.length)&3
  offset+=b.length+pad
  p.push(b,Buffer.alloc(pad))
 }
 json.buffers[0].byteLength=offset
 let desc=Buffer.from(JSON.stringify(json))
 desc=Buffer.concat([desc,Buffer.alloc((-desc.length)&3,32)])
 const head=Buffer.alloc(20),chunk=Buffer.alloc(8)
 head.write('glTF');head.writeUInt32LE(2,4);head.writeUInt32LE(offset+desc.length+28,8)
 head.writeUInt32LE(desc.length,12);head.write('JSON',16)
 chunk.writeUInt32LE(offset,0);chunk.write('BIN\0',4)
 return Buffer.concat([head,desc,chunk,...p])
}
const printed=new Map()
async function art(k,fill,ink){
 const signature=[k.id,fill,ink].join('/')
 if(printed.has(signature))return printed.get(signature)
 const pathIn=path.join(kitPath,'2d',k.art)
 const svg=fs.readFileSync(pathIn,'utf8').replace(/fill="#[0-9a-f]{6}"/gi,'fill="#'+ink+'"')
 if(!svg.includes('fill="#'+ink+'"')||/<(image|text|foreignObject|script)/.test(svg))throw Error('legend '+k.id)
 const [x,y]=svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/).slice(1).map(Number)
 const width=x>=y?Math.max(80,Math.min(2688,Math.round(350*x/y))):350
 const symbol=execFileSync(resvg,['--skip-system-fonts','--resources-dir',path.dirname(pathIn),'-w',String(width),'-','-c'],{input:svg,windowsHide:true})
 const box=await sharp(symbol).metadata()
 const pw=Math.round(box.width*16/15),ph=Math.round(box.height*16/15)
 const bytes=await sharp({create:{width:pw,height:ph,channels:4,background:'#'+fill}}).composite([
  {input:symbol,left:Math.floor((pw-box.width)/2),top:Math.floor((ph-box.height)/2)}
 ]).png().toBuffer()
 printed.set(signature,bytes)
 return bytes
}
async function make(slug){
 const cfg=variants[slug]
 const source=cfg.input||variants.tyrian.input
 const {raw,json:j,chunks}=glb(path.join(base,source))
 const keyMap=new Map(j.nodes.filter(n=>n.extras?.role==='key').map(n=>[n.name,n]))
 const mat=n=>j.materials[j.meshes[n.mesh].primitives[0].material]
 const report={sku:cfg.name,cn:cfg.cn,source,inputSHA:sha(raw),groups:{},keys:{}}
 if(!cfg.input){
  const stages={anod:cfg.shell,'base.bottom':cfg.base,matrixCover:cfg.vent,matrix:'3a2924',foam:'262426',
   smoke:'333234',bright:cfg.button,brushed:cfg.star,chrome:cfg.rim,halo:'662123',violet:cfg.side,darkMetal:'464244',
   engraving:cfg.button,light:cfg.vent,'chrome.bottom':'adb0b1','brushed.bottom':cfg.slider,
   'shade.bottom':'262426','smoke.bottom':'201d1a','rubber.bottom':'b5b5b4','sole.bottom':'aaa9a7'}
  for(let m of j.materials){
   const p=m.pbrMetallicRoughness
   if(stages[m.name])p.baseColorFactor=fromSrgb(stages[m.name])
   if(m.name==='anod'||m.name==='base.bottom'){
    p.roughnessFactor=.37*1.22
    p.metallicFactor=.715
   }
   if(m.name==='matrixCover'||m.name==='bright'||m.name==='engraving'){
    p.metallicFactor=.6;p.roughnessFactor=.324
   }
   if(m.name==='mirror.bottom'){
    const tint=({light:'fff9f5',gold:'fff0dd',ice:'ebf6ff',sage:'f6fff0'})[slug]
    p.baseColorFactor=fromSrgb(tint)
   }
  }
  // On the rear the switch head and the socket bezel have different finishes.
  const slide=j.nodes.find(n=>n.name==='06.rear.slider')
  j.meshes[slide.mesh].primitives[0].material=j.materials.findIndex(m=>m.name==='brushed.bottom')
  for(const n of j.nodes)n.name=n.name.replace('Tyrian',cfg.name)
  j.asset.generator='KeycapPet EVO75 OEM / '+cfg.name
 }
 for(let k of kit.keys){
  const node=keyMap.get(k.id)
  if(!node)throw Error(k.id)
  const m=mat(node),pbr=m.pbrMetallicRoughness
  if(!cfg.input){
   const tone=group(slug,k),[fill,ink]=cfg.colors[tone]
   m.name='satin-polymer/'+tone+'/'+(k.art?k.id:'blank')
   if(k.art){
    const img=j.images[j.textures[pbr.baseColorTexture.index].source]
    const png=await art(k,fill,ink)
    const [a,b]=await Promise.all([sharp(png).metadata(),sharp(chunks[img.bufferView]).metadata()])
    if(a.width!==b.width||a.height!==b.height)throw Error('UV drift '+k.id)
    chunks[img.bufferView]=png
   }else pbr.baseColorFactor=fromSrgb(fill)
  }
  const tone=m.name.split('/')[1]
  report.groups[tone]=(report.groups[tone]||0)+1
  report.keys[k.id]={tone,art:k.art||null}
 }
 const binary=cfg.input?raw:exportGlb(j,chunks)
 report.fileSHA=sha(binary)
 fs.writeFileSync(path.join(out,slug+'.glb'),binary)
 fs.writeFileSync(path.join(out,slug+'.json'),JSON.stringify(report,null,2))
 console.log(slug,binary.length,report.groups)
}
;(async()=>{
 fs.mkdirSync(out,{recursive:true})
 fs.writeFileSync(path.join(out,'palette.json'),JSON.stringify(variants,null,2))
 for(const slug of process.argv.length>3?process.argv.slice(3):Object.keys(variants)) await make(slug)
})().catch(e=>{console.error(e);process.exitCode=1})
