// Label the unretouched, matching-camera Cycles renders.
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const sharp=require('sharp'),fs=require('fs'),path=require('path')
const dest=path.join(path.resolve(__dirname,'../../../../../..'),'EVO75-White')
const list=JSON.parse(fs.readFileSync(path.join(__dirname,'catalog.json'),'utf-8'))
async function sheet(filename,view,ids,cols=2,W=1312){
 const gap=24,H=Math.round(W*1248/2560),label=Math.round(W*.065)
 const board=createCanvas(W*cols+(cols+1)*gap,Math.ceil(ids.length/cols)*(H+label+gap)+gap),g=board.getContext('2d')
 g.fillStyle='#f1f2f4';g.fillRect(0,0,board.width,board.height);g.textBaseline='middle'
 const txt=(s,x,y,w,color,bold=false,right=false)=>{
   g.font=(bold?'bold ':'')+Math.round(w*W/1312)+'px "Microsoft YaHei UI"'
   g.fillStyle=color;g.textAlign=right?'right':'left';g.fillText(s,x,y)
 }
 for(const [i,n] of ids.entries()){
  const [id,finish,set,en,comment,sw]=list[n],x=gap+(W+gap)*(i%cols),y=gap+(H+gap+label)*Math.floor(i/cols)
  const src=path.join(dest,'images',id+'-'+view+'.png')
  const pic=await loadImage(await sharp(src).resize(W,H,{fit:'fill'}).png().toBuffer())
  g.fillStyle='#ffffff';g.fillRect(x,y,W,H+label)
  g.drawImage(pic,x,y)
  const mid=y+H+label*.49
  txt(finish+'   ×   '+set,x+W*.022,mid,37,'#202938',true)
  const box=W*.020
  txt(en+'   /   '+comment,x+W-W*.028-sw.length*(box+6)-14,mid,27,'#526074',false,true)
  for(let a=0;a<sw.length;a++){
   g.fillStyle=sw[a];g.beginPath()
   g.arc(x+W-W*.022-(sw.length-1-a)*(box+6)-box/2,mid,box/2,0,Math.PI*2);g.fill()
   g.lineWidth=1;g.strokeStyle='rgba(16,23,40,.13)';g.stroke()
  }
 }
 fs.writeFileSync(path.join(dest,filename+'.png'),board.toBuffer('image/png'))
 console.log(filename,board.width,board.height)
}
;(async()=>{
 await sheet('Yakeylt','left',[3,2],1,1824)
 await sheet('Nova','typing',[6,0,2,1])
 await sheet('Six','left',[0,1,2,3,4,5])
 await sheet('Typing','typing',[0,1,2,3,4,5])
})().catch(e=>{console.error(e);process.exitCode=1})
