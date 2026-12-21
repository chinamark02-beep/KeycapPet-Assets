// Lay out the actual camera outputs without retouching, resampling or recolouring them.
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{chromium}=require('playwright')
const output=path.resolve(process.argv[2]||'outputs')
const base='QK100Mk2-Silver-TUT'
const sets=[['section6','土酱对空六课',['e1ded6','497e7b','403e3d']],['designer','土酱设计狗',['f4e9e0','345338','ba6b5d']],['admin','土酱管理员',['ccd2d8','33373e','f1d631']]]
const strip=sets.map(([id,name,colors],index)=>`<figure><figcaption><i>0${index+1}</i><strong>${name}</strong><span>${colors.map(c=>'<b style="background:#'+c+'"></b>').join('')}</span></figcaption><a target="_blank" href="${base}-${id}.png"><img alt="${name}装机图" src="${base}-${id}.png" data-id="${id}"></a></figure>`).join('')
const file=path.join(output,base+'-Compare.html')
fs.writeFileSync(file,`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>亮银 QK100 Mk2 · 土酱试装</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f8fafb;color:#172838;font:16px/1.45 "Segoe UI","Microsoft YaHei",sans-serif}
nav,figcaption,span{display:flex;align-items:center;flex-wrap:wrap;gap:10px}
nav{padding:18px 3%;background:#f8fafbf5;position:sticky;top:0;z-index:3;border-bottom:1px solid #cdd6e0}
nav strong{margin-right:auto}button,nav a{cursor:pointer;font:inherit;color:inherit;background:none;padding:6px 12px;border:0;border-radius:8px;text-decoration:none}
button[aria-pressed=true],nav a:hover,button:hover{background:#203c52;color:white}
main{max-width:1220px;margin:auto}figure{margin:0;position:relative}
img{display:block;width:100%}figcaption{position:absolute;left:3%;top:3%;font-size:clamp(12px,1.8vw,22px);gap:.6em;line-height:1.2;pointer-events:none}
i{font:600 .73em/1 'Segoe UI',sans-serif;color:#557085;letter-spacing:.1em}span{gap:3px}b{width:1em;height:.55em;border-radius:2px;box-shadow:inset 0 0 0 1px #34455c18}
@media(max-width:680px){nav{font-size:13px;gap:4px;padding:8px}button,nav a{padding:5px}figcaption{top:1.1%;font-size:2.05vw}}
body.detail figcaption,body.top figcaption{position:static;padding:14px 18px;background:#f8fafb}
body.detail main{max-width:940px}
</style>
<nav><strong>QK100 Mk2　/　亮银</strong><button aria-pressed="true" data-view="">打字</button><button data-view="-Front">右前</button><button data-view="-Top">俯视</button><button data-view="-Detail">细节</button><a href="${base}.html">切换至三维 ↗</a></nav><main>${strip}</main>
<script>
for(const button of document.querySelectorAll('button'))button.onclick=()=>{
 const suffix=button.dataset.view
 document.body.className=suffix.slice(1).toLowerCase()
 for(const b of document.querySelectorAll('button'))b.setAttribute('aria-pressed',b===button)
 for(const image of document.images)image.parentElement.href=image.src='${base}-'+image.dataset.id+suffix+'.png'
 window.scrollTo(0,0)
}
</script></html>`)
async function run(){
 const browser=await chromium.launch({headless:true,executablePath:process.env.KEYCAPPET_BROWSER})
 try{
  const p=await browser.newPage({viewport:{width:1220,height:1650},deviceScaleFactor:2,offline:true})
  await p.goto(pathToFileURL(file).href)
  for(const name of ['','-Front','-Top','-Detail']){
   await p.locator('button[data-view="'+name+'"]').click()
   await p.evaluate(async()=>{await document.fonts.ready;await Promise.all(Array.from(document.images,i=>i.decode()))})
   if(!name)await p.locator('main').screenshot({path:path.join(output,base+'-Compare.png')})
  }
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})