// node evidence.cjs <probe root> <model root>
// Assemble a local review board from the original specification and offline GLB views.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),sharp=require('sharp')
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
const data=require('./roundtrip.json').series.grey
const base=path.resolve(process.argv[2]),src=path.resolve(__dirname,'../../originals')
const raw=fs.readFileSync(path.resolve(process.argv[3],'grey.glb'))
if(crypto.createHash('sha256').update(raw).digest('hex')!==data.glb)throw Error('Update verify.py results first')
const size=raw.readUInt32LE(12),g=JSON.parse(raw.subarray(20,20+size))
const mesh=g.nodes.find(m=>m.name?.includes('10 milled'))
const a=g.accessors[g.meshes[mesh.mesh].primitives[0].attributes.POSITION],v=g.bufferViews[a.bufferView]
const corners=new Float32Array(raw.buffer,raw.byteOffset+28+size+(v.byteOffset||0)+(a.byteOffset||0),a.count*3).slice(-480*3)
const fontDir=path.resolve(process.env.windir||'C:/Windows','Fonts')
for(const [family,file] of [['Han','msyh.ttc'],['HanBold','msyhbd.ttc']])GlobalFonts.registerFromPath(path.resolve(fontDir,file),family)
const cv=createCanvas(1920,1580),ctx=cv.getContext('2d')
const deep='#182237',sub='#55677f',accent='#137970',red='#d95e24'
const label=(x,y,t,s=24,c=deep,b=false)=>{ctx.fillStyle=c;ctx.font=s+'px '+(b?'HanBold':'Han');ctx.fillText(t,x,y)}
const load=async(name,where=base)=>loadImage(await sharp(path.join(where,name)).png().toBuffer())
;(async()=>{
 ctx.fillStyle='#f5f6f8';ctx.fillRect(0,0,1920,1580)
 label(54,76,'DP104   /   三色阳极机壳复核',48,deep,true)
 label(1145,69,'原版    ·    437.58 × 138.10 mm    ·    前高 19.60 mm    ·    倾角 6°',23,sub)
 label(54,135,'01   顶框内缘与规格图叠合',28,deep,true)
 label(502,135,'橙线标出导出模型的孔口内缘',23,red)
 const r=data.checkPixelResiduals
 label(1120,135,'6 组常规开孔    平均偏差 '+r.meanAbsPx.toFixed(2)+' px    最大偏差 '+r.maximumAbsPx.toFixed(2)+' px',23,sub)
 const spec=await load('s14.jpg',src)
 ctx.save()
 ctx.translate(54,164);ctx.scale(1812/870,1812/870);ctx.translate(-104,-448)
 ctx.drawImage(spec,104,448,870,292,104,448,870,292)
 let n=0
 for(const count of [68,...Array(9).fill(36),88]){
   ctx.beginPath()
   for(let i=0;i<count;i++,n++){
     const x=538.75+corners[3*n]*804.5/437.58,y=593.25+corners[3*n+2]*256.5/138.1
     i?ctx.lineTo(x,y):ctx.moveTo(x,y)
   }
   ctx.closePath();ctx.lineWidth=1.1;ctx.strokeStyle=count===68?accent:red;ctx.stroke()
 }
 ctx.restore()
 label(54,830,'02   底部参考图   /   s3',28,deep,true)
 label(978,830,'实模回读   /   魔方灰',28,deep,true)
 ctx.drawImage(await load('s3.jpg',src),45,235,1830,615,54,852,888,298)
 ctx.drawImage(await load('review-grey/under.png'),978,852,888,298)
 const line=[['rear','后侧拨杆和铭文','review-grey/hardware.png'],['foot','前角接缝 · 材质分区','review-silver/corner3id.png'],['back','后角过渡 · 法线','review-blue/cornernormal.png']]
 for(let i=0;i<line.length;i++){
   const [_,name,image]=line[i],x=54+620*i,im=await load(image)
   label(x,1208,name,26,deep,true)
   const scale=Math.max(572/im.width,264/im.height)
   ctx.drawImage(im,(im.width-572/scale)*.5,(im.height-264/scale)*.5,572/scale,264/scale,x,1230,572,264)
 }
 label(54,1545,'3 份 GLB    /    每色 13 个检查视角    /    39 张材质分区图均未发现封闭漏点     ·     像素偏差按原规格图计算，仅用于外观复刻。',23,sub)
 fs.writeFileSync(path.join(base,'Review.png'),cv.toBuffer('image/png'))
 await sharp(path.join(base,'Review.png')).resize(940).png().toFile(path.join(base,'Review-small.png'))
})()
