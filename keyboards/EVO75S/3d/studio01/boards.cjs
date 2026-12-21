const {createCanvas,loadImage}=require('@napi-rs/canvas')
const fs=require('fs'),path=require('path')
const root=path.resolve(__dirname,'../../../../../../')
const gray='EVO75-Basalt-04',sky='EVO75S-StarGrey'
const pic=(dir,model,kit='Section6',view='front')=>path.join(root,dir,model+'-'+kit+'-'+view+'.png')
const echo=pic(gray,'EVO75'),old=pic('EVO75-Grey','EVO75'),recast=pic(sky,'EVO75S'),stock=pic(sky,'EVO75S','StarGrey')
function type(c,s,x,y,px,col,weight=false,align='left'){
 c.font=(weight?'bold ':'')+px+'px "Microsoft YaHei","Segoe UI",sans-serif'
 c.fillStyle=col;c.textAlign=align;c.fillText(s,x,y)
}
async function compare(folder,file,title,note,rows,side=false) {
 const w=side?1344:1640, h=side?1056:865, g=42, W=side?2*w+g*3:w+2*g, H=148+(h+108)*(side?1:2)
 const board=createCanvas(W,H),c=board.getContext('2d')
 c.fillStyle='#f4f5f6';c.fillRect(0,0,W,H)
 c.imageSmoothingQuality='high'
 type(c,title,g,73,45,'#181f28',true)
 type(c,note,W-g,72,24,'#405362',false,'right')
 c.fillStyle='#c4cbd3'; c.fillRect(g,105,W-2*g,2)
 for(const [i,[src,txt,sub,crop]] of rows.entries()){
   let left=side?g+(g+w)*i:g,top=side?108:108+(h+108)*i
   type(c,i?'02':'01',left,top+55,24,i?'#236c9c':'#627785',true)
   type(c,txt,left+58,top+55,32,'#273643',true)
   type(c,sub,left+w,top+55,23,'#405362',false,'right')
   const board=await loadImage(src)
   c.drawImage(board,...(crop||[0,0,board.width,board.height]),left,top+82,w,h)
 }
 fs.writeFileSync(path.join(root,folder,file+'.jpg'),board.toBuffer('image/jpeg',95))
}
;(async()=>{
 await compare(gray,'Before-After','EVO75   /   阳极灰','土酱对空六课     ·     同机位对照',[
  [old,'调整前','保留原始版本  03'],
  [echo,'调整后','外壳底色、喷砂反射与前方补光  04']])
 await compare(sky,'Kit-Comparison','阳极灰与星空灰','土酱对空六课     ·     相同棚灯与反光板',[
  [echo,'EVO75    阳极灰','深灰外壳   /   红色点阵与按钮'],
  [pic(sky,'EVO75S','Section6','common'),'EVO75S    星空灰','中性灰外壳   /   银色饰框与蓝色光圈']])
 await compare(sky,'Keysets','EVO75S   /   星空灰','相同套件与棚灯     ·     右前透视',[
  [stock,'星空灰原配','灰白双色   /   彩色数字与方向键'],
  [recast,'土酱对空六课','骨白、青绿与石墨灰   /   假名副刻']])
 await compare(sky,'Registration','EVO75S   /   星空灰','用外框内缘估计相机     ·     两侧点阵及光圈用于复核',[
  [path.resolve(__dirname,'../../originals/star.jpg'),'商品图','Ticktype    /    京东商品主图局部',[231,531,2100,1650]],
  [pic(sky,'EVO75S','StarGrey','overlook'),'模型渲染','Blender Cycles    /    单机透视']],true)
})().catch(e=>{console.error(e);process.exitCode=1})
