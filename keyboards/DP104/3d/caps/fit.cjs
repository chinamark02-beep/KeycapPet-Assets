// Compare the standalone keycaps with a fresh read of the full DP104 GLB files.
const path=require('path'),fs=require('fs'),crypto=require('crypto')
const hash=b=>crypto.createHash('sha256').update(b).digest('hex')
const report={},source=path.resolve(process.argv[2]),keys=require('../layout.json').keys
function read(file){
 const bytes=fs.readFileSync(file)
 const end=20+bytes.readUInt32LE(12)
 const doc=JSON.parse(bytes.toString('utf8',20,end))
 function span(view){
  const start=end+8+(view.byteOffset||0)
  return bytes.subarray(start,start+view.byteLength)
 }
 function field(id){
  const a=doc.accessors[id],buffer=span(doc.bufferViews[a.bufferView])
  const size={VEC2:2,VEC3:3,SCALAR:1}[a.type]*{5126:4,5125:4,5123:2}[a.componentType]*a.count
  return hash(buffer.subarray(a.byteOffset||0,(a.byteOffset||0)+size))
 }
 function cap(code){
  const n=doc.nodes.find(n=>n.name==='Key.'+code),mesh=doc.nodes[n.children[0]].mesh
  const p=doc.meshes[mesh].primitives[0],a=p.attributes,m=doc.materials[p.material],col=m.pbrMetallicRoughness
  const pic=tex=>hash(span(doc.bufferViews[doc.images[doc.textures[tex.index].source].bufferView]))
  return {translation:n.translation||n.matrix.slice(12,15),position:field(a.POSITION),normal:field(a.NORMAL),uv:field(a.TEXCOORD_0),grainUV:field(a.TEXCOORD_1),
   indices:field(p.indices),map:col.baseColorTexture?pic(col.baseColorTexture):col.baseColorFactor,grain:pic(m.normalTexture)}
 }
 return {doc,cap,digest:hash(bytes)}
}
for(const id of ['grey','silver','blue']){
 const sourceFile=path.join(__dirname,'3d/model/DP104-'+id+'-caps.glb')
 const original=read(sourceFile),assembly=read(path.join(source,id+'.glb'))
 const malformed=[]
 for(const {code,x,z} of keys){
  const stem=assembly.doc.nodes.find(k=>k.name==='Stem.'+code)
  const f=assembly.cap(code)
  if(JSON.stringify(f)!==JSON.stringify(original.cap(code))||stem.translation[0]!==x||stem.translation[2]!==z||f.translation[0]!==x||f.translation[2]!==z)malformed.push(code)
 }
 if(malformed.length)throw Error(id+' candidate mismatches '+malformed.join(','))
 report[id]={keycaps:original.digest,assembly:assembly.digest,mountsChecked:keys.length,mismatches:malformed.length}
}
console.log(report)
if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(report,null,2)+'\n')
