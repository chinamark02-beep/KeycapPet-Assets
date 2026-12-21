// Read the actual GLB texture bindings, not the vector source files.
const {createCanvas,loadImage}=require('@napi-rs/canvas'),fs=require('fs'),assert=require('node:assert/strict')
const root=__dirname, base=root+'/../EVO75-Basalt'
const b=fs.readFileSync(root+'/3d/model/evo75s-stargrey.glb'), jlen=b.readUInt32LE(12)
const doc=JSON.parse(b.subarray(20,20+jlen)), bin=b.subarray(28+jlen)
const kit=JSON.parse(fs.readFileSync(root+'/kit.json','utf8')), src=JSON.parse(fs.readFileSync(base+'/kit.json','utf8'))
const canvas=createCanvas(2460,1010), ctx=canvas.getContext('2d')
ctx.fillStyle='#383842'; ctx.fillRect(0,0,2460,1010)
const rows=[]
async function draw(){
const nodes=doc.nodes.filter(n=>n.mesh!=null)
assert.equal(nodes.length,80)
for(const [i,n] of nodes.entries()){
const k=n.extras, mat=doc.materials[doc.meshes[n.mesh].primitives[0].material].pbrMetallicRoughness
for(const id of ['id','x','y','row','w','h','line','shape']) assert.equal(k[id],src.keys[i][id])
const x=55+150*k.x,y=40+150*k.y,w=100+(k.w-1)*150,h=115
ctx.save()
ctx.beginPath(); ctx.roundRect(x,y,w,h,8); ctx.clip()
if (mat.baseColorTexture){
const img=doc.images[doc.textures[mat.baseColorTexture.index].source]
const v=doc.bufferViews[img.bufferView]
assert.equal(img.name,k.id+'-'+kit.palette[k.color].slice(1))
const im=await loadImage(bin.subarray(v.byteOffset,v.byteOffset+v.byteLength))
ctx.drawImage(im,im.width/32,im.height/32,im.width*30/32,im.height*30/32,x,y,w,h)
} else {
assert.equal(k.id,'Space')
ctx.fillStyle=kit.palette[k.color];ctx.fillRect(x,y,w,h)
}
ctx.restore()
rows.push(k.id)
}
fs.writeFileSync(root+'/3d/review/prints.png',canvas.toBuffer('image/png'))
console.log('Matched all '+rows.length+' keys by name, layout, colour and texture assignment.')
}
draw().catch(e=>{console.error(e);process.exitCode=1})
