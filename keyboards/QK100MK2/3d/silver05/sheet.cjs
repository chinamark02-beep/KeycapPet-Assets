// Composite only. The silver look comes from the 3D material in perspective/silver.js.
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const fs=require('fs'),path=require('path')
const [folder,dst]=process.argv.slice(2)
async function run(){
 fs.mkdirSync(dst,{recursive:true})
 const sides=['base','final'], width=1344, margin=36,gap=12,head=124, top=576, zoom=526
 const c=createCanvas(2*(width+margin)+gap,head+top+gap+zoom+margin), g=c.getContext('2d')
 g.fillStyle='#f8f9fa';g.fillRect(0,0,c.width,c.height)
 const load=(s,key)=>loadImage(path.join(folder,s,key+'.png'))
 const bg='#c9cdd1'
 for(const [i,s] of sides.entries()){
   const x=margin+i*(width+gap)
   g.fillStyle='#202737'; g.font='bold 43px "Microsoft YaHei"'
   g.fillText(i?'阳极亮银  /  调整后':'原版  /  调整前',x+7,82)
   g.textAlign='right';g.font='30px Arial';g.fillStyle='#606771'
   g.fillText('QK100 MK2     /     '+(i?'02':'01'),x+width-7,81)
   g.textAlign='left'
   g.fillStyle=bg;g.fillRect(x,head,width,top);g.fillRect(x,head+top+gap,width,zoom)
   g.imageSmoothingQuality='high'
   g.drawImage(await load(s,'front'),x,head,width,top)
   const edge=await load(s,'edge')
   g.drawImage(edge,0,edge.height-zoom*edge.width/width,edge.width,zoom*edge.width/width,x,head+top+gap,width,zoom)
 }
 fs.writeFileSync(path.join(dst,'compare.png'),c.toBuffer('image/png'))
 for(const s of sides){
  const out=path.join(dst,'views',s)
  fs.mkdirSync(out,{recursive:true})
  for(const pose of ['front','edge','full','detail','top','left','rear','underside']){
   const f=pose+'.png'
   fs.copyFileSync(path.join(folder,s,f),path.join(out,f))
  }
 }
}
run().catch(err=>{console.error(err);process.exitCode=1})
