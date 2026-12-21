const {createCanvas,loadImage}=require('@napi-rs/canvas')
const fs=require('fs'),path=require('path')
const out=path.resolve(__dirname,'../../../../../../EVO75S-StarGrey')
const width=1840,padding=48,imgWidth=width-2*padding,imgHeight=Math.round(1220*imgWidth/2544), step=imgHeight+108
const board=createCanvas(width,3*step+154), p=board.getContext('2d')
function label(txt,x,y,size,color='#273135',weight=500,right=false){
 p.fillStyle=color
 p.font=(weight>=600?'bold ':'')+size+'px "Microsoft YaHei","Segoe UI",sans-serif'
 p.textAlign=right?'right':'left'
 p.fillText(txt,x,y)
}
p.fillStyle='#f4f6f5';p.fillRect(0,0,board.width,board.height)
label('EVO75S',48,81,58,'#243539',750)
label('星空灰   /   STAR GREY',324,78,34,'#495b60',500)
label('原配与换装对比     ·     打字视角',width-padding,77,27,'#4e6467',400,true)
p.fillStyle='#ccd7d7';p.fillRect(padding,114,imgWidth,2)
p.imageSmoothingQuality='high'
const items=[
 ['StarGrey','星空灰原配','冷白与灰   /   彩色数字和方向键'],
 ['Section6','土酱对空六课','骨白、青绿与石墨灰   /   假名副刻'],
 ['Insignia','土酱对空六课  ·  主题键','替换 Esc、Caps Lock 和回车']]
;(async()=>{
 for(const [idx,[id,title,note]] of items.entries()){
  const y=117+idx*step
  label('0'+(idx+1),padding,y+63,30,'#337675',700)
  label(title,padding+79,y+63,35,'#203435',650)
  label(note,width-padding,y+63,26,'#536368',400,true)
  const img=await loadImage(path.join(out,'EVO75S-'+id+'-typing.png'))
  p.drawImage(img,padding,y+90,imgWidth,imgHeight)
 }
 fs.writeFileSync(path.join(out,'EVO75S-compare.png'),board.toBuffer('image/png'))
})().catch(e=>{console.error(e);process.exitCode=1})
