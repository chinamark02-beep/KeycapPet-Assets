const fs=require('fs'),path=require('path'),sharp=require('sharp')
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const d=path.resolve(__dirname,'../../../../../../EVO75-Hose')
const work=path.resolve(d,'../../work/ice-hose')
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
async function sheet(pose){
 const w=1440,h=['novelty','detail'].includes(pose)?720:702,m=28,g=24,bar=92
 const {pic,text,save}=surface(w*2+g+m*2,(bar+h)*3+m+8)
 for(const [i,[id,cn,en]] of names.entries()){
  const x=m+i%2*(w+g),y=6+Math.floor(i/2)*(h+bar)
  text('0'+(i+1),x+2,y+48,31,'#708395',true)
  text(cn,x+73,y+45,41,'#1e2933',true)
  text(en,x+98+cn.length*41,y+48,32,'#546473')
  await pic(file(id,pose),x,y+bar,w,h)
 }
 await save(shots[pose])
}
async function same(){
 const w=1360,h=663,m=22,bar=92
 const {pic,text,save}=surface(w*2+m*3,h*2+bar+2*m)
 for(let i=0;i<2;i++){
  const x=m+i*(w+m)
  text(i?'橡皮管  ·  F1–F4 彩色个性键':'原配键帽',x+3,45,36,'#203348',true)
  text('EVO75   /   冰蓝',x+(i?515:186),45,27,'#547588')
  for(const [j,pose] of ['left','typing'].entries())await pic(file('EVO75-ice',pose,i?d:path.join(work,'stock-silk')),x,bar+j*(h+m),w,h)
 }
 await save('Ice')
}
async function reference(){
 const w=990,h=421,m=24,b=94,side=212
 const {pic,text,save}=surface(w*2+m*3+side,b+(m+h)*names.length)
 text('EVO75',m,b/2,31,'#203348',true)
 text('Qwertykeys  ·  官方配色参考',m+side,b/2,33,'#203348',true)
 text('Blender  ·  橡皮管试装',side+m*2+w,b/2,33,'#203348',true)
 for(const [i,[id,cn,en]] of names.entries()){
  const y=b+i*(h+m)
  text(cn,m,y+h/2-20,35,'#283948',true)
  text(en,m,y+h/2+26,25,'#617486')
  await pic(path.join(work,'reference',id.slice(6)+'.png'),side+m,y,w,h)
  await pic(file(id,'match'),side+m*2+w,y,w,h)
 }
 await save('Reference')
}
async function run(){
 const args=process.argv.slice(2)
 if(!args.length||args.includes('ref'))await reference()
 if(!args.length||args.includes('ice'))await same()
 for(const pose in shots)if(!args.length||args.includes(pose))await sheet(pose)
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
