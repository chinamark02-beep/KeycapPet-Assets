const T=require('three'),fs=require('fs'),assert=require('node:assert/strict')
function scan(module,label){
 const {buildNutCase,RakeDeg}=require('../'+module+'/case.js')
 const a=new T.Group();buildNutCase(T,a)
 let tris=0,min=1e5,bad={},verts=0,minN=1
 const names=[]
 a.traverse(m=>{
  if(!m.geometry)return
  names.push(m.name)
  const {position:p,normal:n}=m.geometry.attributes,idx=m.geometry.index
  verts+=p.count
  for(let i=0;i<(idx?idx.count:p.count);i+=3){
   const [x,y,z]=[0,1,2].map(t=>new T.Vector3().fromBufferAttribute(p,idx?idx.getX(i+t):i+t))
   const normal=new T.Vector3().fromBufferAttribute(n,idx?idx.getX(i):i)
   const dir=y.sub(x).cross(z.sub(x))
   minN=Math.min(minN,normal.length())
   const area=dir.length()/2
   if(!(area>1e-10))bad[m.name]=(bad[m.name]||0)+1
   min=Math.min(min,area)
   tris++
  }
 })
 const hits={}
 const test=(name,p,d)=>{
  const ray=new T.Raycaster(new T.Vector3(...p),new T.Vector3(...d))
  const h=ray.intersectObject(a,true)[0]
  hits[name]=h?[h.object.name,h.point.toArray().map(q=>Number(q.toFixed(4)))]:null
 }
 test('blocker',[90.49,27,46],[0,-1,0])
 test('port',[0,-12.62,-120],[0,0,1])
 test('plate',[-142.875,27,-39.23],[0,-1,0])
 test('front-window',[33,-4.92,120],[0,0,-1])
 const box=new T.Box3().setFromObject(a,true)
 let footHeights=[]
 a.rotation.x=T.MathUtils.degToRad(RakeDeg);a.updateMatrixWorld(true)
 a.traverse(n=>{if(n.isMesh&&/foot( \d)?$/.test(n.name)&&!n.name.includes('chamfer'))footHeights.push(new T.Box3().setFromObject(n,true).min.y)})
 const report={tris,verts,min,bad,minN,hits,box,footHeights}
 console.log(label,JSON.stringify(report,null,2))
}
scan('model','baseline');scan('remaster','remaster')
