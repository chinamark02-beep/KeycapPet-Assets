// Invoke from any cwd. Dependencies: esbuild CLI, three 0.174, playwright-core.
// All browser requests are fulfilled locally in memory.
const fs=require('node:fs'), path=require('node:path');
const {execFileSync}=require('node:child_process');
const {chromium}=require('playwright-core');
const kits={
  'DP104-Blue':104,'DP104-Grey':104,'DP104-Silver':104,
  'EVO75-Gold':80,'EVO75-Ice':80,'EVO75-Light':80,'EVO75-Sage':80,
  'QK100MK2-Blue':100,'QK100MK2-Pink':100,'QK100MK2-Silver':100,
  'EVO80-Owner-Mix':88,'Kick75-nSA':80,'NUT65-CU-Owner-Set':67,
};
function source(kit){
  const [name,tone]=kit.split('-');
  if(name==='DP104') return path.resolve(__dirname,'../keyboards/DP104/3d/caps/3d/model/DP104-'+tone.toLowerCase()+'-caps.glb');
  if(name==='EVO75'){
    const base=process.env.STOCK_EVO75_DIR||path.resolve(__dirname,'../keyboards/EVO75/3d/anodized/models');
    return path.join(base,'EVO75-'+tone.toLowerCase()+'.glb');
  }
}
async function run(){
  const review=process.env.STOCK_REVIEW_DIR;
  if(review) fs.mkdirSync(review,{recursive:true});
  const names=process.argv.length>2?process.argv.slice(2):Object.keys(kits);
  for(const kit of names) if(!Object.hasOwn(kits,kit)) throw Error('Unknown kit '+kit);
  const localBin=path.join(__dirname,'node_modules/esbuild',process.platform==='win32'?'esbuild.exe':'bin/esbuild');
  const bundle=execFileSync(process.env.ESBUILD||(fs.existsSync(localBin)?localBin:'esbuild'),[
    path.join(__dirname,'stock_finish_build.js'),'--bundle','--format=iife','--global-name=stock',
  ],{encoding:'utf8',windowsHide:true,maxBuffer:64*1024**2});
  const browser=await chromium.launch({headless:true,executablePath:process.env.KEYCAPPET_BROWSER});
  try{
    for(const kit of names){
      const page=await browser.newPage();
      page.on('console',m=>{if(m.type()==='error')console.error(m.text());});
      let data;
      await page.route('**/*',route=>{
        const req=route.request(), url=new URL(req.url());
        if(url.pathname==='/') return route.fulfill({contentType:'text/html',body:'<!doctype html>'});
        if(url.pathname==='/source.glb') return route.fulfill({path:source(kit)});
        if(review&&/^\/(before|after|reverse)\.png$/.test(url.pathname)&&req.method()==='POST'){
          fs.writeFileSync(path.join(review,kit+'-'+url.pathname.slice(1)),req.postDataBuffer());
          return route.fulfill({body:'ok'});
        }
        if(url.pathname==='/finished.glb'&&req.method()==='POST'){
          data=req.postDataBuffer();
          return route.fulfill({body:'ok'});
        }
        return route.abort();
      });
      await page.goto('http://localhost/');
      await page.addScriptTag({content:bundle});
      const report=await page.evaluate(args=>stock.build(...args),[kit,kits[kit],!!review]);
      if(!data||data.readUInt32LE(8)!==data.length) throw Error('Invalid GLB transfer '+kit);
      const out=path.join(process.env.STOCK_OUTPUT_DIR||__dirname,kit,'3d/model');
      fs.mkdirSync(out,{recursive:true});
      fs.writeFileSync(path.join(out,kit.toLowerCase()+'.glb'),data);
      console.log(kit,JSON.stringify({...report,bytes:data.length}));
      await page.close();
    }
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
