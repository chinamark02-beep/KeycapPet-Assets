// Re-read every vector/texture pair from disk and project the original CAD crown.
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const sharp=require('sharp'),path=require('path'),fs=require('fs'),crypto=require('crypto')
const {createAncoreGeometry}=require('../../../../../src/three/ancore/geometry.js')
const T=require('three'),layout=require('../layout.json'),spec=require('./manifest.json'),prints=require('./print.json')
const digest=bytes=>crypto.createHash('sha256').update(bytes).digest('hex')
async function verify(){
 const result={shape:'Cherry CAD',keysSha256:digest(JSON.stringify(layout.keys)),variants:{}}
 for(const [color,keys] of Object.entries(spec.keys)){
  if(keys.length!==104||new Set(keys.map(k=>k.code)).size!==104)throw Error('ANSI layout')
  const sheet=createCanvas(2500,780),ctx=sheet.getContext('2d'),models=new Set(),groups={},bounds=[]
  let shortest=50,printed=0,nearest=1e6
  ctx.fillStyle='#2b2c31';ctx.fillRect(0,0,sheet.width,sheet.height)
  for(const key of keys){
   const {code,x,z,row,w,h,art,base,shape,group}=key
   const layoutKey=layout.keys.find(k=>k.code===code)
   if(!layoutKey||Object.keys(layoutKey).some(k=>layoutKey[k]!==key[k]))throw Error('Stale structure '+code)
   const g=createAncoreGeometry(T,{row,w,h,shape})
   if(g.userData.sourceModel!==key.cad||g.userData.provenance!=='source-cad')throw Error('Geometry '+code)
   models.add(g.name)
   groups[group]=(groups[group]||0)+1
   const [x1,z1,x2,z2]=g.userData.topBounds
   const b=g.boundingBox.clone().translate(new T.Vector3(x,0,z))
   for(const prev of bounds)nearest=Math.min(nearest,Math.max(b.min.x-prev.max.x,prev.min.x-b.max.x,b.min.z-prev.max.z,prev.min.z-b.max.z))
   bounds.push(b)
   ctx.fillStyle=base
   const scale=5.7,l=sheet.width/2+x*scale,t=sheet.height/2+z*scale
   ctx.save()
   ctx.translate(l,t)
   ctx.beginPath();ctx.roundRect(g.boundingBox.min.x*scale,g.boundingBox.min.z*scale,(b.max.x-b.min.x)*scale,(b.max.z-b.min.z)*scale,8)
   ctx.fill()
   const src=prints[color][code]
   if(src.base!==base)throw Error('Paint '+code)
   if(!art){if(code!=='Space'||src.png)throw Error(code);ctx.restore();continue}
   const bytes=Buffer.from(src.png,'base64'),svg=fs.readFileSync(path.join(__dirname,art),'utf8')
   if(digest(bytes)!==key.pngSha256)throw Error('Stale map '+code)
   const fresh=await sharp(Buffer.from(svg.replace(/<svg[^>]+>/,m=>m+'<rect width="100%" height="100%" fill="'+base+'"/>'))).removeAlpha().raw().toBuffer()
   if(!fresh.equals(await sharp(bytes).removeAlpha().raw().toBuffer()))throw Error('Vector mismatch '+code)
   const {data,info}=await sharp(Buffer.from(svg)).ensureAlpha().raw().toBuffer({resolveWithObject:true})
   let count=0,pad=10000
   for(let i=0;i<data.length;i+=4){
    if(data[i+3]<32)continue
    const X=i/4%info.width,Y=Math.floor(i/4/info.width)
    pad=Math.min(pad,X,info.width-X-1,Y,info.height-Y-1);count++
   }
   if(count<30||pad<4)throw Error('Artwork clipped or empty '+code+' '+count+' '+pad)
   shortest=Math.min(shortest,pad)
   const pic=await loadImage(bytes)
   ctx.drawImage(pic,x1*scale,z1*scale,(x2-x1)*scale,(z2-z1)*scale)
   ctx.restore()
   printed++
  }
  if(printed!==103||nearest<.6)throw Error(color+' '+nearest)
  result.variants[color]={count:keys.length,printed,blankSpacebars:1,geometryCount:models.size,groups,minSkirtClearanceMm:nearest,minPrintedInsetPx:shortest}
  if(process.argv[2])fs.writeFileSync(path.join(process.argv[2],color+'-registered.png'),sheet.toBuffer('image/png'))
 }
 console.log(result)
 fs.writeFileSync(path.join(__dirname,'audit.json'),JSON.stringify(result,null,2)+'\n')
}
verify().catch(e=>{console.error(e);process.exitCode=1})
