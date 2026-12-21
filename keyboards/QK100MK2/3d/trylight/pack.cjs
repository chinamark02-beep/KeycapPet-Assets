// Extract the actual lacquer and print channels in the library GLB, preserving pixel values.
const path=require('path'),fs=require('fs'),assert=require('assert'),z=require('zlib'),{PNG}=require('pngjs')
const dir=path.resolve(__dirname,'../../../../keycaps/Ancore-Light')
const glb=fs.readFileSync(path.join(dir,'3d/model/ancore-light.glb'))
const length=glb.readUInt32LE(12),doc=JSON.parse(glb.subarray(20,20+length).toString())
const kit=require(path.join(dir,'kit.json')),layout=require('../studio/layout.json')
const lacquer=require('../../../../../tools/keycaps/metallic-lacquer.json')
const mount=require(path.join(dir,'presentation.json')).mounted
const swaps={End:'EndR4',Delete:'DeleteR4',PageDown:'PgDnR2',PageUp:'PgUpR3',Fn:'NovelDoor',
  ...Object.fromEntries(['Backspace','Home','Enter','AltLeft'].map(k=>[k,mount[k]]))}
const maps={},links={}
function read(texture){
 const source=doc.textures[texture.index].source
 if(!maps[source]){
  const entry=doc.bufferViews[doc.images[source].bufferView]
  const off=28+length+(entry.byteOffset||0)
  const png=PNG.sync.read(glb.subarray(off,off+entry.byteLength))
  maps[source]={w:png.width,h:png.height,data:z.deflateSync(png.data,{level:6}).toString('base64')}
 }
 return source
}
for(const k of layout.keys){
 const id=swaps[k.code]||k.code
 const def=kit.keys.find(v=>v.id===id)
 assert(def&&def.w===k.u&&def.h===k.v&&def.row===[4,4,3,2,1,1][k.row],k.code+' -> '+id)
 const primitive=doc.meshes.find(m=>m.name===id).primitives[0]
 const mat=doc.materials[primitive.material]
 const {metallicFactor,roughnessFactor,baseColorTexture,metallicRoughnessTexture}=mat.pbrMetallicRoughness
 assert(metallicFactor===lacquer.metalness&&roughnessFactor===lacquer.roughness&&read(metallicRoughnessTexture)===0)
 assert(mat.extensions.KHR_materials_clearcoat.clearcoatFactor===lacquer.clearcoat)
 links[k.code]={id,row:def.row,shade:def.color,paint:kit.palette[def.color],texture:baseColorTexture?read(baseColorTexture):null}
}
assert.equal(new Set(Object.values(links).map(x=>x.id)).size,100)
fs.writeFileSync(path.join(__dirname,'map.json'),JSON.stringify({source:kit.name,links,lacquer},null,2))
fs.writeFileSync(path.join(__dirname,'textures.json'),JSON.stringify(maps))
console.log(Object.keys(links).length,'switch positions',Object.keys(maps).length,'packed channels')