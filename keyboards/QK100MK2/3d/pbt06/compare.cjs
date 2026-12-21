// Create a local comparison page from the fixed, full-resolution studio views.
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url')
const root=path.resolve(process.argv[2])
const file=path.join(root,'index.html')
const sets=[['nova','怪物超新星','Color 03',['#492e26','#ce9f83','#dd7051','#e7dfdc']],['skyline','土酱天际线','Skyline',['#315ba7','#2877bc','#fcfaf8']]]
const shots=[['','打字'],['-Front','右前方'],['-Left','左前方'],['-Top','俯视'],['-Detail','字母区'],['-Panel','屏幕与导航区']]
const page=`<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QK100 Mk2 阳极亮银 · 两套 PBT 热升华键帽</title>
<style>
*{box-sizing:border-box}body{background:#eff2f6;color:#15273d;margin:0;font:15px/1.45 "Microsoft YaHei",sans-serif}
main{max-width:1550px;margin:auto;width:95%;padding:26px 0}
header,nav,.row,footer,.links{display:flex;align-items:center;gap:12px;flex-wrap:wrap;justify-content:space-between}
header{padding-bottom:18px;border-bottom:1px solid #c8d0db}
h1{font-size:clamp(20px,2.1vw,32px);letter-spacing:-.5px;margin:4px 0 0}
small{font:600 12px/1.2 Arial;letter-spacing:2px;color:#58708c}
a{color:#174671;text-decoration:none}a:hover{text-decoration:underline}
.links a{padding:9px 18px;border:1px solid #c3cedb;border-radius:7px;font-size:14px}
.links a:first-child{background:#19344f;color:white;border-color:transparent}
nav{justify-content:start;gap:4px;margin:16px 0}
button{font:inherit;color:#32445d;padding:7px 16px;cursor:pointer;border:none;border-radius:30px;background:none}
button[aria-pressed=true]{background:#d4dfec;color:#0e3e6c;font-weight:bold}button:hover{background:#dfe7f0}
section{display:grid;gap:14px;grid-template-columns:1fr 1fr}
article{overflow:hidden;border-radius:12px;background:white;box-shadow:0 2px 6px #132e4510}
.row{padding:15px 17px;gap:8px;justify-content:flex-start}
strong{font-size:18px}span{color:#607086}i{display:block;width:21px;height:21px;background:var(--c);border:1px solid #0001;border-radius:50%}
.swatch{display:flex;gap:5px;margin-left:auto}
img{width:100%;height:auto;display:block;background:#dfe7f1}article img{cursor:zoom-in}
footer{color:#53687e;margin:15px 1px;font-size:14px}
aside{font-size:13px;margin-top:24px;color:#53687e;border-top:1px solid #cfdae5;padding:12px 0}
@media(max-width:1050px){section{grid-template-columns:1fr}nav{gap:2px}button{font-size:14px;padding:6px 11px}}
@media(max-width:540px){.links a{padding:6px 9px;font-size:13px}.row{padding:9px}strong{font-size:16px}i{width:15px;height:15px}}
.sheet main{margin:auto;padding:20px 0;width:96%;max-width:none}.sheet header,.sheet nav,.sheet aside,.sheet footer{display:none}
.sheet header{display:none}.sheet .row{height:81px;padding:0 27px}.sheet strong{font-size:30px}.sheet span{font-size:23px;margin-left:12px}
.sheet .swatch{gap:9px}.sheet i{width:28px;height:28px}.sheet section{grid-template-columns:1fr;gap:21px}
.sheet .row:after{content:"QK100 MK2   /   阳极亮银   ·   PBT 热升华";font-size:22px;color:#405570;margin-left:18px}
</style>
<main>
<header><div><small>KEYCAPPET　 /　 PBT 热升华</small><h1>QK100 Mk2 · 阳极亮银</h1></div><div class="links"><a href="QK100.html">三维试装与试敲 ↗</a><a href="Keycaps.html">单颗与全套模型 ↗</a><a href="PBT-Keycaps.zip">下载模型包</a></div></header>
<nav aria-label="查看角度">${shots.map(([suffix,label])=>'<button data-id="'+suffix+'">'+label+'</button>').join('')}</nav>
<section>${sets.map(([tag,title,ver,colors])=>'<article><div class="row"><strong>'+title+'</strong><span>'+ver+'</span><div class="swatch">'+colors.map(color=>'<i style="--c:'+color+'"></i>').join('')+'</div></div><a href="QK100-'+tag+'.png"><img data-stem="QK100-'+tag+'" alt="'+title+'"></a></article>').join('')}</section>
<footer>点击图片查看原尺寸渲染。两组共用同一机位、银壳、灯位和曝光。<a href="QK100.html#skyline">直接试装天际线 ↗</a></footer>
<aside>超新星选用 Color 03 橙红 Esc，Z 行保留 Base 01。End、Delete、PgUp、PgDn 依照 QK100 键位调整排高。天际线采用同排增补，PgDn 使用 CDU 键面。两套配色和表面参数按配列图拟合。</aside>
</main>
<script>
function pose(name){
 for(const b of document.querySelectorAll('button'))b.setAttribute('aria-pressed',b.dataset.id===name)
 for(const im of document.images){const f=im.dataset.stem+name+'.png';im.parentNode.href=f;im.src=f}
}
for(const b of document.querySelectorAll('button'))b.onclick=()=>pose(b.dataset.id)
pose('')
</script></html>`
fs.writeFileSync(file,page)
async function test(){
 const b=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--disable-background-networking']})
 try{
  const p=await b.newPage({offline:true,viewport:{width:1480,height:840}})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  await p.goto(pathToFileURL(file).href)
  const wait=()=>p.evaluate(()=>Promise.all(Array.from(document.images,i=>i.decode())))
  for(const [i,[key]] of shots.entries()){
    await p.locator('nav button').nth(i).click();await wait()
    if(i===0)await p.screenshot({path:path.join(process.argv[3],'gallery.png')})
  }
  await p.setViewportSize({width:390,height:800})
  if(await p.evaluate(()=>document.body.scrollWidth>innerWidth))throw Error('overflow')
  await p.setViewportSize({width:1680,height:900})
  await p.evaluate(()=>{document.body.classList.add('sheet');pose('')})
  await wait()
  await p.screenshot({path:path.join(root,'Compare.png'),fullPage:true})
  if(errors.length)throw Error(errors.join(','))
 }finally{await b.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1})