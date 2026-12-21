const fs=require('fs'),path=require('path'),sharp=require('sharp')
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const d=path.resolve(__dirname,'../../../../../../EVO75-Designer')
const b=path.resolve(d,'../EVO75-Finish-B')


const file=(id,pose,root=d)=>path.join(root,'images',id+'-'+pose+'.png')
function surface(W,H){
 const art=createCanvas(W,H),ctx=art.getContext('2d')
 ctx.fillStyle='#f8f9fa';ctx.fillRect(0,0,W,H)
 const text=(s,x,y,size,clr='#222b37',bold=false,right=false)=>{
  ctx.font=(bold?'bold ':'')+size+'px "Microsoft YaHei UI"'
  ctx.textAlign=right?'right':'left';ctx.textBaseline='middle';ctx.fillStyle=clr;ctx.fillText(s,x,y)
 }
 async function pic(name,x,y,w,h){
  const buffer=await sharp(name).resize(w,h,{fit:'contain',background:'#f8f9fa'}).removeAlpha().png().toBuffer()
  ctx.drawImage(await loadImage(buffer),x,y)
 }
 async function save(name){await fs.promises.writeFile(path.join(d,name+'.png'),await art.encode('png')); console.log(name,W,H)}
 return {text,pic,save}
}

const kits=[['light','暖银','First Light'],['gold','砂金','Sand Gold']]
async function grid(id,rows){
 const w=1540,h=752,m=28,g=20,bar=99
 const {pic,text,save}=surface(2*w+m*2+g,bar+2*h+g+m)
 for (const [i,[key,cn,en]] of kits.entries()){
  const x=m+i*(w+g)
  text('EVO75   '+cn,x,51,42,'#29251f',true)
  text(en,x+310,54,29,'#776959')
  text(id==='Originals'?'上方原装    /    下方土酱设计狗':'土酱设计狗    /    TUTKEYS',x+w-4,55,30,'#835443',true,true)
  for(const [r,pose] of rows.entries()){
   const stock=id==='Originals'&&r===0
   await pic(file('EVO75-'+key+(stock?'-stock':'-dog'),pose,stock?b:d),x,bar+r*(h+g),w,h)
  }
 }
 await save(id)
}
;(async()=>{
 await grid('Pair',['left','typing'])
 await grid('Originals',['typing','typing'])
 await grid('Details',['novelty','detail'])
 await grid('Views',['top','front'])
})().catch(e=>{console.error(e);process.exitCode=1})
