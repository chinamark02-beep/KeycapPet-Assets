const fs=require('fs'),path=require('path'),sharp=require('sharp')
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const d=path.resolve(__dirname,'../../../../../../EVO75-Finish-B')
const b=path.resolve(d,'../EVO75-Hose/Banana-B/selected')
const names=JSON.parse(fs.readFileSync(path.join(__dirname,'../ice-hose/catalog.json'),'utf8'))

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
const mixes=[['ice-hose','冰蓝','橡皮管',13],['sage-hose','浅绿','橡皮管',13],['ice-skyline','冰蓝','天际线',32]]
const dark='#182430',grey='#516373',sub='#60798e'
async function trio(type){
 const w=1332,h=650,m=26,g=16,bar=87
 const {pic,text,save}=surface(2*w+2*m+g,3*(bar+h)+m+6)
 for(const [k,[id,cn,cap,count]] of mixes.entries()){
  const y=6+k*(bar+h),other=m+w+g
  const both=type==='Mixes',lens=type==='Details'?'novelty':'typing'
  text('0'+(k+1),m,y+46,29,sub,true)
  text(both?('EVO75  '+cn+'   ×   '+cap):('EVO75  '+cn+'   /   原装'),m+64,y+43,37,dark,true)
  text(both?'左前透视':(lens==='typing'?'打字视角':'F 区特写'),m+w-45,y+45,27,grey,false,true)
  text(both?'打字视角':cap+(count===13?'   /   彩色键':'   /   深浅蓝键'),other,y+43,34,dark,true)
  text('换装 '+count+' 颗    ·    保留原装 '+(80-count)+' 颗',other+w,y+46,29,grey,false,true)
  await pic(file('EVO75-'+(both?id:id.split('-')[0]+'-stock'),both?'left':lens),m,y+bar,w,h)
  await pic(file('EVO75-'+id,lens),other,y+bar,w,h)
 }
 await save(type)
}
async function six(stock){
 const w=1360,h=664,m=26,g=16,bar=88
 const {pic,text,save}=surface(2*w+m*2+g,3*(bar+h)+m+6)
 for(const [idx,[id,cn,en]] of names.entries()){
  const x=m+idx%2*(w+g),y=6+Math.floor(idx/2)*(h+bar)
  text(cn,x,y+43,40,dark,true)
  text(en,x+cn.length*41+23,y+46,30,grey)
  text(stock?'EVO75   /   原装键帽':'EVO75   /   橡皮管全套',x+w,y+45,26,sub,false,true)
  await pic(file(id+(stock?'-stock':''),'left'),x,y+bar,w,h)
 }
 await save(stock?'Six':'Six-Hose')
}
async function proof(){
 const w=1152,h=562,m=22,bh=96,lab=164
 const {pic,text,save}=surface(2*w+lab+3*m,bh+(h+m)*6)
 text('EVO75',m,48,33,sub,true)
 text('B 版参考   /   Nano Banana',lab+m,47,34,dark,true)
 text('材质回调   /   Blender Cycles',lab+2*m+w,47,34,dark,true)
 for(const [i,[id,cn,en]] of names.entries()){
  const y=bh+(h+m)*i
  text(cn,m,y+h/2-17,32,dark,true)
  text(en,m,y+h/2+24,21,grey)
  await pic(path.join(b,id.slice(6)+'-left.jpeg'),lab+m,y,w,h)
  await pic(file(id,'left'),lab+2*m+w,y,w,h)
 }
 await save('CompareB')
}
;(async()=>{
 if(process.argv[2]!=='six')for(const id of ['Mixes','Originals','Details'])await trio(id)
 if(process.argv[2]!=='mix'){await six(true);await six(false);await proof()}
})().catch(e=>{console.error(e);process.exitCode=1})