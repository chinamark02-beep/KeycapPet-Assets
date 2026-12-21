// Test the three delivered pages in an offline browser, including the exact camera lock.
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const root=path.resolve(process.argv[2]||'outputs');
const target=path.resolve(process.argv[3]||'work/qk-c/test');
const url=name=>pathToFileURL(path.join(root,'QK60HE-'+name+'.html')).href;
const digest=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const reference='fb92355d67ba24aaa7bcadb49eaf5bbdaaa3cab8001674c94ee8a54f132fef6a';
async function test(){
  fs.mkdirSync(target,{recursive:true});
  assert.equal(digest(path.join(root,'QK60HE-Model-Review.html')),reference);
  assert.equal(digest(path.join(root,'QK60HE-Hybrid.html')),'f88d2591ac21d44afb5d204ab50ca81f92fb5c482adfe84ce4ca3267b1457592');
  const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1536,height:864}});
    const errors=[];
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
    const settle=()=>page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true)))));
    const click=async s=>{await page.locator(s).click();await settle()};
    const button=async name=>{await page.getByRole('button',{name,exact:true}).click();await settle()};
    const snap=async name=>page.screenshot({path:path.join(target,name+'.png')});
    await page.goto(url('BC'));
    const count=await page.evaluate(()=>JSON.parse(document.getElementById('matched').textContent).length);
    assert.equal(count,14);
    for(let i=0;i<count;i++){
      await page.evaluate(()=>Promise.all(Array.from(document.querySelectorAll('.cell .stage img:not([hidden])')).filter(e=>e.src).map(e=>e.decode())));
      if(i===1)await snap('gallery');
      await click('#next');
    }
    for(const mode of ['AB','PB','PA','three'])await click('[data-mode='+mode+']');
    for(const size of [390,1010,1536]){
      await page.setViewportSize({width:size,height:864});await settle();
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    }
    for(const version of ['Model-Review','Hybrid','Contour']){
      await page.goto(url(version));
      await page.getByRole('button',{name:'整机',exact:true}).waitFor({timeout:60000});
      await settle();
      await snap(version);
    }
    const pick=async key=>click('[data-version='+key+']');
    const frame=async()=>{await page.mouse.move(4,859);await settle();return page.locator('canvas').screenshot({style:'#tools, #hint { visibility:hidden !important }'})};
    for(const [label,file] of [['右前 · 分件线俯视','parting'],['右前 · 沿前梁看','along'],['右前 · 侧梁转角','flange'],['右前 · 内缘斜面','inside'],['右前 · 底边','toe'],['右前 · 沉孔与收边','bend']]){
      await page.locator('select').selectOption({label});await settle();
      await snap(file);
    }
    await page.locator('select').selectOption({label:'右前角 · Fn'});await settle();
    const b=await frame();await pick('A');const a=await frame();
    assert.ok(!a.equals(b));
    await pick('B');const prev=await frame();assert.ok(!prev.equals(b));await pick('C');assert.ok(b.equals(await frame()),'C did not return to identical frame');
    await pick('B');const back=await frame();fs.writeFileSync(path.join(target,'b1.png'),prev);fs.writeFileSync(path.join(target,'b2.png'),back);assert.ok(prev.equals(back),'B roundtrip error');await pick('C');
    await button('整机');await button('仅看 CAD 件');await snap('cad');await button('恢复装配');
    await button('取下 H 键帽');
    await page.evaluate(()=>document.activeElement.blur());await settle();
    const released=await frame();await page.keyboard.down('h');await settle();
    assert.ok(!released.equals(await frame()));
    await page.keyboard.up('h');await settle();
    const returned=await frame();
    fs.writeFileSync(path.join(target,'lifted.png'),released);
    fs.writeFileSync(path.join(target,'returned.png'),returned);
    assert.ok(released.equals(returned),'Image changed after release');
    await button('装回 H 键帽');
    await pick('A');await pick('B');await pick('C');await button('侧光检查');await button('底盖');await snap('weight');
    assert.deepEqual(errors,[]);
    console.log('Offline OK. 14 views, 4 modes, A and B unchanged, C/A/B/C/B pixel-identical return, isolated CAD, H movement and release.');
  }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
