const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL}=require('node:url');
const {createHash}=require('node:crypto');
const {chromium}=require('playwright-core');

async function readBoard(browser,file) {
  const page=await browser.newPage({offline:true,viewport:{width:1000,height:750}});
  const digest=createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  try {
    await page.goto(pathToFileURL(path.resolve(file)).href);
    await page.waitForFunction(()=>!!window.qkDetail);
    const data=await page.evaluate(()=>{
      const {board,THREE:T}=window.qkDetail;
      board.updateWorldMatrix(true,true);
      const inverse=board.matrixWorld.clone().invert();
      const meshes=[];
      board.traverseVisible(obj=>{
        if(!obj.isMesh || !/Front wall, two|Machined top badge|(?:Left|Right) turned dome of recessed socket screw|Stepped end wing/i.test(obj.name))return;
        const toLocal=inverse.clone().multiply(obj.matrixWorld);
        const positions=obj.geometry.attributes.position;
        const map=new Map(),p=new T.Vector3();
        for(let i=0;i<positions.count;i++){
          p.fromBufferAttribute(positions,i).applyMatrix4(toLocal);
          const xyz=p.toArray().map(x=>Number(x.toFixed(5)));
          map.set(xyz.join(','),xyz);
        }
        meshes.push({name:obj.name,vertices:[...map.values()]});
      });
      return meshes;
    });
    return {sha256:digest,meshes:data};
  } finally {await page.close();}
}
async function main(){
  const [file,out]=process.argv.slice(2);
  if(!file||!out)throw Error('node extract.cjs INPUT_DEBUG.html OUTPUT.json');
  const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,args:['--disable-background-networking','--no-first-run']});
  try{
    const result=await readBoard(browser,file);
    console.log(result.meshes.map(m=>m.name+' '+m.vertices.length));
    fs.writeFileSync(out,JSON.stringify(result));
  } finally {await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1});