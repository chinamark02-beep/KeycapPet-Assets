// Numerical alignment of the official white-background camera and the diagnostic render.
// No pixels from this input are used as material or lighting.
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const folder=path.resolve(process.argv[2]),src=path.resolve(__dirname,'../../originals')
const get=f=>JSON.parse(fs.readFileSync(f,'utf8'))
const files=get(path.join(src,'anodized/sources.json')).variants
const kit=get(path.resolve(__dirname,'../../../../keycaps/EVO75-Tyrian/kit.json'))
const order=['basalt','tyrian','ice','light','sage','gold']
function patch(buf,x,y,rad=4){
 const rgb=[[],[],[]]
 for(let j=y-rad;j<=y+rad;j++)for(let i=x-rad;i<=x+rad;i++)for(let ch=0;ch<3;ch++)rgb[ch].push(buf[(j*990+i)*3+ch])
 return rgb.map(bin=>bin.sort((a,b)=>a-b)[Math.floor(bin.length/2)])
}
function medians(pixels){
 const marks=[[121,64,52.2,-.88],[107,129,52,-.83],[97,180,52.1,-.68],[87,232,52.1,-.55],[77,284,52.1,-.37],[68,337,52.1,-.18]]
 const keys={}
 for(const key of kit.keys){
  const [xo,yo,dx,dy]=marks[key.line],p=key.x+key.w*.5-.5,x=Math.floor(xo+p*dx),y=Math.floor(yo+p*dy)
  keys[key.id]=patch(pixels,x,y)
 }
 return {keys,front:[[141,383],[300,392],[770,388],[812,392]].map(([x,y])=>patch(pixels,x,y,2))}
}
;(async()=>{
 const tiles=[],diagnostic={}
 for(const [row,sku] of order.entries()){
  const f=path.join(src,files[sku].file)
  const full=await sharp(f).resize(2048).png().toBuffer()
  const region=await sharp(full).extract({top:116,left:192,width:940,height:1350}).png().toBuffer()
  const up=await sharp(region).rotate(-75.2,{background:'#ffffff'}).resize(1360).png().toBuffer()
  const left=await sharp(up).extract({top:285,left:61,width:1200,height:510}).resize(990).png().toBuffer()
  const right=path.join(folder,sku+'-match.png')
  const raw=pic=>sharp(pic).removeAlpha().raw().toBuffer()
  diagnostic[sku]={reference:medians(await raw(left)),render:medians(await raw(right))}
  for(const [col,img] of [left,right].entries()){
   const input=await sharp(img).resize(604,257,{fit:'contain',background:'#eeeeee'}).png().toBuffer()
   tiles.push({input,left:604*col,top:row*257})
  }
 }
 await sharp({create:{width:1208,height:1542,channels:3,background:'#ffffff'}}).composite(tiles).png().toFile(path.join(folder,'review.png'))
 fs.writeFileSync(path.join(folder,'patches.json'),JSON.stringify(diagnostic))
})().catch(e=>{console.error(e);process.exitCode=1})
