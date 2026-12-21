// Image coordinates in the official 5016px square studio views. Sampling only.
// The deck is estimated from key centres, not used as original CAD dimensions.
const sharp=require('sharp'),fs=require('fs'),path=require('path')
const map=require('./manifest.json')
const references={blue:'05',silver:'17',grey:'16'}
const H=[63.328032788500316,26.794657610469265,88.71360865850514,-30.901440059387546,60.58940248893253,1169.2371318517696,-.0004488481966,-.00210807023754,1]
function center(x,z){
 const u=(x+204.7875)/19.05,v=(z+48.4)/19.05
 const p=5016/1740/(H[6]*u+H[7]*v+1)
 return [Math.round((H[0]*u+H[1]*v+H[2])*p),Math.round((H[3]*u+H[4]*v+H[5])*p)]
}
;(async()=>{
 const samples={references,projection:H,sides:55,values:{}}
 for(const [id,ref] of Object.entries(references)){
  const pic=await sharp(path.join(__dirname,'../../originals',ref+'.png')).removeAlpha().raw().toBuffer({resolveWithObject:true})
  if(pic.info.width!==5016||pic.info.height!==5016)throw Error(ref+' unexpected image')
  const groupMap={}
  for(const {code,x,z,group} of map.keys[id]){
   const [px,py]=center(x,z)
   const pix=[[],[],[]]
   for(let a=-27;a<=27;a++)for(let b=-27;b<=27;b++){
    const index=((py+b)*5016+px+a)*3
    for(let i=0;i<3;i++)pix[i].push(pic.data[index+i])
   }
   // Inks, local reflections and shallow defocus remain in these medians.
   const rgb=pix.map(arr=>arr.sort((a,b)=>a-b)[1512])
   groupMap[code]={center:[px,py],rgb,group}
  }
  samples.values[id]=groupMap
 }
 const V=samples.values
 const light=sample=>sample.rgb.reduce((a,b)=>a+b)/3
 for(let n=5;n<=8;n++){
  for(const id of ['grey','blue']){
   const delta=light(V[id]['Digit'+n])-light(V[id]['F'+n])
   if(delta<3)throw Error('Inspect F'+n+' '+id+' palette')
  }
 }
 for(const [a,b] of [['Backquote','Digit1'],['ShiftLeft','KeyZ'],['AltLeft','Space'],['NumLock','Numpad7']]){
  if(V.silver[a].rgb[0]-V.silver[a].rgb[2]<8||V.silver[b].rgb[0]-V.silver[b].rgb[2]>8)throw Error('Inspect '+a)
 }
 fs.writeFileSync(path.join(__dirname,'samples.json'),JSON.stringify(samples,null,2)+'\n')
})().catch(error=>{console.error(error);process.exitCode=1})
