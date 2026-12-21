const fs=require('fs'),path=require('path'),{createCanvas,loadImage}=require('@napi-rs/canvas')
const root=path.resolve(process.argv[2]||'outputs/FBB')
const kits=[
 ['red','红警','RED ALERT',['#ac2426','#e5dfd0','#a5a39a']],
 ['french','法语','FRENCH',['#941f21','#e1dbcf','#113b6e']],
 ['geometry','几何','GEOMET 200',['#005182','#dedad1','#afa99e']]
]
async function sheet(suffix,name,label,notes){
 const hero=await loadImage(path.join(root,'red'+suffix+'.png'))
 const width=1800,height=Math.round(width*hero.height/hero.width)
 const pad=12,header=notes?108:0,canvas=createCanvas(width,3*(height+header)+2*pad),g=canvas.getContext('2d')
 g.fillStyle='#fafbfc';g.fillRect(0,0,canvas.width,canvas.height)
 for(const [i,[id,cn,en,colors]] of kits.entries()){
  const y=i*(height+header+pad)
  const img=i===0?hero:await loadImage(path.join(root,id+suffix+'.png'))
  g.drawImage(img,0,y+header,width,height)
  if(notes){
   const grad=g.createLinearGradient(0,y,0,y+112);grad.addColorStop(0,'#eef3faff');grad.addColorStop(.62,'#eef3fafa');grad.addColorStop(1,'#eef3fa00');g.fillStyle=grad;g.fillRect(0,y,width,112)
  }
  g.fillStyle=colors[0];g.fillRect(50,y+37,9,36)
  g.font='bold 34px "Microsoft YaHei UI"';g.fillStyle='#182435';g.textAlign='left'
  g.fillText('FBB '+cn,78,y+67)
  g.font='600 25px "Segoe UI"';g.fillStyle='#485c71'
  g.fillText(en,254,y+66)
  g.textAlign='right';g.font='25px "Microsoft YaHei UI"'
  g.fillText('QK100 Mk2    /    阳极银    ·    '+label,width-146,y+65)
  colors.forEach((color,j)=>{g.fillStyle=color;g.fillRect(width-124+25*j,y+44,21,21)})
 }
 fs.writeFileSync(path.join(root,name+'.png'),canvas.toBuffer('image/png'))
}
;(async()=>{
 await sheet('','compare','打字视角')
 await sheet('-Left','compare-left','左前斜视')
 await sheet('-Print','compare-print','字母区',true)
})().catch(e=>{console.error(e);process.exitCode=1})
