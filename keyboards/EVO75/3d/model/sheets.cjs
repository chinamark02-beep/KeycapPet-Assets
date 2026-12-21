// Self-contained contact sheets, from the fixed-camera inspection passes.
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const {PNG}=require('pngjs'),fs=require('fs'),path=require('path')
const review=path.resolve(__dirname,'../review')
const out=path.resolve(__dirname,'../../../../../..')
const source=path.resolve(__dirname,'../../originals')
const load=f=>loadImage(path.join(review,f+'.png'))
function scan(f){
 const p=PNG.sync.read(fs.readFileSync(path.join(review,f+'.png')))
 let x=p.width,y=p.height,r=-1,b=-1
 for(let i=0;i<p.data.length;i+=4){
  if(p.data[i+3]<128)continue
  const u=i/4%p.width,v=Math.floor(i/4/p.width)
  x=Math.min(x,u);y=Math.min(y,v);r=Math.max(r,u);b=Math.max(b,v)
 }
 return [x,y,r-x+1,b-y+1]
}
function pen(ctx,s,x,y,size,color='#35253e',bold=false){
 ctx.font=(bold?'bold ':'')+size+'px "Microsoft YaHei","Segoe UI",sans-serif'
 ctx.fillStyle=color;ctx.fillText(s,x,y)
}
function sheet(w,h){
 const c=createCanvas(w,h),ctx=c.getContext('2d')
 ctx.imageSmoothingQuality='high';ctx.fillStyle='#f7f6f9';ctx.fillRect(0,0,w,h)
 return [ctx,f=>fs.writeFileSync(f,c.toBuffer('image/png'))]
}
function depthView(id){
 const raw=PNG.sync.read(fs.readFileSync(path.join(review,id+'-depth.png')))
 const pixels=raw.data
 let lo=256,hi=-1
 for(let i=0;i<pixels.length;i+=4) if(pixels[i+3]===255){lo=Math.min(lo,pixels[i]);hi=Math.max(hi,pixels[i])}
 for(let i=0;i<pixels.length;i+=4){
  const y=Math.max(0,Math.min(1,(pixels[i]-lo)/(hi-lo)))
  for(let j=0;j<3;j++)pixels[i+j]=Math.round((1-y)*[35,31,54][j]+y*[225,236,241][j])
 }
 fs.writeFileSync(path.join(review,id+'-range.png'),PNG.sync.write(raw))
}
function outline(id){
 const read=p=>PNG.sync.read(fs.readFileSync(path.join(review,id+'-'+p+'.png')))
 const nm=read('normals'),ink=read('id'),d=read('depth')
 const w=ink.width,h=ink.height,N=nm.data,I=ink.data,D=d.data
 const pix=Buffer.from(I)
 for(let k=0;k<pix.length;k+=4){
  if(I[k+3]===0)continue
  let alpha=0
  for(const u of [k-4,k-4*w]){
   if(!I[u+3]){alpha=.93;break}
   const jump=Math.max(...[0,1,2].map(n=>Math.abs(I[u+n]-I[k+n])))
   const turn=Math.hypot(...[0,1,2].map(n=>N[u+n]-N[k+n]))
   alpha=Math.max(alpha,Math.abs(D[u]-D[k])>3?.84:0,jump>39?.81:0,turn>43?.64:0)
  }
  for(let i=0;i<3;i++)pix[k+i]=(1-alpha)*I[k+i]+alpha*[23,25,40][i]
 }
 fs.writeFileSync(path.join(review,id+'-lines.png'),PNG.sync.write({width:w,height:h,data:pix}))
}
function place(ctx,img,rect,x,y,w,h){
 const [sx,sy,sw,sh]=rect||[0,0,img.width,img.height],scale=Math.min(w/sw,h/sh)
 ctx.drawImage(img,sx,sy,sw,sh,x+(w-sw*scale)/2,y+(h-sh*scale)/2,sw*scale,sh*scale)
}
async function pair(){
 const [ctx,save]=sheet(1952,1740)
 pen(ctx,'EVO75    /    TYRIAN',48,63,37,'#442f54',true)
 pen(ctx,'阳极紫   ·   外观对照',516,61,29)
 const titles=[['正面','官方配色图','top','official/s08.png',[82,573,1782,802],452],
 ['底面','阳极紫套件图','bottom','evidence/s02.jpeg',[382,785,1236,543],445],
 ['右侧','异色参考，仅核对轮廓','sideR','evidence/ref01.png',[254,746,1438,454],300]]
 let y=113
 for(const [name,label,key,ref,crop,h] of titles){
  pen(ctx,name+'　/　'+label,48,y+27,26)
  pen(ctx,'三维模型　/　'+name,995,y+27,26)
  const a=await loadImage(path.join(source,ref)),b=await load(key+'-beauty')
  place(ctx,a,crop,48,y+53,906,h)
  place(ctx,b,scan(key+'-id'),995,y+53,906,h)
  y+=h+94
 }
 pen(ctx,'同宽排列，保留各自长宽比。底面与侧面按桌面基准投影，正面垂直于键盘上盖。',48,y+32,24,'#705878')
 pen(ctx,'KEYCAPPET     /     EVO75     •     01',48,y+95,21)
 save(path.join(out,'EVO75-Tyrian-Compare.png'))
}
async function checks(list,name,h){
 const [ctx,save]=sheet(2290,92+(h+40)*list.length)
 ;['SURFACE','PARTS  /  EDGES','RELATIVE DEPTH     ·     LIGHTER IS NEARER'].forEach((s,i)=>pen(ctx,s,24+i*754,42,22))
 let y=79
 for(const key of list){
  outline(key);depthView(key)
  for(const [i,suffix] of ['beauty','lines','range'].entries()){
   const px=24+i*754
   pen(ctx,key,px,y,19,'#5d486f',true)
   const im=await load(key+'-'+suffix)
   place(ctx,im,null,px,y+9,732,h)
  }
  y+=h+40
 }
 save(path.join(review,name+'.png'))
}
(async()=>{
 await checks(['top','bottom','keybed'],'fields',350)
 await checks(['south','north','sideL','sideR'],'edges',247)
 await checks(['sw','se','nw','ne'],'corners',459)
 await pair()
})().catch(e=>{console.error(e);process.exitCode=1})