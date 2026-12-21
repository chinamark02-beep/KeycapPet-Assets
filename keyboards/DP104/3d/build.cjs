const path=require('path'),fs=require('fs'),{execFileSync}=require('child_process')
const {chromium}=require('playwright-core')
const exe=process.env.ESBUILD||(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(f=>fs.existsSync(f))||'esbuild'
const [dest,...names]=process.argv.slice(2)
fs.mkdirSync(dest,{recursive:true})
const code=execFileSync(exe,['assembly.js','--bundle','--minify','--target=es2021','--format=iife','--loader:.png=dataurl'],{cwd:__dirname,maxBuffer:65e6,windowsHide:true,encoding:'utf8'})
;(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.KEYCAPPET_BROWSER,args:['--disable-background-networking']})
 try{
 const tab=await browser.newPage({offline:true})
 tab.on('pageerror',e=>console.log(e.message.slice(0,300)))
 await tab.addScriptTag({content:code})
 let chunks=[]
 await tab.exposeFunction('outputPart',chunk=>chunks.push(Buffer.from(chunk,'base64')))
 for(const color of names.length?names:['grey','silver','blue']){
  chunks=[]
  const size=await tab.evaluate(c=>window.writeModel(c),color)
  const buf=Buffer.concat(chunks)
  if(size!==buf.length||buf.readUInt32LE(8)!==size)throw Error('export size')
  fs.writeFileSync(path.join(dest,color+'.glb'),buf)
  console.log(color,size)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e.toString().slice(0,800));process.exitCode=1})
