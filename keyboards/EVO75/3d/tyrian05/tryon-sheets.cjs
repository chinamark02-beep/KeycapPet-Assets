const fs=require('fs'),path=require('path'),sharp=require('sharp')
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const d=path.resolve(__dirname,'../../../../../../EVO75-Tyrian05/TryOn')
const list=JSON.parse(fs.readFileSync(path.join(__dirname,'tryon.json'),'utf8'))
const detail=['Alpha-A 渐变','相机主题导航键','蓝色拳头 Esc']
async function sheet(zoom){
 const W=1558,H=760,margin=22,head=91,sw=zoom?682:0,pad=zoom?14:0
 const art=createCanvas(margin*2+W+sw+pad,margin+3*(head+H)+12)
 const g=art.getContext('2d')
 g.fillStyle='#f8f7f9';g.fillRect(0,0,art.width,art.height)
 const write=(text,x,y,size,color,bold=false,right=false)=>{
   g.font=(bold?'bold ':'')+size+'px "Microsoft YaHei UI"'
   g.textBaseline='middle';g.textAlign=right?'right':'left';g.fillStyle=color;g.fillText(text,x,y)
 }
 for(let i=0;i<list.length;i++){
  const [id,label]=list[i], y=10+i*(head+H)
  const img=pose=>sharp(path.join(d,'images',id+'-'+pose+'.png'))
  write('0'+(i+1),margin+4,y+48,32,'#8a7595',true)
  write(label,margin+76,y+45,40,'#272030',true)
  write('EVO75   /   阳极紫',margin+W-6,y+47,28,'#63576d',false,true)
  const pic=await loadImage(await img(zoom?'left':'typing').resize(W,H).png().toBuffer())
  g.drawImage(pic,margin,y+head)
  if(zoom) {
   const side=await loadImage(await img(i===2?'escape':'detail').extract({left:[500,905,168][i],top:0,width:1104,height:1230}).resize(sw,H).png().toBuffer())
   g.drawImage(side,margin+W+pad,y+head)
   write(detail[i],art.width-margin-6,y+47,28,'#63576d',false,true)
  }
 }
 fs.writeFileSync(path.join(d,zoom?'Compare.png':'Typing.png'),art.toBuffer('image/png'))
}
;(async()=>{await sheet(true);await sheet(false)})().catch(e=>{console.error(e);process.exitCode=1})
