// Assemble the coloured shell with a validated 80-key substitution. No geometry or UV edits.
const {outputs,dir,sha,linear,pack,coating}=require('./assemble.cjs')
const path=require('path'), fs=require('fs'), assert=require('node:assert/strict')
const capdir=path.join(outputs,'../work/evo-white/capfit')
const configs={
 'Baby-Yakeylt':['Baby Pink','yakeylt'],
 'Nova-Yakeylt':['Nova White','yakeylt'],
 'Eclipse-Hose':['Eclipse Grey','hose'],
 'Gold-Supernova':['Sand Gold','supernova'],
 'Nova-Calkis':['Nova White','calkis']
}
const palettes={
 'Baby Pink':{
   crown:'f1cecd', waist:'f1cecd', matrixCover:'d4a498', matrix:'744d4f',
   bright:'e8bcb5', engraving:'cc998e', light:'734541', halo:'7f4c4a',
   'brushed.bottom':'d5a39a','mirror.bottom':'fff7f6'
 },
 'Eclipse Grey':{
   crown:'ababac', waist:'ababac',matrixCover:'dda337',matrix:'3d2713',
   'rubber.bottom':'727273','sole.bottom':'88888a','mirror.bottom':'cccccc'
 }
}
function open(file){
 const bytes=fs.readFileSync(file),n=bytes.readUInt32LE(12)
 const j=JSON.parse(bytes.subarray(20,20+n)),bin=bytes.subarray(n+28)
 const chunks=j.bufferViews.map(v=>bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength))
 return {bytes,j,chunks}
}
async function fit(code){
 const [name,caps]=configs[code],{bytes,j,chunks}=open(path.join(capdir,caps+'.glb'))
 const report=JSON.parse(fs.readFileSync(path.join(capdir,caps+'.json'),'utf8'))
 assert.equal(sha(bytes),report.file)
 const title='EVO75-'+code
 if(name==='Sand Gold'){
  const gold=open(path.join(outputs,'Anodized/models/EVO75-gold.glb'))
  for(let i=0;i<22;i++) j.materials[i]=gold.j.materials[i]
  for(let i=0;i<4;i++){
   const a=j.images[i].bufferView,b=gold.j.images[i].bufferView
   chunks[a]=gold.chunks[b]
  }
  for(const n of j.nodes) n.name=n.name.replaceAll('Ice Blue','Sand Gold')
 }else{
  await coating(j,chunks)
  const palette=palettes[name]||{}
  for(const mat of j.materials){
   const powder=mat.name.startsWith('Powder |')
   const token=powder?mat.name.split(' ').at(-1):mat.name
   if(palette[token])mat.pbrMetallicRoughness.baseColorFactor=linear(palette[token])
   if(powder)mat.name='Powder | '+code.split('-')[0]+' '+token
  }
  for(const n of j.nodes)n.name=n.name.replaceAll('Nova White',name)
 }
 j.asset.generator='KeycapPet / '+title
 const bytesOut=pack(j,chunks)
 const keylist=j.nodes.filter(n=>n.extras?.role==='key')
 assert.equal(keylist.length,80)
 const fit={title,coating:(name==='Sand Gold'?'Anodized ':'Spray-coated ')+name,
       base:sha(bytes),model:sha(bytesOut),caps,source:report.source,keys:report.keys}
 fs.writeFileSync(path.join(dir,title+'.glb'),bytesOut)
 fs.writeFileSync(path.join(__dirname,title+'.json'),JSON.stringify(fit,null,2))
 console.log(title,bytesOut.length)
}
;(async()=>{for(const code of (process.argv.length>2?process.argv.slice(2):Object.keys(configs)))await fit(code)})().catch(e=>{console.error(e);process.exitCode=1})
