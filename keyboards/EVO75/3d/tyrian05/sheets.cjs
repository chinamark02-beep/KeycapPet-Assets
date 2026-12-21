// Equal-scale contact sheets. Resample only, no grading or overlays on the renders.
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const sharp=require('sharp'),fs=require('fs'),path=require('path')
const dir=path.resolve(__dirname,'../../../../../..','EVO75-Tyrian05')
const work=path.resolve(dir,'../../work/tyrian05')
const proof=(id,v)=>path.join(work,'proof/images','EVO75-'+id+'-'+v+'.png')
async function sheet(filename,rows,caption) {
 const W=1640,edge=24,tag=85,foot=58
 const shots=await Promise.all(rows.map(async ([label,sub,src])=>[label,sub,await loadImage(await sharp(src).resize(W).png().toBuffer())]))
 const height=shots.reduce((sum,[,,im])=>sum+tag+im.height,foot+16)
 const canvas=createCanvas(W+edge*2,height),ctx=canvas.getContext('2d')
 ctx.fillStyle='#f8f7f9';ctx.fillRect(0,0,canvas.width,canvas.height)
 function text(t,x,y,size,color,bold=false,right=false) {
  ctx.font=(bold?'bold ':'')+size+'px "Microsoft YaHei UI"'
  ctx.fillStyle=color;ctx.textBaseline='middle';ctx.textAlign=right?'right':'left';ctx.fillText(t,x,y)
 }
 let y=6
 for(const [label,sub,im] of shots){
  text(label,edge+8,y+43,36,'#292330',true)
  text('EVO75    /    '+sub,edge+W-8,y+43,26,'#685773',false,true)
  y+=tag
  ctx.drawImage(im,edge,y);y+=im.height
 }
 text(caption,edge+8,y+32,22,'#655c6d')
 fs.writeFileSync(path.join(dir,filename),canvas.toBuffer('image/png'))
}
;(async()=>{
 await sheet('Compare.png',[
  ['调整前','原材质',proof('Prior','left')],
  ['调整后','阳极紫   Anodized Tyrian',proof('Tyrian','left')]],
  '两版使用相同的左前机位、原配键帽、灯光和曝光。')
 await sheet('Reference.png',[
  ['官方参考','Qwertykeys',path.join(work,'Proof.png')],
  ['调整后','Blender Cycles',proof('Tyrian','match')]],
  '官方图取自 Qwertykeys 的 Anodized Tyrian 正反面图。两图视角接近，拍摄光线不同。')
})().catch(e=>{console.error(e);process.exitCode=1})
