const fs=require('fs'),url=require('url'),assert=require('assert'),{chromium}=require("playwright");
const out='outputs/HX20-EVO75/';
(async()=>{
 const b=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true});
 try{
 const p=await b.newPage({viewport:{width:1380,height:900}});
 const errors=[];
 p.on('pageerror',e=>errors.push(String(e)));
 p.on('requestfailed',r=>errors.push(r.url()));
 await p.goto(url.pathToFileURL(out+'index.html').href);
 const hero=p.locator('#hero');
 await hero.evaluate(i=>i.decode());await p.screenshot({path:'work/hx20/desktop.png'});
 let count=0;
 for(const v of ['left','typing','enter','macro']){
   await p.click('[data-cam="'+v+'"]');
   for(const mode of ['on','off']){
    for(let i=1;i<=6;i++){
     await p.keyboard.press(''+i);
     const f='images/0'+i+'-'+v+'-'+mode+'.png';
     await p.waitForFunction(f=>document.getElementById('hero').getAttribute('src')===f,f,{timeout:2000});
     assert(await hero.evaluate(async im=>{await im.decode();return im.naturalWidth>1700}));
     count++;
    }
    await p.keyboard.press('l');
   }
 }
 await p.click('#open');await p.locator('#large').evaluate(i=>i.decode());await p.keyboard.press('Escape');
 await p.setViewportSize({width:390,height:844});
 await p.click('.card:nth-child(3)');await p.click('.controls .lamp');await p.click('[data-cam="typing"]');
 assert((await hero.getAttribute('src'))==='images/03-typing-off.png');
 await p.evaluate(()=>Promise.all([...document.querySelectorAll('main img')].map(i=>i.decode())));
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.screenshot({path:'work/hx20/mobile.png',fullPage:true});
 console.log(count,errors);
 assert(errors.length===0);
 fs.writeFileSync(out+'check/ui.json',JSON.stringify({count,errors,desktop:true,phone:true,zoom:true}));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
