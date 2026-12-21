import * as T from 'three'
import leftView from '../../../../../src/three/left-view.json'
import {createPetLighting} from '../../../../../src/three/pet-light.js'

// The CAD axes follow the upper frame. The table is pitched -7 degrees in it.
// Rotate the whole photographic rig, including the HDR environment, as one.
const tilt=7*Math.PI/180, xAxis=new T.Vector3(1,0,0)
// Kick75 desk coordinates mapped to the Z-up CAD frame, before its own tilt.
const leftAz=T.MathUtils.degToRad(leftView.azimuth)
const leftPose=[Math.sin(leftAz),-Math.cos(leftAz),Math.tan(T.MathUtils.degToRad(leftView.elevation))]
const poses={top:[0,0,1],typing:[0,-1,Math.tan(56*Math.PI/180)],front:[.56,-1.31,.87],left:leftPose,rear:[.51,1.08,-.73]}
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
 const scrim=new T.RectAreaLight(0xf7fbff,2.0,142,278)
 scrim.position.set(-58,116,-44)
 scrim.lookAt(5,0,8)
 scrim.rotateZ(-.72)
 rig.add(scrim)
 const strip=new T.RectAreaLight(0xf5f9ff,3.0,196,21)
 rig.add(strip)
 const panel=new T.RectAreaLight(0xfffafa,3.28,64,211)
 panel.position.set(-205,84,5);panel.lookAt(-80,22,2);panel.rotateZ(.26);rig.add(panel)
 const backStrip=new T.RectAreaLight(0xf5fcff,2.75,301,13)
 backStrip.position.set(0,58,-158);backStrip.lookAt(0,10,-30);backStrip.rotateZ(.06);rig.add(backStrip)
 const rimR=new T.RectAreaLight(0xf4f6ff,2.35,130,172)
 rimR.position.set(263,51,23);rimR.lookAt(148,13,3);rimR.rotateZ(.42);rig.add(rimR)
 const frontBounce=new T.RectAreaLight(0xfbf9f6,1.32,336,90)
 frontBounce.position.set(-76,12,222);frontBounce.lookAt(-40,2,44);frontBounce.rotateZ(-.22);rig.add(frontBounce)
 // Diffusion panels below the eye line are reflected along the bevel and front wall.
 const returns=[[-153,-84,192,252,274,4.55],[84,-112,224,235,306,3.35]].map(([x,y,z,w,h,power])=>{
  const card=new T.RectAreaLight(0xfeFFFF,power,w,h)
  card.position.set(x,y,z);card.lookAt(x*.82,0,61);rig.add(card)
  return {card,power}
 })
 const mirrorCard=new T.RectAreaLight(0xfffafa,2.08,155,261)
 mirrorCard.position.set(-112,-312,7);mirrorCard.lookAt(-112,0,7);mirrorCard.rotateZ(.58);rig.add(mirrorCard)
 const overhead=new T.RectAreaLight(0xffffff,1,318,120)
 overhead.position.set(-26,250,-67);overhead.lookAt(-26,28,-37);overhead.rotateZ(.19);rig.add(overhead)
 const targets={
  typing:[90,174,-134,2.18],top:[90,150,-55,2.38],
  left:[172,72,-131,2.9],front:[45,124,-160,2.8],
  rear:[-109,-126,178,1.65]}
 key.color.setHex(0xfffaf6)
 function illuminate(mode){
  const id=poses[mode]?mode:({bottom:'rear',badge:'rear',port:'rear',slider:'rear'}[mode]||'typing')
  setLights(id)
  returns.forEach(({card,power})=>card.intensity=id==='rear'?0:power*.52)
  const [x,y,z,power]=targets[id]
  strip.position.set(x,y,z)
  strip.quaternion.identity()
  strip.quaternion.setFromRotationMatrix(new T.Matrix4().lookAt(strip.position,new T.Vector3(id==='rear'?0:74,0,0),new T.Vector3(0,1,0)))
  strip.rotateZ(.34)
  strip.intensity=power
  scrim.intensity=id==='rear'?0:1.83
  panel.intensity=id==='rear'?0:3.12
  backStrip.intensity=id==='rear'?0:2.56
  rimR.intensity=id==='rear'?.68:1.21
  frontBounce.intensity=id==='rear'?.18:.94
  mirrorCard.intensity=mode==='bottom'?1.96:.04
  overhead.intensity=id==='top'?1.36:id==='rear'?0:.33
  scene.environmentIntensity=lights[id].env*(id==='rear'?.54:id==='top'?.396:.312)
  key.intensity=lights[id].key*.64
  lamps.forEach((m,i)=>m.intensity=lights[id].panels[i]*(id==='rear'?.87:.66))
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
  if(id==='left')c.rotateZ(T.MathUtils.degToRad(leftView.roll))
  c.updateMatrixWorld()
  // Fit the post-roll view and retain perspective when the viewport changes.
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
  if(o.userData.role==='key'&&!m.isMeshPhysicalMaterial)m.roughness=.339
  const mirror=o.userData.role==='mirror'
  m.customProgramCacheKey=()=>mirror?'bottom-card':'watch-01'
  m.onBeforeCompile=s=>{
   s.vertexShader='varying vec3 finishPos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfinishPos=position;')
   s.fragmentShader='varying vec3 finishPos;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    ${mirror?`
    // Finite, feathered reflection card set below the desk plane. Project
    // each reflected eye ray onto it so the reflection follows an orbit.
    vec3 axis=normalize(vec3(0.,-.121869,-.992546));
    vec3 wi=inverseTransformDirection(isOrthographic ? vec3(0.,0.,1.) : normalize(vViewPosition),viewMatrix);
    vec3 ray=reflect(-wi,inverseTransformDirection(normal,viewMatrix));
    float k=dot(ray,axis);
    vec3 hit=finishPos+ray*225./max(.01,k);
    vec2 sheet=vec2(hit.x-24.,dot(hit,vec3(0.,.992546,-.121869))+66.);
    float lobe=(1.-smoothstep(-64.,207.,sheet.x+.54*sheet.y))*
        (1.-smoothstep(83.,165.,abs(sheet.y-.21*sheet.x)))*smoothstep(.39,.87,k);
    float polished=1.-smoothstep(.135,.39,roughnessFactor);
    outgoingLight=outgoingLight*(1.-.68*polished)+
        diffuseColor.rgb*lobe*(polished*2.45+.14);
    `:''}
    vec3 cell=fract(floor(finishPos*13.)*vec3(.1031,.1030,.0973));
    cell+=dot(cell,cell.yxz+33.33);
    float grain=(fract((cell.x+cell.y)*cell.z)-.5)*(1.-smoothstep(.065,.29,length(fwidth(finishPos))));
    outgoingLight*=(1.+(.095+.19*metalnessFactor)*grain)*mix(.698,1.17,metalnessFactor);
    float peak=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b));
    if(peak>.72)outgoingLight*=(.72+.265*(1.-exp(-max(0.,peak-.72)/.29)))/peak;
    #include <opaque_fragment>`)
  }
 }
}

export function fitSurfaces(meshes){
 surfaces(meshes)
 const done=new Set()
 for(const mesh of meshes){
  const m=mesh.material
  if(mesh.userData.role!=='key'||!m.isMeshStandardMaterial||done.has(m))continue
  done.add(m)
  m.userData.sharedCapAO='evo-caps'
  m.roughness=m.name.includes('satin-polymer')?.474:.43
  if(m.isMeshPhysicalMaterial){m.clearcoat=.052;m.clearcoatRoughness=.385}
  const before=m.onBeforeCompile.bind(m)
  m.onBeforeCompile=s=>{
   before(s)
   s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
    float wall=1.-smoothstep(.37,.85,inverseTransformDirection(normal,viewMatrix).z);
    float aperture=smoothstep(-1.12,5.8,finishPos.z);
    outgoingLight*=mix(vec3(1.),mix(vec3(.15),vec3(1.04),aperture),wall);
    #include <opaque_fragment>`)
  }
 }
}

export function desk(floor){
  floor.material.onBeforeCompile=s=>{
   s.vertexShader='varying vec2 deskPos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ndeskPos=position.xy;')
   s.fragmentShader='varying vec2 deskPos;\n'+s.fragmentShader.replace('#include <tonemapping_fragment>',`
    vec2 q=abs(deskPos-vec2(2.,-1.5))-vec2(145.,53.);
    float d=length(max(q,vec2(0.)))+min(max(q.x,q.y),0.)-8.;
    gl_FragColor.a=gl_FragColor.a*.075+.25*exp(-.105*max(0.,d))+.12*exp(-.045*max(0.,d));
    gl_FragColor.rgb=vec3(.012,.025,.055);
    #include <tonemapping_fragment>`)
  }
}
