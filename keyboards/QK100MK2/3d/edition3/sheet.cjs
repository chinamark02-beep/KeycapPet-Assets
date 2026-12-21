const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{chromium}=require('playwright')
const output=path.resolve(__dirname,'../../../../../..')
const root=path.resolve(process.argv[2])
const shots=[
 ['bar','声律灯与触控面','浮雕字标 · 九段灯罩 · 深色网孔'],
 ['esc','独立灯光键','双槽 · 微孔高台 · 下沉键座'],
 ['lcd','交互彩屏','透明盖片 · 金属亮边 · 双键凹槽'],
 ['grid','RGB 点阵','反光嵌条 · 烟色盖片 · 六道横纹'],
 ['mechanical','拆帽观察','十字轴芯 · 固定上盖 · 开孔定位板'],
 ['stabilizer','左 Shift','双侧卫星轴 · 钢丝 · 中央主轴'],
 ['socket','键帽内侧','G 与左 Shift · 十字套筒 · 加强筋'],
 ['badge','底部标识','银色浮雕 · 菱纹底衬 · 配重分界']
]
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true})
 try{
 const p=await browser.newPage({viewport:{width:1780,height:640},deviceScaleFactor:1.25})
 const html=`<!DOCTYPE html><meta charset="utf-8"><style>*{box-sizing:border-box}
 body{background:#f7f3f2;font-family:"Segoe UI","Microsoft YaHei",sans-serif;color:#402c31;margin:0;padding:40px 44px}
 header,section{display:flex;align-items:center;justify-content:space-between}
 header{border-bottom:1px solid #d9c7c7;padding-bottom:20px}
 span{font-size:17px;color:#815661;letter-spacing:.6px}
 strong{font-size:36px;letter-spacing:-1px}b{font-size:21px}i{font-family:Georgia;font-style:normal;font-size:20px;color:#a36776;margin-right:17px}
 main{display:grid;grid-template-columns:1fr 1fr;gap:2px 26px}
 section{margin:24px 0 13px}
 div{height:318px;border-radius:12px;overflow:hidden;position:relative}
 img{position:absolute;width:938px;top:-125px;left:-51px}
 </style><header><strong>QK100 Mk2　草莓粉</strong><span>材质与结构　/　03</span></header>
 <main>${shots.map(([id,title,desc],i)=>'<article><section><b><i>0'+(i+1)+'</i>'+title+'</b><span>'+desc+'</span></section><div><img src="'+id+'.png"></div></article>').join('')}</main>`
 const f=path.join(root,'sheet.html')
 fs.writeFileSync(f,html)
 await p.goto(pathToFileURL(f).href)
 await p.evaluate(()=>Promise.all(Array.from(document.images).map(im=>im.decode())))
 await p.screenshot({path:path.join(output,'QK100Mk2-03-Details.png'),fullPage:true})
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})