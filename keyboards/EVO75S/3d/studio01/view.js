import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import body from '../model/body.json'
import overlook from './review/overlook.json'
import kit from '../../../../keycaps/EVO75S-StarGrey/kit.json'
import {studio,desk,fitSurfaces} from './studio.js'
import {contact} from './occlusion.js'
import {switches} from '../model/switches.js'

const $=s=>document.querySelector(s), V=(...xyz)=>new T.Vector3(...xyz)
const a=Math.PI*7/180, X=V(1,0,0), origin=V(161.675,-71.71,-11)
const bytes=s=>{const t=atob(s),arr=new Uint8Array(t.length);for(let i=0;i<t.length;i++)arr[i]=t.charCodeAt(i);return arr.buffer}
const canvas=$('canvas')
const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true})
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
const scene=new T.Scene(), root=new T.Group()
root.name='EVO75S / Anodized Star Grey'
scene.add(root)
// Star Grey metal parts are independent of all cap and lighting choices.
const palette={
 anod:[0x737476,.375,.70],base:[0x737476,.375,.70],foam:[0x1e2022,.87,0],
 brushed:[0xd9d9de,.266,.76],chrome:[0x92979b,.18,.938],bright:[0x353538,.245,.62],
 violet:[0x88888c,.20,.86],darkMetal:[0x0f1011,.34,.67],smoke:[0x161719,.36,.13],
 rubber:[0xd9d9dc,.54,.02],sole:[0xdbdbdf,.63,0],gold:[0xe3ba65,.21,.87],
 shade:[0x141517,.62,.05],light:[0x72b7ec,.33,.18],matrix:[0x96a6ba,.44,.085],halo:[0x1438a2,.24,.17],
 mirror:[0xffffff,.78,.97],matrixCover:[0x919397,.34,.61],engraving:[0x616164,.301,.69],
 signal:[0x606065,.321,.65],slider:[0x47484a,.35,.56],smokedRim:[0xb8b9bd,.18,.87]
}
function finishOf(q){
 if(q.name.startsWith('03.matrix'))return 'matrixCover'
 if(q.name==='04.nameplate')return 'engraving'
 if(['04.plunger','04.cap'].includes(q.name))return 'signal'
 if(['04.outer','04.return'].includes(q.name))return 'smokedRim'
 if(['06.rear.slider','06.rear.switch','06.rear.pocket'].includes(q.name))return 'slider'
 return q.mat
}
async function backing(){
 const im=new Image();im.src='data:image/svg+xml;base64,__WEIGHT__';await im.decode()
 function texture(fill,opacity,srgb){
  const c=document.createElement('canvas');c.width=2600;c.height=680
  const ct=c.getContext('2d');ct.fillStyle=fill;ct.fillRect(0,0,c.width,c.height)
  ct.globalAlpha=opacity;ct.drawImage(im,0,0)
  if(srgb){
   const ink=document.createElement('canvas');ink.width=c.width;ink.height=c.height
   const a=ink.getContext('2d');a.drawImage(im,0,0)
   a.globalCompositeOperation='source-in';a.fillStyle='#3a3a3d';a.fillRect(0,0,c.width,c.height)
   ct.globalAlpha=.62;ct.drawImage(ink,0,0)
  }
  const tex=new T.CanvasTexture(c);tex.anisotropy=8
  if(srgb)tex.colorSpace=T.SRGBColorSpace
  return tex
 }
 return {map:texture('#c9cace',.20,true),roughnessMap:texture('#3c3c3c',.6,false)}
}
async function start(){
 const etched=await backing()
 const layout={keys:kit.keys.map(t=>({code:t.id,x:9.275+(t.x+t.w/2)*19.05,y:22.17+19.05*t.y,u:t.w,v:t.h,row:t.line}))}
 const colors={},parts={},caps={},picked=[]
 for(const q of body){
  const g=new T.BufferGeometry()
  for(const [s,f] of [['position','p'],['normal','n']])g.setAttribute(s,new T.BufferAttribute(new Float32Array(bytes(q[f])),3))
  g.setIndex(new T.BufferAttribute(new Uint32Array(bytes(q.i)),1))
  const finish=finishOf(q),[color,roughness,metalness]=palette[finish],mirror=q.mat==='mirror'
  if(mirror){
   const p=g.attributes.position,uv=[]
   for(let i=0;i<p.count;i++)uv.push(.5-(p.getX(i)-161.675)/260.23,.5+((p.getY(i)+71.71)*Math.cos(a)-(p.getZ(i)+27.96)*Math.sin(a))/67.94)
   g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  }
  const id=finish+(/^0[567]/.test(q.name)?'.bottom':'')
  const m=colors[id]??=new T.MeshStandardMaterial({name:id,color,metalness,roughness,...mirror?etched:{}})
  if(id==='anod'||id==='base.bottom'){
   const p=g.attributes.position,uv=[]
   for(let i=0;i<p.count;i++)uv.push((p.getX(i)+.47*p.getZ(i))/36,(p.getY(i)+.73*p.getZ(i))/36)
   g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
   const texels=new Uint8Array(512*512*4)
   let seed=175
   for(let i=0;i<texels.length;i+=4){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    texels.set([255,178+(seed>>>26),255,255],i)
   }
   const tile=document.createElement('canvas');tile.width=tile.height=512
   tile.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(texels.buffer),512,512),0,0)
   const noise=new T.CanvasTexture(tile)
   noise.wrapS=noise.wrapT=T.RepeatWrapping;noise.magFilter=T.LinearFilter
   noise.minFilter=T.LinearMipmapLinearFilter;noise.generateMipmaps=true;noise.needsUpdate=true
   m.roughnessMap=noise;m.roughness*=1.22
  }
  if(id==='base.bottom'){
   const p=g.attributes.position,c=[]
   for(let i=0;i<p.count;i++){
    const d=(p.getY(i)+71.71)*Math.sin(a)+(p.getZ(i)+27.96)*Math.cos(a)
    const localY=(p.getY(i)+71.71)*Math.cos(a)-(p.getZ(i)+27.96)*Math.sin(a)
    const rebate=Math.abs(localY)<=38.55&&Math.abs(p.getX(i)-161.675)<135.75
    const gain=rebate?(Math.abs(d-.51)<.008?.80:Math.abs(d-.31)<.008?.48:1):1
    c.push(gain,gain,gain)
   }
   g.setAttribute('color',new T.Float32BufferAttribute(c,3));m.vertexColors=true
  }
  if(id==='rubber.bottom'){
   const p=g.attributes.position,uv=[]
   const [x,y]=[[32.675,-37.4],[290.675,-37.4],[26.045,46.70],[297.305,46.70]][Number(q.name.split('.').pop())]
   for(let i=0;i<p.count;i++){
    const h=(p.getY(i)+71.71)*Math.cos(a)-(p.getZ(i)+27.96)*Math.sin(a)
    uv.push(.5-(p.getX(i)-x)/10.56,.5+(h+y)/10.56)
   }
   g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
   if(!m.map){
    const c=document.createElement('canvas');c.width=c.height=512
    const t=c.getContext('2d')
    t.fillStyle='#ffffff';t.fillRect(0,0,512,512)
    t.textAlign='center';t.textBaseline='middle';t.font='bold 62px Arial';t.fillStyle='#69696d'
    t.translate(256,256)
    for(let i=0;i<2;i++) for(const ch of 'EVOWORKS '){
     t.fillText(ch,0,-198);t.rotate(Math.PI/9)
    }
    m.map=new T.CanvasTexture(c);m.map.colorSpace=T.SRGBColorSpace;m.map.anisotropy=8
   }
  }
  if(id==='anod'){
   const p=g.attributes.position,norm=g.attributes.normal,values=[]
   for(let i=0;i<p.count;i++){
    const x=p.getX(i),y=p.getY(i)
    const radius=Math.hypot(Math.max(0,Math.abs(x-161.675)-151.375),Math.max(0,Math.abs(y+71.71)-61.41))
    const v=radius>7.77&&radius<8.78&&p.getZ(i)>0&&norm.getZ(i)<.93?.069:1
    values.push(v,v,v)
   }
   g.setAttribute('color',new T.Float32BufferAttribute(values,3));m.vertexColors=true
  }
  if(id==='engraving'){
   const p=g.attributes.position,c=[]
   for(let i=0;i<p.count;i++){
    const deep=p.getZ(i)<-.16&&p.getZ(i)>-.19
    const gain=deep?.14:1
    c.push(gain,gain,gain)
   }
   g.setAttribute('color',new T.Float32BufferAttribute(c,3));m.vertexColors=true
  }

  const ob=new T.Mesh(g,m)
  ob.name=q.name;ob.userData.role=q.mat;ob.castShadow=true;ob.receiveShadow=q.name!=='05.waist'
  parts[q.name]=ob;root.add(ob)
  if(q.name.startsWith('04.'))picked.push(ob)
 }
 const mech=switches(T,layout);root.add(mech.root)
 const raw=await new GLTFLoader().parseAsync(bytes('__CAPDATA__'),'')
 const extra=await new GLTFLoader().parseAsync(bytes('__SIX__'),'')
 const section6=new Map(),alternates=new Map(),extraMeshes=[]
 extra.scene.traverse(o=>{if(o.isMesh)section6.set(o.userData.id,o)})
 const regular={ShiftRight:'AltShift2',Delete:'Delete4',PageUp:'PgUp3',PageDown:'PgDn2'}
 const themed={...regular,Escape:'Six',Enter:'Agency',CapsLock:'AgencyBar'}
 const source=new Map(),geometry=new Map()
 raw.scene.traverse(o=>{if(o.isMesh)source.set(o.userData.id,o)})
 const keys=new T.Group();keys.name='StarGrey / Cherry';root.add(keys)
 for(const k of layout.keys){
  const art=source.get(k.code),geo=art.geometry
  if(art.userData.w!==k.u||art.userData.h!==k.v||art.userData.row!==[4,4,3,2,1,1][k.row])throw Error(k.code)
  if(!geometry.has(geo))geometry.set(geo,geo.clone().scale(1000,1000,1000).rotateX(Math.PI/2).translate(0,0,-1.1))
  const m=art.material
  if(m.map)m.map.anisotropy=12
  const o=new T.Mesh(geometry.get(geo),m)
  o.castShadow=o.receiveShadow=true;o.name=k.code
  o.position.set(k.x,-k.y,0);o.userData={...k,role:'key',profile:art.userData.geometry}
  keys.add(o);caps[k.code]=o;picked.push(o)
  const choices={stock:art}
  for(const [edition,map] of Object.entries({section6:regular,insignia:themed})){
   const alt=section6.get(map[k.code]||k.code)
   if(!alt||alt.userData.geometry!==art.userData.geometry||alt.userData.w!==k.u||alt.userData.h!==k.v||alt.userData.row!==art.userData.row)throw Error(k.code+' / wrong profile')
   if(alt.material.map)alt.material.map.anisotropy=12
   choices[edition]=alt
   extraMeshes.push({material:alt.material,userData:{role:'key'},name:'caps/'+k.code})
  }
  alternates.set(k.code,choices)
 }
 const meshes=[];root.traverse(o=>{if(o.isMesh)meshes.push(o)})
 const shadow=new T.Mesh(new T.PlaneGeometry(1100,940),new T.ShadowMaterial({opacity:.15}))
 shadow.position.set(161.675,-71.71,-29.18);shadow.rotation.x=-a;shadow.receiveShadow=true
 scene.add(shadow);desk(shadow)
 const rig=studio(renderer,scene,root)
 const all=[...meshes,...extraMeshes]
 fitSurfaces(all)
 const rebake=contact(renderer,scene,all,shadow)
 const passes=new Map()
 function diagnostic(o,kind){
  const role=o.userData.role
  const code=kind+role
  if(!passes.has(code)){
   const rgb={key:0x8fdbe5,anod:0xf4b7c1,base:0xbd88ac,brushed:0xac95d0,chrome:0x688aa7,bright:0xffc867,
    light:0xa8eaf0,halo:0x32b7e9,smoke:0x57477a,rubber:0x5b517b,sole:0x333954,stem:0xf3be4f,switch:0xbef1da,
    foam:0x263454,wire:0x6684a8,plate:0x69968a,mirror:0x91a6c9,matrix:0x294468,gold:0xf5c975}
   const mat=new T.ShaderMaterial({
    uniforms:{base:{value:new T.Color(rgb[role]??0x593f63).convertLinearToSRGB()}},
    vertexShader:'varying vec3 N;varying vec3 P;varying vec3 Nv;void main(){vec4 mv=modelViewMatrix*vec4(position,1.);Nv=normalMatrix*normal;N=mat3(modelMatrix)*normal;P=mv.xyz;gl_Position=projectionMatrix*mv;}',
    fragmentShader:'uniform vec3 base;varying vec3 N;varying vec3 P;varying vec3 Nv;void main(){vec3 n=abs(normalize(N));vec3 col=base;'+
     (kind==='depth'?'float d=clamp(0.5+(length(cameraPosition-vec3(161.675,-71.71,-11.))+P.z)/336.,0.,1.);col=vec3(d);':
     kind==='normals'?'col=normalize(Nv)*.5+.5;':
     'if(max(n.z,max(n.x,n.y))<.971&&n.z>.21&&n.z<.953&&'+(['anod','base','brushed','bright'].includes(role)?'true':'false')+')col=vec3(1.,.53,.18);col*=.60+.40*abs(normalize(Nv).z);')+
     'gl_FragColor=vec4(col,1.);}'
   })
   passes.set(code,mat)
  }
  return passes.get(code)
 }
 const state={pose:'typing',az:0,el:0,zoom:1,led:false,bare:false}
 const poses={
  bottom:[[0,0,-1],[0,1,0]],sideL:[[-1,0,0],[0,0,1]],sideR:[[1,0,0],[0,0,1]],
  south:[[0,-1,0],[0,0,1]],north:[[0,1,0],[0,0,1]],
  star:[[.22,-.49,1],[0,0,1],[302,-104,.25],65],
  guide:[[-.38,-.61,.93],[0,0,1],[38,-22,.25],72],
  legend:[[-.14,-.58,1],[0,0,1],[107,-70,.25],119],
  port:[[.23,1,-.36],[0,0,1],[64.37,-18.05,-26.56],83],
  nw:[[-.7,.73,.71],[0,0,1],[24,-20,0],82], ne:[[.73,.72,.71],[0,0,1],[299,-20,0],82],
  sw:[[-.7,-.72,.73],[0,0,1],[24,-121,0],82],se:[[.69,-.72,.73],[0,0,1],[299,-121,0],82]
 }
 function cameraFor(name,aspect,az,el,zoom){
  if(name==='overlook'){
   const f=overlook
   rig.illuminate('typing')
   const w=Math.max(f.w,aspect*f.h),h=w/aspect
   const camera=new T.PerspectiveCamera(2*Math.atan(h/(f.w*f.proj[0]))*180/Math.PI,aspect,5,5400)
   const mat=new T.Matrix4().fromArray(f.world)
   const ray=V(0,0,1).transformDirection(mat),up=V(0,1,0).transformDirection(mat),axis=V(1,0,0).transformDirection(mat)
   const pos=V().setFromMatrixPosition(mat),dist=pos.distanceTo(origin)
   const target=pos.addScaledVector(ray,-dist)
   ray.applyAxisAngle(axis,el);up.applyAxisAngle(axis,el);ray.applyAxisAngle(up,az)
   camera.position.copy(target).addScaledVector(ray,dist)
   camera.up.copy(up);camera.lookAt(target)
   camera.zoom=zoom;camera.updateProjectionMatrix()
   camera.projectionMatrix.elements[8]=f.proj[8]*f.w/w
   camera.projectionMatrix.elements[9]=f.proj[9]*f.h/h
   camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()
   camera.updateMatrixWorld()
   return camera
  }
  if(!poses[name]){
   const cam=rig.cameraFor(name,aspect,az,el,zoom)
   if(name==='rear'&&!az&&!el)cam.setViewOffset(1000*aspect,1000,0,-62,1000*aspect,1000)
   return cam
  }
  const [D,U,C,w]=poses[name]
  rig.illuminate(name==='bottom'?'bottom':['port','north'].includes(name)?'rear':'typing')
  const center=C?V(...C):origin.clone(),dir=V(...D).normalize().applyAxisAngle(X,-a)
  const up=V(...U).applyAxisAngle(X,-a),axis=up.clone().cross(dir).normalize()
  up.crossVectors(dir,axis)
  dir.applyAxisAngle(axis,el);up.applyAxisAngle(axis,el);dir.applyAxisAngle(up,az)
  const hw=.5*Math.max(name==='bottom'?342:name.startsWith('side')?162:341,(name==='bottom'?164:58)*aspect)/zoom
  const c=C?new T.PerspectiveCamera(360/Math.PI*Math.atan(w/360/aspect/zoom),aspect,2,750):
   new T.OrthographicCamera(-hw,hw,hw/aspect,-hw/aspect,1,1000)
  c.position.copy(center).addScaledVector(dir,C?180:540)
  c.up.copy(up);c.lookAt(center);c.updateMatrixWorld()
  return c
 }
 let camera,queued=false
 function draw(w,h,st=state,pass='beauty'){
  camera=cameraFor(st.pose,w/h,st.az,st.el,st.zoom)
  const under=V(0,0,1).applyQuaternion(camera.quaternion).applyAxisAngle(X,a).z<.03
  shadow.visible=!under&&pass==='beauty'
  renderer.setDrawingBufferSize(w,h,1)
  renderer.shadowMap.needsUpdate=true
  if(!['beauty','cutout'].includes(pass)){
   const original=meshes.map(o=>o.material)
   for(const o of meshes)o.material=diagnostic(o,pass)
   renderer.shadowMap.enabled=false
   renderer.render(scene,camera)
   renderer.shadowMap.enabled=true
   meshes.forEach((o,i)=>o.material=original[i])
  }else renderer.render(scene,camera)
 }
 function refresh(){
  if(queued)return
  queued=true
  requestAnimationFrame(()=>{
   queued=false
   const r=Math.min(1.8,2000/canvas.clientWidth,Math.max(1.22,devicePixelRatio))
   draw(Math.round(canvas.clientWidth*r),Math.round(canvas.clientHeight*r))
  })
 }
 const data=async(blob)=>new Promise(resolve=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.readAsDataURL(blob)})
 async function exportGLB(){
  const top=new T.Group();top.name='EVO75S'
  top.scale.setScalar(.001);top.rotation.x=-Math.PI/2+a
  const obj=root.clone()
  obj.position.copy(origin).negate()
  top.add(obj)
  const buf=await new GLTFExporter().parseAsync(top,{binary:true,onlyVisible:true})
  const test=await new GLTFLoader().parseAsync(buf,'')
  const box=new T.Box3().setFromObject(test.scene,true), size=box.getSize(V()).toArray()
  let count=0
  test.scene.traverse(m=>{if(m.isMesh)count++})
  if(count!==meshes.length||Math.abs(size[0]-.32335)>.00001)throw Error('Invalid assembly '+[count,...size])
  return {glb:await data(new Blob([buf])),count,size}
 }
 function renderView(name,w,h,pass='beauty'){
  draw(w,h,{pose:name,az:0,el:0,zoom:1},pass)
  const c=document.createElement('canvas');c.width=w;c.height=h
  const ct=c.getContext('2d')
  if(pass==='beauty'){
   const bg=ct.createRadialGradient(.37*w,.04*h,0,.43*w,.23*h,.69*w)
   bg.addColorStop(0,'#f7fafa');bg.addColorStop(.69,'#dfe4e6');bg.addColorStop(1,'#ced5d8')
   ct.fillStyle=bg;ct.fillRect(0,0,w,h)
  }
  ct.drawImage(canvas,0,0);return c.toDataURL().split(',')[1]
 }

 const held=new Set()
 function press(code,down){
  if(!caps[code])return
  if(down)held.add(code);else held.delete(code)
  caps[code].position.z=mech.units[code].moving.position.z=down?-3.35:0
  refresh()
 }
 function edition(id){
  if(!['insignia','section6','stock'].includes(id))throw Error('Unknown cap set')
  const assigned=new Set()
  for(const [code,options] of alternates){
   const o=caps[code],part=options[id]
   if(assigned.has(part.userData.id))throw Error('duplicate cap: '+code)
   assigned.add(part.userData.id)
   o.material=part.material;o.userData.printId=part.userData.id
  }
  keys.name=id==='stock'?'EVO75S / StarGrey':'TUTKEYS / Section6 '+id
  state.edition=id
  for(const b of document.querySelectorAll('[data-edition]'))b.setAttribute('aria-pressed',String(b.dataset.edition===id))
  refresh()
 }
 for(const b of document.querySelectorAll('[data-edition]'))b.onclick=()=>edition(b.dataset.edition)
 function activate(pose){
  Object.assign(state,{pose,az:0,el:0,zoom:1})
  for(const btn of document.querySelectorAll('[data-pose]'))btn.setAttribute('aria-pressed',String(btn.dataset.pose===pose))
  refresh()
 }
 function lighting(){
  state.led=!state.led
  for(const name of ['light','matrix','halo']){
   const m=colors[name]
   m.emissive.setHex(state.led?name==='matrix'?0xd9efff:name==='halo'?0x0055ff:0x9adfff:0)
   m.emissiveIntensity=state.led?(name==='matrix'?2.5:1.85):0
  }
  $('#light').setAttribute('aria-pressed',String(state.led));refresh()
 }
 function bare(){
  keys.visible=state.bare;state.bare=!state.bare
  $('#bare').setAttribute('aria-pressed',String(state.bare))
  rebake();refresh()
 }
 for(const btn of document.querySelectorAll('[data-pose]'))btn.onclick=()=>activate(btn.dataset.pose)
 $('#light').onclick=lighting;$('#bare').onclick=bare
 let drag
 canvas.onpointerdown=ev=>{
  const b=canvas.getBoundingClientRect(),ray=new T.Raycaster()
  ray.setFromCamera(new T.Vector2((ev.clientX-b.left)*2/b.width-1,1-(ev.clientY-b.top)*2/b.height),camera)
  const hit=ray.intersectObject(root,true).find(x=>!state.bare||x.object.userData.role!=='key')?.object
  const code=hit?.userData.code
  drag={x:ev.clientX,y:ev.clientY,az:state.az,el:state.el,code,hit}
  canvas.setPointerCapture(ev.pointerId);press(code,true)
 }
 canvas.onpointermove=ev=>{
  if(!drag)return
  const dx=ev.clientX-drag.x,dy=ev.clientY-drag.y
  if(Math.hypot(dx,dy)>4){
   drag.moved=true;press(drag.code,false)
   state.az=drag.az-dx*.006;state.el=drag.el+dy*.006
   refresh()
  }
 }
 canvas.onpointerup=canvas.onpointercancel=()=>{
  if(!drag)return
  if(!drag.moved&&drag.hit?.name.startsWith('04.'))lighting()
  press(drag.code,false);drag=null
 }
 canvas.onwheel=ev=>{ev.preventDefault();state.zoom=T.MathUtils.clamp(state.zoom*Math.exp(-ev.deltaY*.0011),.55,5);refresh()}
 canvas.ondblclick=()=>activate(state.pose)
 addEventListener('keydown',e=>{if(!e.repeat&&caps[e.code]&&!e.metaKey&&!e.ctrlKey&&!e.altKey){e.preventDefault();press(e.code,true)}})
 addEventListener('keyup',e=>press(e.code,false));addEventListener('blur',()=>{for(const code of held)press(code,false)})
 new ResizeObserver(refresh).observe(canvas)
 edition('stock');lighting();activate(state.pose);$('#pending').hidden=true
 window.study={state,edition,cameraFor,meshes,layout,caps,parts,renderer,scene,root,renderView,activate,lighting,bare,press,exportGLB}
}
start().catch(err=>{$('#pending').textContent=err.message;console.error(err);window.startFailure=String(err)})