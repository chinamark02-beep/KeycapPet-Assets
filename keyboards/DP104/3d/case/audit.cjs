const T=require('three'), path=require('path'), fs=require('fs'),crypto=require('crypto')
const cfg=require('../layout.json')
const fn=(a)=>crypto.createHash('sha256').update(a).digest('hex')
const status={layout:fn(fs.readFileSync(__dirname+'/../layout.json')),js:fn(fs.readFileSync(__dirname+'/index.js')),marks:fn(fs.readFileSync(__dirname+'/markings.js')),runs:{}}
for(const col of ['grey','blue','silver']){
 const root=new T.Group()
 require('./index.js').buildCase(T,root,cfg,col)
 const report=status.runs[col]={meshCount:0,triangles:0,badNormals:0,nonfinite:0,unused:0,degenerate:0,reversed:0,notes:[],wear:{},areas:{}}
 const hash=crypto.createHash('sha256')
 root.traverse(m=>{
  if(!m.geometry)return
  const g=m.geometry,n=g.attributes.normal,p=g.attributes.position,I=g.index.array
  hash.update(Buffer.from(p.array.buffer));hash.update(Buffer.from(I.buffer))
  report.meshCount++
  report.triangles+=I.length/3
  report.unused+=p.count-new Set(I).size
  const V=(i,a=p)=>new T.Vector3().fromBufferAttribute(a,i)
  for(let i=0;i<p.count;i++){
   if(Math.abs(V(i,n).length()-1)>1e-4)report.badNormals++
   if(!Number.isFinite(V(i,n).length()+V(i).length()))report.nonfinite++
  }
  let area=0,min=1e9
  for(let i=0;i<I.length;i+=3){
   const a=I[i],b=I[i+1],c=I[i+2]
   const norm=V(b).sub(V(a)).cross(V(c).sub(V(a)))
   const size=norm.length()
   const adj=V(a,n).add(V(b,n)).add(V(c,n)).normalize().dot(norm.normalize())
   const bad=size<1e-7,rev=adj<0
   if(bad)report.degenerate++
   if(rev)report.reversed++
   if((rev||bad)&&report.notes.length<42)report.notes.push([m.name,a,b,c,size,adj])
   area+=.5*size;min=Math.min(min,.5*size)
  }
  report.areas[m.name]=[+area.toFixed(4),min]
 })
 report.geometry=hash.digest('hex')
 root.rotation.x=cfg.tilt*Math.PI/180
 root.updateMatrixWorld(true)
 const bounds=new T.Box3().setFromObject(root,true)
 report.bounds=bounds
 report.nominalFront=-Math.sin(root.rotation.x)*cfg.d/2-bounds.min.y
 report.padGroundMm=root.children[0].children.filter(m=>m.name.includes('Foot')).map(m=>new T.Box3().setFromObject(m,true).min.y-bounds.min.y)
 console.log(col,JSON.stringify({...report,notes:col==='grey'?report.notes.slice(0,9):undefined,areas:undefined,bounds:undefined}))
}
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(status,null,2))
