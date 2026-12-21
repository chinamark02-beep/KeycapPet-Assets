// Serialize the exact rendered object transforms and UVs for the offline look-development scene.
const fs=require('fs'),path=require('path'),url=require('url'),crypto=require('crypto')
const {chromium}=require('playwright')
const base=path.resolve(__dirname,'../../../../../..')
const file=path.join(base,process.argv[3]||'QK100Mk2-03.html')
const dir=path.resolve(process.argv[2])
fs.mkdirSync(dir,{recursive:true})
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  const p=await browser.newPage()
  p.on('pageerror',e=>console.log(e.message))
  await p.goto(url.pathToFileURL(file).href);await p.waitForFunction(()=>window.study)
  const manifest=await p.evaluate(()=>{
   const a=window.study
   const objs=[],textures={},mats={},geo=new Map()
   const seen=new Map()
   function visit(m,family,key,role){
    if(!m.isMesh)return
    if(!geo.has(m.geometry))geo.set(m.geometry,geo.size)
    const v=m.material
    if(!seen.has(v)){
      const id=seen.size
      seen.set(v,id)
      const def={color:v.color.toArray(),rough:v.roughness,metal:v.metalness,alpha:v.opacity,role:role||m.userData.role,name:v.name}
      if(v.map?.image?.toDataURL){textures[id]=v.map.image.toDataURL();def.map=id+'.png'}
      mats[id]=def
    }
    m.updateWorldMatrix(true,false)
    objs.push({name:m.name,family,key,role:role||m.userData.role,mesh:geo.get(m.geometry),material:seen.get(v),matrix:m.matrixWorld.toArray()})
   }
   for(const obj of Object.values(a.parts))visit(obj,'shell','')
   a.caps.children.forEach(k=>visit(k.children[0],'caps',k.name,'key'))
   if(a.mechanism){
    for(const [key,v] of Object.entries(a.mechanism.units))for(const group of ['fixed','moving'])v[group].traverse(m=>visit(m,group,key))
    a.mechanism.root.traverse(m=>{if(m.userData.role==='plate')visit(m,'plate','')})
   }
   window.raw=Array.from(geo.keys())
   return {mats,objs,textures,count:geo.size}
  })
  for(const [id,str] of Object.entries(manifest.textures))fs.writeFileSync(path.join(dir,id+'.png'),Buffer.from(str.split(',')[1],'base64'))
  delete manifest.textures
  manifest.artifact=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')
  const geos=[]
  for(let i=0;i<manifest.count;i+=12){
    const g=await p.evaluate(i=>window.raw.slice(i,i+12).map(g=>{
     function pack(u){if(!u)return null
      const v=new Uint8Array(u.buffer,u.byteOffset,u.byteLength);let s=''
      for(let off=0;off<v.length;off+=16384)s+=String.fromCharCode(...v.subarray(off,off+16384))
      return btoa(s)
     }
     const data={p:pack(g.attributes.position.array),n:pack(g.attributes.normal?.array),uv:pack(g.attributes.uv?.array),
         i:pack(g.index?new Uint32Array(g.index.array):null),c:null}
     if(g.attributes.color){
       const cc=g.attributes.color,arr=new Float32Array(cc.count*3)
       for(let j=0;j<cc.count;j++)arr.set([cc.getX(j),cc.getY(j),cc.getZ(j)],3*j)
       data.c=pack(arr)
     }
     return data
    }),i)
    for(const x of g)geos.push(x)
  }
  fs.writeFileSync(path.join(dir,'meshes.json'),JSON.stringify(geos))
  fs.writeFileSync(path.join(dir,'assembly.json'),JSON.stringify(manifest))
  console.log(manifest.count,'geometries',manifest.objs.length,'objects',Object.keys(manifest.mats).length,'finishes')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})