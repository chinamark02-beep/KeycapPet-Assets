// Side-by-side RGB samples from the client, independent of Three.js.
// node sheet.cjs KeycapPet.exe output assets/keyboards
const fs=require('fs'), path=require('path'), {spawnSync}=require('child_process')
const {pathToFileURL}=require('url'), {chromium}=require('playwright')
const [exe,output,base]=process.argv.slice(2).map(p=>path.resolve(p))
if(!base)throw Error('Expected executable, output folder and keyboard root')
fs.mkdirSync(output,{recursive:true})
const finishes=[
 ['pink','草莓粉','Strawberry Pink','#c98895'],
 ['blue','海蓝','Aquamarine Blue','#4671b1'],
 ['silver','亮银','Radiant Silver','#8d959d']
]
const packageRoot=fs.existsSync(path.join(base,'qk100mk2-pink','keyboard.json'))
const folderPrefix=packageRoot?'qk100mk2-':'stock-'
const samples=[
 ['01','打字视角','关闭背光','typing','-','off','0'],
 ['02','前斜视','常驻幻彩','front','-','rainbow','0.12'],
 ['03','左斜视','按下 S 键　·　涟漪传播 84 ms','left','KeyS=6','ripple','0.084','KeyS@0']
]
const width=940
let html=`<!doctype html><meta charset="utf-8"><style>
 *{box-sizing:border-box}
 body{margin:0;padding:52px 68px 32px;color:#222836;font-family:"Segoe UI","Microsoft YaHei UI",sans-serif;background:#e9ecef}
 header,.row,.titles{display:flex;align-items:baseline;justify-content:space-between}
 header{padding-bottom:28px;border-bottom:1px solid #b7bec8}
 h1{margin:0;font-size:52px;font-weight:600;letter-spacing:-1px}
 header span{font-size:26px;color:#546171}
 .titles div{width:${width}px;font-size:33px;font-weight:600;margin:28px 0}
 .titles em{font-size:25px;margin-left:20px;font-weight:400;font-style:normal;color:#546171}
 .titles i{display:inline-block;width:22px;height:22px;border-radius:50%;margin-right:16px}
 .row img{display:block;width:${width}px}
 .mode{font-size:25px;border-top:1px solid #b7bec8;padding:24px 0 16px}
 .mode b{font-weight:600}
 .mode span{margin-left:30px;color:#4b586a}
 .mode i{font-size:23px;font-style:normal;margin-right:24px;letter-spacing:1px;color:#667182}
 footer{border-top:1px solid #b7bec8;padding-top:22px;color:#536072;font-size:22px}
 </style><header><h1>QK100 Mk2　原配灯效</h1><span>KeycapPet　/　1.10.0</span></header><div class=titles>`
for(const [,cn,en,color] of finishes)
 html+='<div><i style="background:'+color+'"></i>'+cn+'<em>'+en+'</em></div>'
html+='</div>'
for(const [i,title,mode,view,...args] of samples){
 html+='<div class=mode><i>'+i+'</i><b>'+title+'</b><span>'+mode+'</span></div><div class=row>'
 for(const [finish] of finishes){
  const root=path.join(base,folderPrefix+finish), fn=i+'-'+finish+'.png'
  const result=spawnSync(exe,['--self-test-view',root,view,path.join(output,fn),String(width),'color','100',...args],{windowsHide:true})
  if(result.status!==0)throw Error(fn+' failed '+result.stderr)
  html+='<img src="'+fn+'">'
 }
 html+='</div>'
}
html+='<footer>由 Windows 客户端直接输出。同排保持机位、尺寸、曝光、按键状态与灯光时刻一致。RGB 为演示效果。</footer>'
const file=path.join(output,'native-rgb.html')
fs.writeFileSync(file,html)
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true})
 try{
  const page=await browser.newPage({viewport:{width:3*width+196,height:560}})
  await page.goto(pathToFileURL(file).href)
  await page.evaluate(()=>Promise.all(Array.from(document.images).map(i=>i.decode())))
  await page.screenshot({path:path.join(output,'Native-RGB.png'),fullPage:true})
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
