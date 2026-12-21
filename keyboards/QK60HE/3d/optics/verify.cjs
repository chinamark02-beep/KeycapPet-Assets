const fs=require('fs'),path=require('path'),{chromium}=require('playwright'),assert=require('assert');
const dir=__dirname,out=path.resolve(dir,'../../../../../..'),ws=path.resolve(out,'../work/qk-f');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 const p=await browser.newPage({viewport:{width:1392,height:880}}),errs=[];
 p.on('pageerror',ex=>errs.push(String(ex)));
 p.on('console',m=>{if(m.type()==='error')errs.push(m.text().slice(0,200))});
 p.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ABORTED'))errs.push(r.url().slice(-80))});
 await p.goto(require('url').pathToFileURL(path.join(out,'QK60HE-F.html')).href);
 await p.waitForFunction(()=>window.studio?.kit.items.length===61);
 const run=s=>p.evaluate(s);
 for(const id of ['rf','rb','lb','lf','top','bottom','right','window','turn','latch','left','rear','front','stem','overview']){
 await p.click('[data-id='+id+']');await p.waitForTimeout(80);
 assert(await p.locator('[data-id='+id+']').evaluate(e=>e.classList.contains('on')));}
 const sides=()=>run(()=>studio.board.children[0].children.filter(o=>o.visible && o.userData.category==='side').length);
 await p.click('[data-id=window]');const saved=await sides();assert(saved>0);
 await p.click('#unframe');assert(await sides()===0);await p.click('#unframe');assert(await sides()===saved);
 await p.click('[data-id=stem]');
 const h=()=>run(()=>{const item=studio.kit.items.find(i=>i.code==='KeyH');return [item.cap.visible,item.stem.position.y]});
 assert(!(await h())[0]);
 await p.click('#peel');assert((await h())[0]);
 await run(()=>{const h=studio.kit.items.find(i=>i.code==='KeyH');window.lowest=0;const t=performance.now();
   function track(){window.lowest=Math.min(window.lowest,h.stem.position.y);if(performance.now()-t<4200)requestAnimationFrame(track)}
   track()});
 await p.keyboard.press('h');await p.waitForFunction(()=>window.lowest<-.1,null,{timeout:6500});
 await p.waitForFunction(()=>Math.abs(studio.kit.items.find(i=>i.code==='KeyH').stem.position.y)<.005,null,{timeout:10000});assert(Math.abs((await h())[1])<.005);
 await p.click('#facet');assert(await run(()=>!document.querySelector('#legend').hidden && studio.board.children[0].children[0].material.isShaderMaterial));
 await p.click('#ink');assert(await run(()=>document.querySelector('#legend').hidden && studio.board.children[0].children[0].material.isMeshStandardMaterial));await p.click('#ink');
 for(const id of ['case','pop','ink','reset'])await p.click('#'+id);
 await p.click('[data-id=window]');await p.click('#facet');
 const box=await p.locator('#scene').boundingBox();
 await p.mouse.click(box.x+box.width*.50,box.y+box.height*.494);
 await p.waitForFunction(()=>document.querySelector('#probe').textContent.includes('mm'),null,{timeout:5200});
 await p.screenshot({path:path.join(ws,'probe.png')});
 const probe=await p.locator('#probe').textContent();console.log(probe);
 await p.click('#reset');
 const live=await run(()=>[studio.board.children[0].children.length,studio.kit.group.visible]);assert(live[0]===83&&live[1]);
 await p.goto(require('url').pathToFileURL(path.join(out,'QK60HE-F-Review/index.html')).href);
 const bad=await p.evaluate(async()=>{let count=0;for(let i=0;i<22;i++)for(let m=0;m<6;m++){
 show(i,m);let arr=Array.from(document.querySelectorAll('#pic img'));
 for(let im of arr){await im.decode();if(!im.naturalWidth)count++}
 }return count});assert(!bad);
 await p.evaluate(()=>show(13,1));await p.waitForTimeout(100);
 await p.screenshot({path:path.join(ws,'review-ui.png')});
 await p.setViewportSize({width:390,height:840});await p.selectOption('#choose','10');await p.getByText('并排',{exact:true}).click();await p.waitForTimeout(250);
 await p.screenshot({path:path.join(ws,'mobile.png')});
 const report={probe,model:live,views:22,displayTests:132,failedImages:bad,errors:errs};console.log(report);
 fs.writeFileSync(path.join(dir,'browser.json'),JSON.stringify(report));assert.equal(errs.length,0)
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});