const fs=require('fs'),path=require('path'),sharp=require('sharp')
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const a=path.resolve(__dirname,'../../../../../../EVO75-Hose')
const work=path.resolve(a,'../../work/ice-hose')
const d=path.join(a,'Banana-B')
const names=JSON.parse(fs.readFileSync(path.join(__dirname,'catalog.json'),'utf8'))
const shots={left:'Compare',typing:'Typing',novelty:'Details',detail:'Controls',front:'Front'}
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

const bfile=(key,view)=>['jpeg','png'].map(ext=>path.join(d,'selected',key+'-'+view+'.'+ext)).find(x=>fs.existsSync(x))
const getSrc=(key,view,slot)=>{
 if(slot==='B')return bfile(key,view)
 if(slot==='official')return path.join(work,'reference',key+'-full.png')
 if(view==='left')return path.join(a,'images','EVO75-'+key+'-left.png')
 return path.join(work,'bananaB/wide/images','EVO75-'+key+'-match.png')
}
async function gallery(view){
 const left=view==='left', w=1440,h=left?702:679,m=24,bar=90,offset=9
 const {pic,text,save}=surface(2*w+m*3,3*(h+bar)+m+offset)
 for (const [i,[id,cn,en]] of names.entries()){
  const x=m+(i%2)*(m+w),y=offset+Math.floor(i/2)*(h+bar)
  text('0'+(i+1),x+5,y+45,29,'#63768a',true)
  text(cn,x+70,y+43,39,'#1c2735',true)
  text(en,x+96+cn.length*39,y+46,31,'#53687b')
  await pic(bfile(id.slice(6),view),x,y+bar,w,h)
 }
 await save(left?'B-Left':'B-Official')
}
async function chart(view){
 const left=view==='left',w=left?1220:1060,h=left?595:500,side=186,m=21,bar=100
 const labels=left?['A   /   Blender','B   /   Nano Banana']:['Qwertykeys   /   官方原配','A   /   Blender','B   /   Nano Banana']
 const {pic,text,save}=surface((w+m)*labels.length+side+m,names.length*(h+m)+bar)
 text('EVO75',m,bar/2,32,'#213548',true)
 for(const [i,caption] of labels.entries())text(caption,m+side+i*(w+m),bar/2,35,'#233d56',true)
 for(const [i,[id,cn,en]] of names.entries()){
  const y=bar+i*(h+m)
  text(cn,m,y+h/2-22,36,'#172838',true)
  text(en,m,y+h/2+23,24,'#537089')
  for(const [j,slot] of (left?['A','B']:['official','A','B']).entries())await pic(getSrc(id.slice(6),view,slot),m+side+j*(m+w),y,w,h)
 }
 await save(left?'Left-AB':'Color-Check')
}
async function run(){
 for(const pose of process.argv.slice(2)){
  await gallery(pose)
  await chart(pose)
 }
}
run().catch(err=>{console.error(err);process.exitCode=1})
