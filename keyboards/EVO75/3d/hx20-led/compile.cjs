// Compile the two lighting states from independent Cycles passes. Preserve the
// registered 7-step silhouettes, depth order, hit tests and native camera crops.
const fs = require('node:fs'), path = require('node:path'), sharp = require('sharp')
const src=path.resolve(__dirname, '../builds/stock-basalt')
const dest=path.resolve(__dirname,'../builds/basalt-hx20-alpha')
const rawLayers=path.resolve('work/relred/layers')
const read=file=>JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''))
const rgba=file=>sharp(file).ensureAlpha().raw().toBuffer({resolveWithObject:true})
const write=(file,{data,info})=>sharp(data,{raw:{width:info.width,height:info.height,channels:4}}).png({compressionLevel:8}).toFile(file)
// Bilinear, alpha-weighted. Extend only the single-pixel fringe of a grip silhouette.
function sample(dst,i,rgba,w,s,t) {
 const x=Math.floor(s),y=Math.floor(t),u=s-x,v=t-y
 const a=4*(y*w+x),b=a+4,c=a+w*4,d=c+4
 const A=(1-u)*(1-v)*rgba[a+3],B=u*(1-v)*rgba[b+3],C=(1-u)*v*rgba[c+3],D=u*v*rgba[d+3]
 let sum=A+B+C+D
 if(sum>0){
   for(let j=0;j<3;j++)dst[i+j]=Math.min(255,Math.round((A*rgba[a+j]+B*rgba[b+j]+C*rgba[c+j]+D*rgba[d+j])/sum))
   return 0
 }
 for(let r=1;r<=4;r++){
  let best=0,score=0
  for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){
   const j=4*((Math.round(t)+dy)*w+Math.round(s)+dx)
   const q=rgba[j+3]/(1+dx*dx+dy*dy)
   if(q>score){score=q;best=j}
  }
  if(score>0){rgba.copy(dst,i,best,best+3);return r}
 }
 throw Error('No rendered texel near '+s+','+t)
}
async function compile(view){
 const input=path.join(src,'baked',view),folder=path.join(dest,'baked',view)
 const layers=path.join(rawLayers,view)
 fs.mkdirSync(folder,{recursive:true})
 const camera=read(path.join(__dirname,'registration',view+'.json'))
 const spec=read(path.join(input,'view.json'))
 fs.copyFileSync(path.join(input,'view.json'),path.join(folder,'view.json'))
 const mesh=await rgba(path.join(input,'atlas.png')),shell=await rgba(path.join(input,'case.png'))
 const W=spec.width,H=spec.height
 if(W!==shell.info.width||H!==shell.info.height)throw Error('dimensions')
 for (const mode of ['off','red']){
  const prefix=mode==='off'?'':'red-'
  const bg=await rgba(path.join(layers,mode+'-case.png'))
  if(bg.info.width!==W||bg.info.height!==H)throw Error('bad camera size')
  let edge=0
  for(let i=3;i<bg.data.length;i+=4){
   const alpha=shell.data[i];edge+=Math.abs(bg.data[i]-alpha)
   if(!alpha)bg.data.fill(0,i-3,i)
   else if(!bg.data[i])sample(bg.data,i-3,bg.data,W,((i-3)/4)%W,Math.floor((i-3)/(4*W)))
   bg.data[i]=alpha
  }
  if(edge/W/H>.22)throw Error('case registration '+edge/W/H)
  await write(path.join(folder,prefix+'case.png'),bg)
  const data=Buffer.alloc(mesh.data.length),info=mesh.info
  const hits=[0,0,0,0,0],seen=new Set()
  for (const [g,keys] of camera.groups.entries()){
   const shot=await rgba(path.join(layers,mode+'-'+g+'.png'))
   if(shot.info.width!==W||shot.info.height!==H)throw Error('layer size')
   for(const code of keys){
    const {frames}=spec.keys.find(k=>k.code===code)
    const [dx,dy]=camera.shift[code], dz=camera.scale[code]
    if(seen.has(code))throw Error('duplicate')
    seen.add(code)
    const [,,w0,h0,x0,y0]=frames[0]
    for(const [f,[ax,ay,w,h,bx,by]] of frames.entries()){
     const t=f/(frames.length-1)
     for(let y=0;y<h;y++)for(let x=0;x<w;x++){
      const i=4*((ay+y)*info.width+ax+x)
      const alpha=mesh.data[i+3]
      if(!alpha)continue
      const sx=bx+x-t*dx+(bx+x+.5-x0-w0/2-dx)*t*dz
      const sy=by+y-t*dy+(by+y+.5-y0-h0/2-dy)*t*dz
      const fringe=sample(data,i,shot.data,W,sx,sy)
      hits[fringe]++
      data[i+3]=alpha
     }
    }
   }
  }
  if(seen.size!==spec.keys.filter(k=>k.frames.length).length)throw Error('key map')
  for(let i=3;i<data.length;i+=4)if(data[i]!==mesh.data[i])throw Error('silhouette')
  await write(path.join(folder,prefix+'atlas.png'),{data,info})
  console.log(view,mode,seen.size,'keys, coverage MAD',edge/W/H,'fringes',hits)
 }
}
;(async()=>{
 fs.mkdirSync(dest,{recursive:true})
 fs.copyFileSync(path.join(src,'layout.json'),path.join(dest,'layout.json'))
 for(const v of process.argv.length>2?process.argv.slice(2):['left','typing','top','front','rear'])await compile(v)
})().catch(err=>{console.error(err);process.exitCode=1})
