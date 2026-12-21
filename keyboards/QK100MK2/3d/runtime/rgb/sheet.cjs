// Compare native (not WebGL) pixel output from two actual assemblies at equal scale.
const fs=require('fs'),path=require('path'),{spawnSync}=require('child_process')
const {pathToFileURL}=require('url'),{chromium}=require('playwright')
const [exe,output,...roots]=process.argv.slice(2).map(p=>path.resolve(p))
fs.mkdirSync(output,{recursive:true})
if(!roots.length)roots.push(...['stock-pink','ancore-light'].map(v=>path.resolve(__dirname,'../../builds',v)))
const samples=[
 ['01','打字视角','关闭背光','typing','-','off','0'],
 ['02','前斜视','常驻幻彩','front','-','rainbow','0.12'],
 ['03','打字视角','键入 S · 点阵与涟漪','typing','KeyS=6','ripple','0.084','KeyS@0']
]
const width=1100
let html=`<!DOCTYPE html><meta charset=utf-8><style>
 *{box-sizing:border-box}
 body{margin:0;padding:44px 60px 36px;color:#402e34;font-family:"Segoe UI","Microsoft YaHei UI",sans-serif;background:#f8f3f1}
 header,.bar,.pair{display:flex;align-items:baseline;justify-content:space-between}
 header{border-bottom:1px solid #dac9c6;padding-bottom:26px}
 h1{margin:0;font-size:42px;font-weight:600;letter-spacing:-1px}
 header span{font-size:22px;color:#855768}
 h2{font-size:26px;margin:26px 0 20px}
 .pair>div{width:${width}px}
 .pair>article{width:${width}px;background:#eee4e2;border-radius:17px;overflow:hidden;position:relative;height:364px}
 article img{position:absolute;width:100%;top:50%;transform:translateY(-50%)}
 .bar{font-size:22px;margin:20px 0 12px}
 .bar b{font-weight:500}
 .bar span{color:#956073;font-size:20px}
 .bar i{font-style:normal;font-size:18px;color:#956073;margin-right:18px;letter-spacing:2px}
 footer{border-top:1px solid #dac9c6;margin-top:26px;padding-top:19px;color:#825968;font-size:19px}
 </style><header><h1>QK100 Mk2　草莓粉</h1><span>KeycapPet　/　1.9.0</span></header>
 <div class=pair><div><h2>草莓粉原配</h2></div><div><h2>安可拉的灯　·　Ancore Light</h2></div></div>`
for (const [i,title,mode,...args] of samples){
 html+='<div class=bar><b><i>'+i+'</i>'+title+'</b><span>'+mode+'</span></div><div class=pair>'
 for(const [j,root] of roots.entries()){
  const fn=i+'-'+j+'.png'
  const result=spawnSync(exe,['--self-test-view',root,args[0],path.join(output,fn),String(width),'color','100',...args.slice(1)],{windowsHide:true})
  if(result.status!==0)throw new Error(fn+': '+result.stderr)
  html+='<article><img src="'+fn+'"></article>'
 }
 html+='</div>'
}
html+='<footer>使用 Windows 客户端原生合成器输出，同排两款键帽采用相同机位、灯光时刻与按压状态。灯效为演示拟合。</footer>'
const file=path.join(output,'native-pair.html')
fs.writeFileSync(file,html)
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true})
 try{
 const page=await browser.newPage({viewport:{width:2352,height:560}})
 await page.goto(pathToFileURL(file).href)
 await page.evaluate(()=>Promise.all(Array.from(document.images).map(i=>i.decode())))
 await page.screenshot({path:path.join(output,'Native-Pair.png'),fullPage:true})
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
