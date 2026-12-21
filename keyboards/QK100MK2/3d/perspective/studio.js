import * as T from 'three'
import {options} from '../edition3/options.js'
import {silverFinish} from './silver.js'
import {createPetLighting} from '../../../../../src/three/pet-light.js'

// The CAD axes follow the upper frame. The table is pitched -7 degrees in it.
// Rotate the whole photographic rig, including the HDR environment, as one.
const tilt=7*Math.PI/180, xAxis=new T.Vector3(1,0,0)
import leftView from '../../../../../src/three/left-view.json'
const azLeft=leftView.azimuth*Math.PI/180
const poses={top:[0,0,1],typing:[0,-1,Math.tan(56*Math.PI/180)],front:[.42,-1.28,.75],left:[Math.sin(azLeft),-Math.cos(azLeft),Math.tan(leftView.elevation*Math.PI/180)],rear:[.55,1.08,-.43]}
const lights={
 top:   {env:.42,turn:.45,key:1.04,pos:[-182,330,98],panels:[1.50,2.12,.20]},
 typing:{env:.40,turn:.30,key:1.07,pos:[-215,340,129],panels:[1.85,2.15,.19]},
 front: {env:.39,turn:.12,key:1.02,pos:[-249,315,85],panels:[1.92,2.35,.19]},
 left:  {env:.45,turn:.72,key:1.18,pos:[-244,240,135],panels:[1.43,2.12,.25]},
 rear:  {env:.46,turn:.62,key:1.46,pos:[-174,-205,-161],panels:[.32,.66,1.30]},
}
export function studio(renderer,scene,root){
 const bounds=new T.Box3().setFromObject(root,true)
 const center=bounds.getCenter(new T.Vector3()),size=bounds.getSize(new T.Vector3())
 const range=Math.max(100,size.length()*2.1),corners=[]
 for(const x of [-1,1])for(const y of [-1,1])for(const z of [-1,1])
  corners.push(new T.Vector3(x,y,z).multiply(size).multiplyScalar(.5))
 const rig=new T.Group()
 rig.position.copy(center)
 rig.rotation.x=Math.PI/2-tilt
 // pet-light attaches lights and target as siblings. Preserve that transform.
 const first=scene.children.length
 const setLights=createPetLighting(T,renderer,scene,new T.Vector3(size.x,size.z,size.y),lights)
 rig.add(...scene.children.slice(first))
 scene.add(rig)
 const key=rig.children.find(l=>l.isDirectionalLight)
 key.shadow.mapSize.set(4096,4096)
 key.shadow.normalBias=.044
 key.shadow.bias=-.000075
 const lamps=rig.children.find(l=>l.isGroup).children
 // Large diagonal diffusion frame near the board. Its distance to each
 // crown changes the apparent solid angle from the main field to the numpad.
 const scrim=new T.RectAreaLight(0xf7fbff,2.0,142,219)
 scrim.position.set(-63,101,-48)
 scrim.lookAt(5,0,8)
 scrim.rotateZ(-.57)
 rig.add(scrim)
 const strip=new T.RectAreaLight(0xf5f9ff,3.0,155,23)
 rig.add(strip)
 const targets={
  typing:[136,100,-75,2.18],top:[148,110,-47,2.74],
  left:[164,72,-131,3.12],front:[100,99,-120,3.42],
  rear:[-129,-76,161,2.15]}
 key.color.setHex(0xfff9f5)
 function illuminate(mode){
  const id=poses[mode]?mode:({bottom:'rear',badge:'rear',port:'rear',slider:'rear'}[mode]||'typing')
  setLights(id)
  const [x,y,z,power]=targets[id]
  strip.position.set(x,y,z)
  strip.quaternion.identity()
  strip.quaternion.setFromRotationMatrix(new T.Matrix4().lookAt(strip.position,new T.Vector3(id==='rear'?0:118,0,0),new T.Vector3(0,1,0)))
  strip.rotateZ(.34)
  strip.intensity=power
  scrim.intensity=id==='rear'?0:1.68
  scene.environmentIntensity=lights[id].env*(id==='rear'?.74:.324)
  key.intensity=lights[id].key*(id==='rear'?.69:.625)
  lamps.forEach((m,i)=>m.intensity=lights[id].panels[i]*(id==='rear'?1.2:.67))
  scene.environmentRotation.set(rig.rotation.x,lights[id].turn,0)
 }
 function cameraFor(id,aspect,az=0,elevation=0,zoom=1){
  illuminate(id)
  const flat=id==='top'&&!az&&!elevation
  const c=flat?new T.OrthographicCamera():new T.PerspectiveCamera()
  const dir=new T.Vector3(...poses[id]).normalize()
  const up=id==='top'?new T.Vector3(0,1,0):new T.Vector3(0,0,1)
  if(id!=='top'){
   dir.applyAxisAngle(xAxis,-tilt)
   up.applyAxisAngle(xAxis,-tilt)
  }
  const axis=up.clone().cross(dir).normalize()
  up.copy(dir).cross(axis)
  dir.applyAxisAngle(axis,elevation)
  up.applyAxisAngle(axis,elevation)
  dir.applyAxisAngle(up,az)
  c.position.copy(center).addScaledVector(dir,range)
  c.up.copy(up);c.lookAt(center)
  if(id==='left')c.rotateZ(leftView.roll*Math.PI/180)
  c.updateMatrixWorld()
  if(id==='left')up.setFromMatrixColumn(c.matrixWorld,1)
  const right=new T.Vector3().setFromMatrixColumn(c.matrixWorld,0)
  let half=0
  for(const v of corners){
   const scale=flat?1:range/(range-dir.dot(v))
   half=Math.max(half,scale*Math.max(Math.abs(right.dot(v))/aspect,Math.abs(up.dot(v))))
  }
  half*=1.035/zoom
  c.near=range-size.length();c.far=range+size.length()
  if(flat)Object.assign(c,{left:-half*aspect,right:half*aspect,top:half,bottom:-half})
  else {c.aspect=aspect;c.fov=2*Math.atan(half/range)*180/Math.PI}
  c.updateProjectionMatrix()
  c.userData={range,center:center.toArray(),dir:dir.toArray(),desk:dir.clone().applyAxisAngle(xAxis,tilt).toArray(),lamps:[...lamps,scrim,strip].map(l=>[l.intensity,l.width,l.height,...l.getWorldPosition(new T.Vector3()).toArray()])}
  if(id==='left')c.userData.leftView={...leftView}
  return c
 }
 return {cameraFor,illuminate,poses}
}

// Use real area reflections and a common highlight shoulder. Noise is surface
// attached and filtered away at desktop sizes. Leave optical/LED shaders alone.
export function surfaces(meshes){
 const seen=new Set()
 for(const o of meshes){
  const m=o.material
  if(!m.isMeshStandardMaterial||m.transparent||seen.has(m))continue
  seen.add(m)
  if(options.tint==='silver' && silverFinish(o))continue
  // Uncoated dye-sub GLBs ship their own calibrated roughness and grain.
  if(o.userData.role==='key'&&!m.isMeshPhysicalMaterial&&!m.name.startsWith('pbt-dye-sub/'))m.roughness=.339
  m.customProgramCacheKey=()=>'watch-02'
  m.onBeforeCompile=s=>{
   s.vertexShader='varying vec3 finishPos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfinishPos=position;')
   s.fragmentShader='varying vec3 finishPos;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 cell=fract(floor(finishPos*13.)*vec3(.1031,.1030,.0973));
    cell+=dot(cell,cell.yxz+33.33);
    float grain=(fract((cell.x+cell.y)*cell.z)-.5)*(1.-smoothstep(.065,.29,length(fwidth(finishPos))));
    outgoingLight*=(1.+.14*grain)*mix(.785,1.21,metalnessFactor);
    float peak=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b));
    if(peak>.57)outgoingLight*=(.57+.418*(1.-exp(-max(0.,peak-.57)/.44)))/peak;
    #include <opaque_fragment>`)
  }
 }
}
