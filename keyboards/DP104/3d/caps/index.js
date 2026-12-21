// DP104 ANSI production keycaps. Geometry in deck mm, crown binding by key code.
import {createAncoreGeometry} from '../../../../../src/three/ancore/geometry.js'
import {createPbtGrain,applyPbtGrain} from '../../../../../src/three/pbt-grain.js'
import artwork from './print.json'

function shape(key) {
 return key.code==='Space' ? 'space' : ['KeyF','KeyJ'].includes(key.code) ? 'homing' : 'standard'
}
export function capGeometry(T,key){
 const g=createAncoreGeometry(T,{...key,shape:shape(key)})
 if(g.userData.provenance!=='source-cad') throw Error('Missing original mould '+key.code)
 return g
}
export async function buildCaps(T,root,keys,color) {
 const set=artwork[color]
 if(!set || keys.length!==104 || new Set(keys.map(k=>k.code)).size!==104) throw Error('Expected DP104 ANSI 104 and correct finish')
 const grain=createPbtGrain(T)
 grain.name='DP104.PBT.mould'
 const collection=await Promise.all(keys.map(async key=>{
  const {code,x,z,w,h,row}=key
  const definition=set[code]
  if(!definition || [w,h,row].join('/')!==definition.profile) throw Error('Invalid DP104 binding '+code)
  const g=capGeometry(T,key)
  const [xmin,zmin,xmax,zmax]=g.userData.topBounds
  const mat=new T.MeshStandardMaterial({roughness:0.582,metalness:0})
  mat.name='DP104.PBT.'+color+'.'+code
  if(definition.png){
   const im=new Image()
   im.src='data:image/png;base64,'+definition.png
   await im.decode()
   const map=new T.Texture(im)
   map.name=mat.name+'.print'
   map.colorSpace=T.SRGBColorSpace
   map.anisotropy=8
   map.needsUpdate=true
   mat.map=map
  }else mat.color.set(definition.base)
  const profile={offset:(zmin+zmax)/2,angleDeg:[0,11.11,5.93,3.15,0][row],height:g.boundingBox.max.y-.53}
  applyPbtGrain(T,g,mat,grain,profile,code)
  mat.normalScale.setScalar(.5)
  const obj=new T.Group(),mesh=new T.Mesh(g,mat)
  obj.name='Key.'+code
  obj.userData={code,w,h,row,finish:'matte PBT',swatch:definition.base,printed:!!definition.png}
  obj.position.set(x,-1.2,z)
  mesh.name='Cap.'+code
  mesh.castShadow=mesh.receiveShadow=true
  obj.add(mesh)
  return obj
 }))
 root.add(...collection)
 return collection
}
