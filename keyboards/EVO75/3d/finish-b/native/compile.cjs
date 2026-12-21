// Package the Cycles surface with the anti-aliased coverage already used by
// the native key sprite rasterizer. Keep the desktop pet's hit mask identical.
const path = require('node:path'), fs = require('node:fs'), sharp = require('sharp')
const root = path.resolve('work/evo-b-app')
const src = path.resolve(__dirname,'../../builds')
const cameras = JSON.parse(fs.readFileSync(path.join(__dirname,'cameras.json'),'utf8'))
async function compile(code,view){
 const dst = path.join(root,'compiled',code,view+'.png')
 const raw = p=>sharp(p).ensureAlpha().raw().toBuffer({resolveWithObject:true})
 const {data,info} = await raw(path.join(root,'plates',code,view+'.png'))
 const legacy=path.join(src,'stock-'+code,'baked',view,'case.png')
 const {data:mask,info:m} = await raw(legacy)
 if(info.width!==1680||info.height!==720||info.channels!==4||m.width!==info.width||m.height!==info.height||m.channels!==4)throw Error('unexpected resolution')
 let coverage=0,missed=0,reused=0,maxDifference=0
 for(let i=0;i<data.length;i+=4){
   const a=data[i+3],b=mask[i+3]
   coverage+=Math.abs(a-b)
   maxDifference=Math.max(maxDifference,Math.abs(a-b))
   if((a>127)!==(b>127))missed++
   if(a===0 && b!==0){
     if(b>85)throw Error(code+' '+view+' invalid coverage '+b)
     // The subpixel fringe may be outside the Cycles sample footprint. Extend
     // the closest covered texel by one pixel, never copy the legacy finish.
     const neighbor=[i+4,i-4,i-6720,i+6720,i-6716,i+6724,i-6724,i+6716].find(j=>data[j+3]>=85)
     if(neighbor===undefined)throw Error('no fringe neighbor '+i)
     data.copy(data,i,neighbor,neighbor+3)
     reused++
   }
   data[i+3]=b
 }
 const delta=coverage/(info.width*info.height)
 if(delta>.15||maxDifference>96)throw Error('native camera registration failed '+code+' '+view+' '+delta+' '+missed)
 fs.mkdirSync(path.dirname(dst),{recursive:true})
 await sharp(data,{raw:{width:info.width,height:info.height,channels:4}}).png({compressionLevel:8}).toFile(dst)
 return {delta,maxDifference,missed,fringe:reused}
}
;(async()=>{
 const report={}
 const args=process.argv.slice(2)
 for(const code of args.length?args:Object.keys(cameras)){
  report[code]={}
  for(const view of Object.keys(cameras[code]))report[code][view]=await compile(code,view)
  console.log('Validated 5 surface projections for',code)
 }
 if(!args.length)fs.writeFileSync(path.join(root,'compiled/coverage.json'),JSON.stringify(report,null,2))
})().catch(e=>{console.error(e);process.exitCode=1})
