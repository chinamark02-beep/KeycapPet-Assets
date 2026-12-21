const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path')
const {execFileSync}=require('child_process')
const dir=path.resolve(process.argv[2]),args=process.argv.slice(3)
const esbuild=process.env.NODE_PATH.split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(p=>fs.existsSync(p))
const src=execFileSync(esbuild,['project.js','--bundle','--minify','--format=iife','--target=es2021'],{cwd:__dirname,maxBuffer:6000000,encoding:'utf8',windowsHide:true})
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 try {
 const page=await browser.newPage({offline:true})
 page.on('pageerror',e=>console.error(String(e).slice(0,200)))
 await page.setContent('<canvas></canvas>')
 await page.addScriptTag({content:src})
 const meta=JSON.parse(fs.readFileSync(path.join(dir,'register.json')))
 for(let id of args){
  const data=fs.readFileSync(path.join(dir,id+'.glb')).toString('base64')
  for(let k=0;k<data.length;k+=1000000)await page.evaluate(s=>window.data64=(window.data64||'')+s,data.slice(k,k+1000000))
  let result=await page.evaluate(()=>window.load())
  console.log(id,result.meshes,result.keys,result.sliderName)
  fs.writeFileSync(path.join(dir,id+'-read.json'),JSON.stringify(result))
  for(let pose of (process.env.EVO75_DIAGNOSTIC?['match']:['match','areas','rear','left'])){
   let shot=await page.evaluate(([meta,pose])=>window.shot(meta,pose),[meta,pose])
   fs.writeFileSync(path.join(dir,id+'-'+pose+'.png'),Buffer.from(shot,'base64'))
  }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(String(e).slice(0,580));process.exitCode=1})
