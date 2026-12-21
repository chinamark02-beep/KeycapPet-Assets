import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import {buildCase} from './case/index.js'
import {buildCaps} from './caps/index.js'
import {fitPanel} from './components.js'
import cfg from './layout.json'

function seatSwitches(deck,finish){
 const housing=new T.Group()
 housing.name='DP104 / plate and seating'
 deck.add(housing)
 const color=(name,c,m,r)=>{const t=new T.MeshStandardMaterial({color:c,metalness:m,roughness:r});t.name=name;return t}
 const p=color('Plate / polypropylene',finish==='grey'?'#302f33':'#8a8b90',.08,.69)
 const ht=color('Switch / polymer','#544b47',0,.48)
 const stem=color('Switch / follower','#d9b385',0,.48)
 const latch=color('Switch / clasp','#9e9386',.26,.31)
 const box=(w,h,d,r=.27)=>new RoundedBoxGeometry(w,h,d,2,r)
 const put=(g,m,x,y,z,label,parent=housing)=>{
  const obj=new T.Mesh(g,m)
  obj.name=label;obj.position.set(x,y,z);parent.add(obj);return obj
 }
 put(box(432,1.65,125),p,0,-7.45,1.55,'Plate / deck')
 const bot=box(15.1,1.31,15.03,.47),up=box(13.45,1.36,12.82,.51)
 const post=box(1.27,3.4,4.03,.084),inner=box(3.96,3.4,1.22,.093)
 const clip=box(3,1.4,1.11,.09),stab=box(6.3,2.09,10.3,.42)
 for (const k of cfg.keys){
  const {x,z,code,w,h}=k
  put(bot,ht,x,-6,z,'Socket / '+code)
  put(up,ht,x,-4.99,z,'Housing / '+code)
  put(clip,latch,x,-5.77,z+6.74,'Clip / '+code)
  const slider=new T.Group()
  slider.name='Stem.'+code;slider.userData={switchFor:code}
  slider.position.set(x,-2.59,z);deck.add(slider)
  put(post,stem,0,0,0,'Post / '+code,slider)
  put(inner,stem,0,0,0,'Cross / '+code,slider)
  if(w>=2||h===2)for(let j of [-1,1]){
   const dx=w>5?50:w>=2?11.92:0,dz=h===2?11.92:0
   put(stab,ht,x+j*dx,-5.66,z+j*dz,'Stabilizer / '+code+j)
   put(post,stem,j*dx,0,j*dz,'Satellite / '+code+j,slider)
  }
 }
}
export async function make(color){
 const root=new T.Group();root.name='DP104'
 root.scale.setScalar(.001);root.rotation.x=cfg.tilt*Math.PI/180
 root.userData={version:'DP104/ANSI',color,units:'m',travelMm:cfg.travel}
 buildCase(T,root,cfg,color)
 fitPanel(T,root,cfg,color)
 seatSwitches(root,color)
 const caps=await buildCaps(T,root,cfg.keys,color)
 for(let k of caps)k.userData.role='key'
 root.updateMatrixWorld(true)
 return root
}
window.writeModel=async function(color){
 const root=await make(color)
 const glb=new Uint8Array(await new GLTFExporter().parseAsync(root,{binary:true,trs:true}))
 for(let j=0;j<glb.length;j+=393216){
   const chunk=glb.subarray(j,j+393216)
   let str=''
   for(let i=0;i<chunk.length;i+=24576)str+=String.fromCharCode(...chunk.subarray(i,i+24576))
   await window.outputPart(btoa(str))
 }
 return glb.length
}
