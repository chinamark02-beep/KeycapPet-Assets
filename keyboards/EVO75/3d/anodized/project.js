import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {studio,fitSurfaces} from '../grey04/studio.js'
const canvas=document.querySelector('canvas')
const renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,antialias:true,alpha:false})
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
const scene=new T.Scene()
scene.background=new T.Color(0xf3f4f6)
let rig,root
const loader=new GLTFLoader()
window.load=async()=>{
 if(root){
  root.traverse(o=>{if(o.isMesh){o.material?.dispose();o.geometry.dispose()}})
  scene.remove(root)
 }
 let result=await loader.parseAsync(await (await fetch('data:model/gltf-binary;base64,'+window.data64)).arrayBuffer(),'')
 window.data64=''
 root=result.scene.getObjectByName('EVO75').children[0]
 root.position.set(0,0,0)
 scene.add(root)
 let meshes=[],keys={}
 root.traverse(o=>{if(o.isMesh){
  meshes.push(o)
  o.castShadow=true;o.receiveShadow=true
  o.savedMaterial=o.material
  if(o.material.map)o.material.map.anisotropy=8
  if(o.userData.role==='key')keys[o.userData.code]=o
 }})
 if(meshes.length!==391||Object.keys(keys).length!==80)throw Error('mesh/key integrity')
 if(!rig)rig=studio(renderer,scene,root)
 fitSurfaces(meshes)
 const pressed={}
 for(const code of Object.keys(keys)){
  const c=keys[code],s=root.getObjectByName(code+'__slider')
  const M=new T.Vector3()
  c.getWorldPosition(M)
  if(!s)throw Error('Missing slider '+code)
  const z=c.position.z,ls=s.position.z
  c.position.z-=3.35;s.position.z-=3.35
  const down=c.getWorldPosition(new T.Vector3())
  pressed[code]=[M.distanceTo(down),s.name,ls-s.position.z]
  c.position.z=z;s.position.z=ls
 }
 return {meshes:meshes.length,keys:Object.keys(keys).length,press:pressed,sliderName:root.children[50].children.slice(0,2).map(o=>o.name)}
}
window.shot=(meta,pose)=>{
 const sku=pose==='match'||pose==='areas'
 const w=sku?meta.width:950,h=sku?meta.height:480
 renderer.setSize(w,h)
 let camera=rig.cameraFor(sku?'typing':pose,w/h)
 if(sku){
  // The OEM oblique photograph puts the crest in soft shadow.
  // Lower the diffuse panel levels for this projection, holding colour and exposure.
  scene.environmentIntensity*=.42
  scene.traverse(o=>{
   if(o.isDirectionalLight){
    o.intensity*=2.5
    o.position.set(-370,310,218)
   }
   if(o.isRectAreaLight){
    if(o.width===336)o.intensity=7.2
    else if(o.width===318)o.intensity=.80
    else o.intensity*=.39
   }
  })
  camera=new T.PerspectiveCamera(2*Math.atan(.5*h/meta.focalPx)*180/Math.PI,w/h,4200,5850)
  camera.matrix.fromArray(meta.world);camera.matrix.decompose(camera.position,camera.quaternion,camera.scale)
  camera.updateMatrixWorld()
  camera.projectionMatrix.elements[8]=1-2*meta.cx/w
  camera.projectionMatrix.elements[9]=2*meta.cy/h-1
  camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()
 }
 root.traverse(o=>{if(o.isMesh){
  if(pose==='areas'){
   const p=o.savedMaterial
   o.material=new T.MeshBasicMaterial({map:p.map,color:p.color})
  }else o.material=o.savedMaterial
 }})
 renderer.render(scene,camera)
 return canvas.toDataURL().split(',')[1]
}
