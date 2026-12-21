// Re-use the existing 990-pixel registration of the reference for measurement.
const sharp=require('sharp'),path=require('path')
const f=path.resolve(__dirname,'../../originals/anodized/ice.png')
;(async()=>{
 const full=await sharp(f).resize(2048).png().toBuffer()
 const region=await sharp(full).extract({top:116,left:192,width:940,height:1350}).png().toBuffer()
 const up=await sharp(region).rotate(-75.2,{background:'#ffffff'}).resize(1360).png().toBuffer()
 await sharp(up).extract({top:285,left:61,width:1200,height:510}).resize(990).png().toFile('work/ice-hose/OEM.png')
 await sharp(up).extract({top:229,left:1,width:1320,height:622}).flatten({background:'#e8e9eb'}).png().toFile('work/ice-hose/Proof.png')
})()
