const T=require('three')
const fs=require('fs')
const root=__dirname+'/../'
for (const k of ['model','remaster']){
  const body=require(root+k+'/case.js').buildCase(T,new T.Scene())
  const box=new T.Box3().setFromObject(body,true)
  const report={variant:k,bounds:box,dimensions:box.getSize(new T.Vector3()),meshCount:0,triangles:0,invalidNormals:0,invalidPositions:0,reversed:0,trianglesUnderThreshold:0,unreferencedVertices:0,nonfiniteMaps:0,materials:new Set()}
  for(let m of body.children){
   report.meshCount++
   const g=m.geometry,index=g.index?.array||Array.from({length:g.attributes.position.count},(_,i)=>i),pos=i=>new T.Vector3().fromBufferAttribute(g.attributes.position,i),n=i=>new T.Vector3().fromBufferAttribute(g.attributes.normal,i)
   report.triangles+=index.length/3;report.unreferencedVertices+=g.attributes.position.count-new Set(index).size
   report.nonfiniteMaps+=Object.values(g.attributes).filter(a=>a.array.some(v=>!Number.isFinite(v))).length
   for(let i=0;i<g.attributes.position.count;i++){if(Math.abs(n(i).length()-1)>.0001)report.invalidNormals++;if(!Number.isFinite(pos(i).length()))report.invalidPositions++}
   for(let k=0;k<index.length;k+=3){
    const [i,j,l]=[index[k],index[k+1],index[k+2]],v=pos(j).sub(pos(i)).cross(pos(l).sub(pos(i)))
    if(v.length()<.0000001)report.trianglesUnderThreshold++
    if(v.length()>.0000001&&v.normalize().dot(n(i).add(n(j)).add(n(l)).normalize())<0)report.reversed++
   }
   for(let m0 of [m.material].flat())report.materials.add(m0.name)
  }
  report.materials=[...report.materials]
  if(k==='remaster'){
    const lookup=name=>body.children.find(m=>m.name===name).geometry.attributes.position
    const nodes=['Case | scooped shoulder','Case | perimeter joint','Case | turned under lip','Upper case | raked rear wall and flanks','Upper case | continuous polished roll']
    const n=lookup(nodes[3]).count/2
    report.closedRimVertices=n
    report.maxJointMismatchMM=[]
    for(let j=0;j<nodes.length-1;j++){
     const a=lookup(nodes[j]),b=lookup(nodes[j+1]);let worst=0
     for(let i=0;i<n;i++){
       const p=new T.Vector3().fromBufferAttribute(a,a.count-n+i),q=new T.Vector3().fromBufferAttribute(b,i)
       worst=Math.max(worst,p.distanceTo(q))
     }
     report.maxJointMismatchMM.push(worst)
    }
    const lip=lookup('USB-C | rolled mouth'), rim=lookup('USB groove · capsule surround')
    const neighbors=Array.from({length:rim.count},(_,j)=>new T.Vector3().fromBufferAttribute(rim,j))
    report.socketRimSeparationMM=Math.max(...Array.from({length:lip.count/4},(_,i)=>{
      const p=new T.Vector3().fromBufferAttribute(lip,i)
      return Math.min(...neighbors.map(q=>p.distanceTo(q)))
    }))
    console.log("USB-C separation",report.socketRimSeparationMM)
    if(report.socketRimSeparationMM>.001)throw Error('Disjoint socket rim')
    report.apertureAxes=body.children.filter(m=>m.name.endsWith('wall on switch axis')).map(m=>{
      const a=m.geometry.attributes.position
      return Math.atan2(a.getZ(a.count/2)-a.getZ(0),a.getY(a.count/2)-a.getY(0))*180/Math.PI
    })
    console.log(report.maxJointMismatchMM,report.apertureAxes)
    if(report.reversed||report.invalidPositions||report.invalidNormals||report.unreferencedVertices||report.trianglesUnderThreshold||report.nonfiniteMaps||report.maxJointMismatchMM.some(v=>v>.001)||report.apertureAxes.some(v=>Math.abs(v-7)>.0001))throw Error('mesh check failed')
  }
  if(process.argv[2])fs.writeFileSync(require('path').join(process.argv[2],k+'-mesh.json'),JSON.stringify(report,null,2))
  console.log({...report,materials:report.materials.length,apertureAxes:undefined})
}
