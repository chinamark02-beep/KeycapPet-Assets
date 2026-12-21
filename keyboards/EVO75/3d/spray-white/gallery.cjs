const {chromium}=require('playwright-core'),sharp=require('sharp'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict')
const out=path.resolve(__dirname,'../../../../../../EVO75-White'), scratch=path.resolve(out,'../../work/evo-white')
const list=JSON.parse(fs.readFileSync(path.join(__dirname,'catalog.json'),'utf8')).slice(0,6)
const html=path.join(out,'Compare.html')
;(async()=>{
 const imgs=[]
 for(const [id] of list){
  const set={}
  for(const pose of ['left','typing','top','front','detail']){
   const img=sharp(path.join(out,'images',id+'-'+pose+'.png'))
   const data=await img.metadata()
   assert.equal(data.width,2560)
   set[pose]=(await img.webp({quality:95,effort:3,smartSubsample:true}).toBuffer()).toString('base64')
  }
  imgs.push(set)
 }
 fs.writeFileSync(html,fs.readFileSync(path.join(__dirname,'compare.html'),'utf8').replace('__CATALOG__',JSON.stringify(list)).replace('__ART__',JSON.stringify(imgs)))
 const br=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--disable-background-networking']})
 try{
  const page=await br.newPage({offline:true,viewport:{width:1240,height:780}})
  const err=[];page.on('pageerror',e=>err.push(e.message))
  await page.goto(pathToFileURL(html).href)
  const wait=()=>page.evaluate(async()=>{await Promise.all([...document.images].map(img=>img.decode()));if(document.body.scrollWidth>innerWidth||a.value===b.value)throw Error('bad comparison')})
  await wait()
  await page.screenshot({path:path.join(scratch,'compared.png')})
  await page.click('#flip');await page.selectOption('#a','3');await wait()
  for(const [id] of list.entries()){
   await page.selectOption('#b',String(id));await wait()
   for(const key of ['left','typing','top','front','detail']){await page.click('[data-pose="'+key+'"]');await wait()}
  }
  await page.setViewportSize({width:390,height:800})
  for(const p of [1000,0,500]){await page.click('[data-pos="'+p+'"]');assert.equal(await page.inputValue('#slider'),String(p));await wait()}
  await page.screenshot({path:path.join(scratch,'mobile.png')})
  assert.deepEqual(err,[])
  console.log(fs.statSync(html).size,'bytes, tested all 30 views')
 }finally{await br.close()}
})().catch(e=>{console.error(String(e).slice(0,320));process.exitCode=1})
