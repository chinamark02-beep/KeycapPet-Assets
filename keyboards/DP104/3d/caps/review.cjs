// Isolate the keycaps and check against their authoring PNG after glTF export.
const fs=require('fs'),path=require('path'),sharp=require('sharp'),{execFileSync}=require('child_process'),crypto=require('crypto')
const {chromium}=require('playwright-core')
const exe=process.env.ESBUILD||(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(f=>fs.existsSync(f))||'esbuild'
const dir=path.resolve(process.argv[2])
fs.mkdirSync(dir,{recursive:true})
const code=execFileSync(exe,['--bundle','--format=iife','--minify','--target=es2021'],{
 cwd:__dirname,input:"import * as T from 'three';import {buildCaps} from './index.js';import {keys} from '../layout.json';import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';Object.assign(window,{T,keys,buildCaps,GLTFExporter});",maxBuffer:30000000,encoding:'utf8',windowsHide:true})
const prints=require('./print.json')
const sha=bytes=>crypto.createHash('sha256').update(bytes).digest('hex')
async function inspect(id,buffer){
 if(buffer.toString('ascii',0,4)!=='glTF'||buffer.readUInt32LE(8)!==buffer.length)throw Error('GLB header')
 const end=20+buffer.readUInt32LE(12),base=end+8
 const doc=JSON.parse(buffer.toString('utf8',20,end))
 let checked=0
 const matrix=[],seen=[]
 for(const n of doc.nodes.filter(n=>n.name?.startsWith('Key.'))){
  const code=n.name.slice(4),map=prints[id][code]
  if(!map||seen.includes(code))throw Error(n.name)
  seen.push(code)
  const meshNode=doc.nodes[n.children[0]],prim=doc.meshes[meshNode.mesh].primitives[0],pbr=doc.materials[prim.material].pbrMetallicRoughness
  if(!('TEXCOORD_1' in prim.attributes))throw Error(code+' grain')
  matrix.push(n.matrix)
  if(!pbr.baseColorTexture){
   if(code!=='Space')throw Error('Unprinted '+code)
   continue
  }
  const ref=doc.images[doc.textures[pbr.baseColorTexture.index].source]
  const b=doc.bufferViews[ref.bufferView],start=base+(b.byteOffset||0)
  const decoded=await sharp(buffer.subarray(start,start+b.byteLength)).removeAlpha().raw().toBuffer({resolveWithObject:true})
  const raw=await sharp(Buffer.from(map.png,'base64')).flip().removeAlpha().raw().toBuffer()
  if(!decoded.data.equals(raw))throw Error(code+' exported image orientation or content')
  checked++
 }
 if(seen.length!==104||checked!==103)throw Error(id+' counts')
 return {fileSha256:sha(buffer),keyNodes:seen.length,embeddedPrints:checked,transforms:sha(JSON.stringify(matrix))}
}
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']})
 try{
  const page=await browser.newPage({offline:true})
  const errors=[],report={}
  page.on('pageerror',e=>errors.push(e.message))
  await page.addScriptTag({content:code})
  let bytes=[]
  await page.exposeFunction('deliver',part=>{bytes.push(Buffer.from(part,'base64'))})
  for(const id of ['grey','silver','blue']){
   bytes=[]
   const result=await page.evaluate(async id=>{
    const root=new T.Group(),scene=new T.Scene(),r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
    const list=await buildCaps(T,root,keys,id)
    const key=new T.DirectionalLight(0xfff7ee,1.9),fill=new T.DirectionalLight(0xe2eeff,.85)
    key.position.set(-150,305,-120);fill.position.set(89,70,120)
    scene.add(root,key,fill,new T.HemisphereLight(0xe3ebff,0x444446,1.24))
    scene.background=new T.Color(0x333941)
    const snapshots={}
    const snap=(name,x,y,z,d,width,height)=>{
     const c=new T.PerspectiveCamera(2*Math.atan(height/width*.5*d/420)*180/Math.PI,width/height,1,2000)
     c.position.set(x,y+383,z+172);c.lookAt(x,y,z)
     r.setSize(width,height);r.render(scene,c)
     snapshots[name]=r.domElement.toDataURL().split(',')[1]
    }
    snap('front',0,0,2,497,2100,740)
    snap('esc',-172,5,-19,105,810,760)
    snap('type',49,5,12,78,920,685)
    snap('pad',176,5,-8,105,850,660)
    r.dispose()
    root.name='DP104.'+id;root.scale.setScalar(.001);root.updateMatrixWorld(true)
    const bin=await new GLTFExporter().parseAsync(root,{binary:true})
    for(let i=0;i<bin.byteLength;i+=196608){
     const u8=new Uint8Array(bin,i,Math.min(196608,bin.byteLength-i))
     let part=''
     for(let j=0;j<u8.length;j+=16384)part+=String.fromCharCode(...u8.subarray(j,j+16384))
     await window.deliver(btoa(part))
    }
    return snapshots
   },id)
   for(const [name,png] of Object.entries(result))fs.writeFileSync(path.join(dir,id+'-'+name+'.png'),Buffer.from(png,'base64'))
   const glb=Buffer.concat(bytes)
   fs.writeFileSync(path.join(dir,'DP104-'+id+'-caps.glb'),glb)
   report[id]=await inspect(id,glb);console.log(id,report[id])
  }
  if(errors.length||new Set(Object.values(report).map(a=>a.transforms)).size!==1)throw Error(errors.join()||'Unmatched transforms')
  fs.writeFileSync(path.join(dir,'export-check.json'),JSON.stringify(report,null,2)+'\n')
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message.slice(0,1200));process.exitCode=1})
