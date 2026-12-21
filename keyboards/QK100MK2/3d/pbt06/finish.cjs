// Use the same deterministic PBT micro-profile as the desktop scene.
// Two GLB UV sets keep the dye on the crown and the relief over the entire mould.
const path = require('node:path'), fs = require('node:fs')
const { pathToFileURL } = require('node:url')
const sharp = require('sharp'), THREE = require('three')
const repo=path.resolve(__dirname,'../../../../..')
const finish={
 name:'PBT · 热升华',finish:'pbt-dye-sub',material:'PBT',process:'dye-sublimation',
 metalness:0,roughness:.565,specularFactor:.315,clearcoat:0,clearcoatRoughness:0,
 grainTileMm:3.2,normalMap:'pbt-mould.png',normalScale:.59,roughnessMap:'pbt-rough.png',
 scope:'Owner-specified dye-sub PBT. Single dielectric. Shared crown, print and wall roughness. Optical values fitted, not measured.'
}
async function run(){
 const {createPbtGrain}=await import(pathToFileURL(path.join(repo,'src/three/pbt-grain.js')))
 const {width,height,data}=createPbtGrain(THREE).image
 const rough=Buffer.alloc(width*height*3)
 let state=17253
 for(let i=0;i<width*height;i++){
   let x=0
   for(let k=0;k<4;k++){state=(Math.imul(1664525,state)+1013904223)>>>0;x+=state/4294967296}
   rough.set([255,Math.round(239+7*(x-2)),0],3*i)
 }
 for(const id of ['Monster-Supernova','TUT-Skyline']){
  const dir=path.join(repo,'library/keycaps',id,'3d')
  fs.mkdirSync(dir,{recursive:true})
  await sharp(data,{raw:{width,height,channels:4}}).removeAlpha().png().toFile(path.join(dir,finish.normalMap))
  await sharp(rough,{raw:{width,height,channels:3}}).png().toFile(path.join(dir,finish.roughnessMap))
  fs.writeFileSync(path.join(dir,'finish.json'),JSON.stringify(finish,null,2)+'\n')
 }
}
run().catch(err=>{console.error(err);process.exitCode=1})
