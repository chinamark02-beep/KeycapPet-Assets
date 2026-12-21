// Same crop as the project registration. The official shots are comparison inputs only.
const fs=require('fs'),sharp=require('sharp'),path=require('path')
const root=path.resolve(__dirname,'../../originals')
const sources=JSON.parse(fs.readFileSync(path.join(root,'anodized/sources.json'),'utf8')).variants
const dest='work/ice-hose/reference'
fs.mkdirSync(dest,{recursive:true})
;(async()=>{for(const [key,item] of Object.entries(sources)){
 const full=await sharp(path.join(root,item.file)).resize(2048).png().toBuffer()
 const region=await sharp(full).extract({top:116,left:192,width:940,height:1350}).png().toBuffer()
 const up=await sharp(region).rotate(-75.2,{background:'#ffffff'}).resize(1360).png().toBuffer()
 await sharp(up).extract({top:285,left:61,width:1200,height:510}).resize(990).flatten({background:'#e8e9eb'}).png().toFile(path.join(dest,key+'.png'))
 await sharp(up).extract({top:229,left:1,width:1320,height:622}).flatten({background:'#e8e9eb'}).png().toFile(path.join(dest,key+'-full.png'))
}})()
