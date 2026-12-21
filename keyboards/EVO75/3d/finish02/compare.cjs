const {createCanvas,loadImage}=require('@napi-rs/canvas')
const fs=require('fs'),path=require('path')
const out=path.resolve(__dirname,'../../../../../../EVO75-Studio')
const W=1710,H=2742,w=1614,h=774
const board=createCanvas(W,H),pen=board.getContext('2d')
const label=(s,x,y,size,color,bold=false)=>{
 pen.fillStyle=color;pen.font=(bold?'bold ':'')+size+'px "Microsoft YaHei","Segoe UI",sans-serif';pen.fillText(s,x,y)
}
pen.fillStyle='#f6f5f8';pen.fillRect(0,0,W,H)
label('EVO75   /   TYRIAN',48,65,37,'#382842',true)
label('同机位换装对比      ·      阳极紫',1054,60,28,'#51475a')
pen.imageSmoothingQuality='high'
;(async()=>{
 const sets=[['Tyrian','原配','粉色 Esc 与回车'],['Polatute','土酱复古白紫','蓝紫数字行与空格　·　梅紫方向键'],['Camera','复古白紫  /  相机增补','镜头图案与紫色回车']]
 for(const [i,[key,title,note]] of sets.entries()){
  const y=100+i*874
  label('0'+(i+1),49,y+39,27,'#77608a',true);label(title,124,y+39,32,'#302639',true)
  pen.textAlign='right';label(note,W-48,y+37,24,'#655873');pen.textAlign='left'
  const img=await loadImage(path.join(out,'EVO75-'+key+'-typing.png'))
  pen.drawImage(img,48,y+61,w,h)
 }
 fs.writeFileSync(path.join(out,'EVO75-compare.png'),board.toBuffer('image/png'))
})()