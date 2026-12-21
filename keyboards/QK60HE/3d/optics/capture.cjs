const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const dir=__dirname,out=path.resolve(dir,'../../../../../..'),ws=path.resolve(out,'../work/qk-f'),args=process.argv.slice(2);
(async()=>{
const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
try{
 const p=await browser.newPage({viewport:{width:1350,height:780}});
 p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,700))});p.on('pageerror',ex=>console.error(String(ex).slice(0,640)));
 await p.goto(require('url').pathToFileURL(path.join(out,'QK60HE-F.html')).href);
 await p.waitForFunction(()=>window.studio!=null,null,{timeout:13000});
 for(const id of args){
 if(id==='glb'){
 const chunks=[];await p.exposeFunction('sendPart',s=>{chunks.push(Buffer.from(s,'base64'))});
 const report=await p.evaluate(()=>studio.glb());
 console.log(report);const file=Buffer.concat(chunks);
 if(file.length!==report.bytes||report.sizes[0].some((x,i)=>Math.abs(x-report.sizes[1][i])>.002))throw Error('bad GLB');
 fs.writeFileSync(path.join(out,'QK60HE-F.glb'),file);fs.writeFileSync(path.join(dir,'exchange.json'),JSON.stringify(report,null,2));continue;
 }
 if(id==='ui'){await p.waitForTimeout(450);await p.screenshot({path:path.join(ws,'ui.png')});continue;}
 let [name,w,h,mode,mat,cut,hide]=id.endsWith('.json')?[]:id.split(',');
 const plan=id.endsWith('.json')?JSON.parse(fs.readFileSync(path.join(ws,id),'utf8')):[[name,name,+w||1200,+h||680,!!mode,null,!!cut,!!hide]];
 for(const [f,...arguments_] of plan){
 const s=await p.evaluate(a=>studio.photo(...a),arguments_);
 fs.writeFileSync(path.join(ws,f+'.png'),Buffer.from(s,'base64'));console.log(f);
 }
 }
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});