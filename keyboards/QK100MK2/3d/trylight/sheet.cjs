const fs=require('fs'),path=require('path'),{chromium}=require('playwright'),{pathToFileURL}=require('url')
const assert=require('assert'),crypto=require('crypto')
const dest=path.resolve(__dirname,'../../../../../..')
const r=path.resolve(process.argv[2])
const stock=require(path.join(r,'stock.json')),light=require(path.join(r,'light.json')),kit=require('./map.json')
const md5=filename=>crypto.createHash('sha256').update(fs.readFileSync(filename)).digest('hex')
const files=['QK100Mk2-03.html','QK100Mk2-Ancore-Light.html']
const report={html:files.map(name=>md5(path.join(dest,name))),views:{},palette:{}}
for (const [id,view] of Object.entries(light)){
 const eq=(a,b)=>assert.deepEqual(a,b,id)
 eq(stock[id].camera,view.camera);eq(stock[id].projection,view.projection)
 eq(stock[id].ids.map(k=>kit.links[k].id),view.ids)
 assert.equal(new Set(view.ids).size,100)
 report.views[id]={matrixDelta:0,keysets:100}
}
for (const c of Object.values(kit.links))report.palette[c.shade]=(report.palette[c.shade]||0)+1
const colors={shell:'#e7cfd4',wine:'#943248',slate:'#727e9a',olive:'#a39d88'}
const swatches=Object.values(colors).map(col=>'<i style="--bg:'+col+'"></i>').join('')
const head=`<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;font:16px "Segoe UI","Microsoft YaHei",sans-serif;color:#402f34;background:#faf5f3}
main{padding:34px 43px 30px}
header,h2,section{display:flex;align-items:center;justify-content:space-between}
header{padding-bottom:17px;border-bottom:1px solid #d6c4c4}
header b{font-size:28px;letter-spacing:-.62px;font-weight:650}header em{font-style:normal;font-size:21px;letter-spacing:.2px;margin-left:15px;font-weight:500;color:#845661}
header span{font-size:14px;letter-spacing:1.6px;color:#926973}
h2{font-size:20px;font-weight:600;margin:20px 0 14px}
h2 strong{font-weight:600}h2 strong:before{content:attr(data-no);display:inline-block;margin-right:17px;font:italic 22px Georgia;color:#a46472}
h2 small{font-size:15px;font-weight:400;color:#815b64;display:inline-flex;align-items:center;gap:5px;letter-spacing:.15px}
i{display:inline-block;border-radius:100%;width:18px;height:18px;background:var(--bg)}
small i:first-child{margin-left:10px}
.panel{border-radius:13px;overflow:hidden;background:radial-gradient(ellipse at 39% 20%,#fcf3ef 0,#eddfdc 58%,#e4d5d3 100%);height:424px}
img{display:block;width:100%}.panel img{position:relative;top:-68px}
footer{color:#865d67;font-size:14px;margin-top:16px}
section{gap:16px;align-items:flex-start}article{flex:1}article img{border-radius:12px;background:#ecdddb}article p{font-size:16px;margin:12px 0}
.single{background:radial-gradient(ellipse at 45% 15%,#fff6f4,#e4d4d3 95%)}
</style>`
const compare=head+`<main>
<header><b>QK100 Mk2<em>草莓粉</em></b><span>打字视角　 /　 同一机位与布光</span></header>
<h2><strong data-no="A">原配键帽</strong><small>草莓粉　·　双色 ABS</small></h2><div class="panel"><img src="stock-typing.png"></div>
<h2><strong data-no="B">安可拉的灯</strong><small>MONSTER LAB　·　金属漆 ${swatches}</small></h2><div class="panel"><img src="light-typing.png"></div>
<footer>试搭保留原配键位。Fn 位使用套内 1u 门廊主题键，退格、回车、Home 和左 Alt 换用同排主题键。</footer>
</main>`
const details=head+`<main>
<header><b>QK100 Mk2<em>草莓粉 × 安可拉的灯</em></b><span>ANCORE LIGHT　 /　 100 键装配</span></header>
<h2><strong data-no="01">金属漆与主题印花</strong><small>浅贝粉　酒红　蓝灰　橄榄灰 ${swatches}</small></h2><div class="panel"><img src="light-angled.png" style="top:-79px"></div>
<h2><strong data-no="02">近看细节</strong></h2>
<section><article><img src="light-detail.png"><p>左 Alt 灯饰与蓝灰 Shift</p></article><article><img src="light-enter.png"><p>双向灯退格与酒红主题回车</p></article><article><img src="light-num.png"><p>数字区与双屏</p></article></section>
</main>`
;(async()=>{
const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader']})
try{
 const p=await browser.newPage({viewport:{width:1406,height:470},deviceScaleFactor:1.7})
 for(const [tag,html] of [['Compare',compare],['Details',details],['Light',head+'<div class="single"><img src="light-typing.png"></div>']]){
  const destname=path.join(dest,'QK100Mk2-Ancore-'+tag+'.png')
  const src=path.join(r,tag+'.html')
  fs.writeFileSync(src,html)
  await p.goto(pathToFileURL(src).href)
  await p.evaluate(async()=>{await document.fonts.ready;await Promise.all(Array.from(document.images).map(i=>i.decode()))})
  await p.screenshot({path:destname,fullPage:true})
  console.log(destname);report[tag]=md5(destname)
 }
 const app=await browser.newPage({viewport:{width:1365,height:950}})
 const errors=[]
 app.on('pageerror',e=>errors.push(e.message))
 app.on('console',e=>{if(e.type()==='error')errors.push(e.text().slice(0,250))})
 await app.goto(pathToFileURL(path.join(dest,files[1])).href)
 await app.waitForFunction(()=>window.study)
 for (const code of ['KeyG','ShiftLeft','Enter','NumpadAdd','NumpadEnter','Space','Fn']){
   const positions=await app.evaluate(async code=>{
    const frame=(dt)=>new Promise(ok=>setTimeout(ok,dt))
    const k=study.caps.children.find(a=>a.name===code),u=study.mechanism.units[code]
    const value=()=>[k.position.z,u.moving.position.z,u.fixed.position.z]
    window.dispatchEvent(new KeyboardEvent('keydown',{code}));await frame(240)
    const down=value()
    window.dispatchEvent(new KeyboardEvent('keyup',{code}));await frame(330)
    return {down,up:value()}
   },code)
   assert.deepEqual(positions,{down:[-3.6,-3.6,0],up:[0,0,0]},code)
   report[code]=positions
 }
 assert.deepEqual(errors,[])
 fs.writeFileSync(path.join(r,'verification.json'),JSON.stringify(report,null,2))
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})