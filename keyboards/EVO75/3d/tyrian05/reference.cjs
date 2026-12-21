// Re-use the existing 990-pixel registration of the reference for measurement.
const sharp=require('sharp'),path=require('path')
const f=path.resolve(__dirname,'../../originals/official/04.png')
;(async()=>{
 const full=await sharp(f).resize(2048).png().toBuffer()
 const region=await sharp(full).extract({top:116,left:192,width:940,height:1350}).png().toBuffer()
 const up=await sharp(region).rotate(-75.2,{background:'#ffffff'}).resize(1360).png().toBuffer()
 await sharp(up).extract({top:285,left:61,width:1200,height:510}).resize(990).png().toFile('work/tyrian05/OEM.png')
 const rect=await sharp(f).extract({top:290,left:480,width:2350,height:3375}).png().toBuffer()
 const proof=await sharp(rect).rotate(-75.2,{background:'#ffffff'}).resize(2720).png().toBuffer()
 await sharp(proof).extract({top:458,left:2,width:2640,height:1244}).flatten({background:'#e8e9eb'}).png().toFile('work/tyrian05/Proof.png')
})()
