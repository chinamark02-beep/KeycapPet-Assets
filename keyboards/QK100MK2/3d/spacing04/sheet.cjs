const {createCanvas,loadImage}=require('@napi-rs/canvas')
const path=require('path'), fs=require('fs')
const dir=path.resolve(process.argv[2],'detail'), out=path.resolve(process.argv[3])
const font='"Microsoft YaHei"'
const ink='#182430',secondary='#526170',jade='#007466'
async function sheet(pose) {
 const top=pose==='top',W=top?1848:2036,H=top?1056:944
 const canvas=createCanvas(W,H), c=canvas.getContext('2d')
 c.fillStyle='#f5f6f8';c.fillRect(0,0,W,H)
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high'
 function text(s,x,y,size,bold=false,color=ink){
  c.fillStyle=color;c.font=(bold?'bold ':'')+size+'px '+font;c.fillText(s,x,y)
 }
 text('QK100 MK2     /     '+(top?'导航列键距核对':'打字视角对照'),36,59,36,true)
 text('亮银原配     ·     '+(top?'俯视':'透视')+'     /     模型改动前后使用相同机位',W-607,56,24,false,secondary)
 c.fillStyle='#ced4db';c.fillRect(36,85,W-72,2)
 const labels=top?['官方图','修正前','修正后']:['修正前','修正后']
 for(const [i,label] of labels.entries()){
  const isRef=label==='官方图',isNew=label==='修正后',x=36+i*(top?600:994),w=top?576:970
  text(label,x,135,30,true,isNew?jade:ink)
  text(isRef?'相邻键之间无额外留空':isNew?'键帽底缘间隙  0.95 mm':'键帽底缘间隙  3.17 mm',x+132,135,24,false,isNew?jade:secondary)
  const img=await loadImage(isRef?path.resolve(__dirname,'../../originals/official/09.jpg'):path.join(dir,(isNew?'new-':'old-')+pose+'.png'))
  if(top){
   const src=isRef?[64,1720,1888,2728]:[110,30,900,1300]
   c.drawImage(img,...src,x,160,w,832)
  }else c.drawImage(img,0,0,img.width,img.height,x,160,w,749)
 }
 if(top)text('以普通键距等比缩放官图。毫米数取自模型网格，按键顶面的倒角与阴影会影响视觉缝宽。',36,1032,23,false,secondary)
 fs.writeFileSync(path.join(out,'QK100-'+pose+'.png'),canvas.toBuffer('image/png'))
}
Promise.all(['top','typing'].map(sheet)).catch(e=>{console.error(e);process.exitCode=1})
