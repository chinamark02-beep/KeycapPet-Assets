import {options} from './options.js'
import {contact} from './occlusion.js'
import * as T from 'three'
import {lightTent,finish,legend,led} from './finish.js'
import {keyset} from './keys.js'
import {texture,glyph} from './surfaces.js'
import {switches} from './switches.js'
import board from '../studio/panel.json'
import layout from '../studio/layout.json'
const $=s=>document.querySelector(s),canvas=$('canvas'), scene=new T.Scene()
let camera=new T.OrthographicCamera(-1,1,1,-1,.1,1600)
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true})
renderer.setPixelRatio(Math.min(2,Math.max(1.4,devicePixelRatio)))
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
if(!options.studio)lightTent(renderer,scene)
const root=new T.Group()
scene.add(root)
const display=texture(T,'screen')
const mats=finish(display)
const lower=board.parts.some(s=>s.name==='lower.base')
const cfg=options.palette
if(cfg){
 for(const [id,color] of Object.entries(cfg.case))mats[id].color.set(color)
 for(const k of layout.keys)Object.assign(k,cfg.keys[k.code],{bounce:options.tint})
}
const caps=(options.keyset||keyset)(T,layout)
const modes={
 whole:['整机','草莓粉 · 100 键','双屏、声律灯和独立灯光键均可试按。按住鼠标拖动，观察铝壳、亮面嵌条和窗口的反光。',207.5,65.4,448,166,.404917,.440578,-5],
 panel:['三区','双屏组件与声律灯','点击字母键或直接打字，同步观察交互屏和点阵。拖动网纹区调节音量，按中央静音。',350,65,146,152,0,0],
 lcd:['交互屏','交互屏 · 透明盖片与内凹双键','彩屏嵌在窄亮边内。下方左圆键切换主题，右圆键调整状态栏或启停计时。拖动查看屏幕反光。',322.5,51,63,62,.265,.43],
 grid:['点阵','点阵窗 · 5 × 5','深色罩片下有 25 个灯格。输入字母、数字或方向键，点下方胶囊键切换打字和雨滴模式。',322.5,85.5,49,41,-.265,.43],
 bar:['触控条','声律灯 · 网孔触控面','浮雕铭牌下是九段声律灯。拖动带孔的深色触控面调音量，按中央静音。声律为模拟信号。',362.8,15,77,32,.21,.52],
 esc:['灯光键','Esc 旁 · 独立背光键','小圆键位于下层平台。上层有双槽、圆孔和深色衬底。按圆键查看背光示意。',35.2+board.dx.main,15.3,52,30,-.32,.53],
 mechanical:['拆帽','轴体与定位板','移开中间六颗键帽。点击轴芯或按住 G、H，观察十字轴芯滑动和轴壳固定的位置。行程按 3.6 mm 模拟。',121,68,94,56,.31,.55,-1],
 stabilizer:['长键','左 Shift · 卫星轴与钢丝','移开左 Shift。按住左 Shift 或点击轴芯，观察三个支点同步下沉。钢丝固定展示。',25.44,96.65,63,31,-.102,.154,-3],
 socket:['帽底','键帽内腔与卫星轴套筒','用 G 和左 Shift 的实际模型翻看帽底。短键有一只十字套筒，长键另有两只支撑套筒。拖动可翻回字面。',130,68,79,33,.078,.40,20],
 bottom:['底面','底壳 · 楔形配重','浅粉色配重沿底面倾斜，中央标识与四个脚垫分别嵌装。左右拖动，可查看侧边与底壳接缝。',207.5,65.4,451,159,Math.PI-.18,.163,-20],
 badge:['底标','底标 · 亮银浮雕与细纹底衬','转动模型，让高光掠过金属字面，观察下方纹理和边缘落差。',207.5,61,218,54,Math.PI-.18,.064,-23],
 port:['后接口','后侧 · USB-C 开口','外侧切口、内圈和中央接触片分别建模。位置与深度为图像推定。',33,5,118,45,Math.PI,1.63,-15],
 rear:['拨杆','后侧 · 双开关','连接方式和系统切换各有独立拨槽。此处只展示结构与标记。',374,5,106,43,Math.PI,1.62,-14]}
if(!lower)for(const id of ['bottom','badge','port','rear'])delete modes[id]
if(options.modes){
 modes.slider=modes.rear
 delete modes.rear
 delete modes.whole
 modes.bottom[2]=modes.bottom[2].replace('浅粉色配重','配重')
}
const chips=[],levels=[],parts={},meshes=[]
function decode(data,type=Float32Array){const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));return new type(bytes.buffer)}
for(const d of board.parts){
 const g=new T.BufferGeometry(),v=decode(d.p)
 g.setAttribute('position',new T.BufferAttribute(v,3))
 g.setAttribute('normal',new T.BufferAttribute(decode(d.n),3))
 g.setIndex(new T.BufferAttribute(decode(d.i,Uint32Array),1))
 if(['display','emitter','lamp','foil','label'].includes(d.mat)){
  const [x,y,z,X,Y,Z]=d.box,uv=[]
  for(let i=0;i<v.length;i+=3){
   if(d.mat==='label')uv.push((X-v[i])/(X-x),(v[i+2]-z)/(Z-z))
   else if(d.mat==='foil')uv.push(v[i]/2.05,v[i+1]/2.05)
   else uv.push((v[i]-x)/(X-x),(v[i+1]-y)/(Y-y))
  }
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 }
 const m=d.mat==='label'?legend(d.name.endsWith('0')?'G/Cable/BT':'Win/Mac',d.name.endsWith('0')):mats[d.mat]||led()
 const obj=new T.Mesh(g,m)
 if(d.name==='rgb.button')obj.material=mats.silk
 if(d.name==='console.grille')obj.material=mats.satin
 if(cfg?.special[d.name]){
  obj.material=obj.material.clone()
  obj.material.color.set(cfg.special[d.name])
 }
 if(d.mat==='emitter')chips.push(m)
 if(d.mat==='lamp')levels.push(m)
 obj.userData={role:d.mat,orig:obj.material};obj.name=d.name
 obj.castShadow=!m.transparent&&d.mat!=='label';obj.receiveShadow=true
 if(m.transparent)obj.renderOrder=2
 root.add(obj);parts[obj.name]=obj;meshes.push(obj)
}
root.add(caps)
const mechanism=switches(T,layout,board), hardware=[], expose=['KeyR','KeyT','KeyY','KeyF','KeyG','KeyH']
root.add(mechanism.root)
mechanism.root.traverse(o=>{if(o.isMesh){o.userData.orig=o.material;hardware.push(o)}})
const physical={}
const buttonTravel={'control.0':.48,'control.1':.48,'grid.pill':.34,'rgb.button':.41}
const touches={}
for(const k of caps.children){physical[k.name]=k;const m=k.children[0];m.userData={orig:m.material,role:'key',key:k.name};meshes.push(m)}
const rig=options.studio?.(renderer,scene,root)
if(rig){
 options.surfaces(meshes)
 Object.assign(modes,options.modes)
}else{
const keyLight=new T.DirectionalLight(0xfffbf9,1.22)
keyLight.target.position.set(207,-65,0);keyLight.position.set(73,32,249)
keyLight.castShadow=true
Object.assign(keyLight.shadow.camera,{left:-255,right:255,top:224,bottom:-224,near:20,far:550})
keyLight.shadow.mapSize.set(4096,4096);keyLight.shadow.normalBias=.035;keyLight.shadow.bias=-.00012
const rim=new T.DirectionalLight(0xffeff4,.325)
rim.position.set(120,-200,120)
const bounce=new T.DirectionalLight(0xfff7f5,1.13)
bounce.position.set(135,69,-156)
scene.add(bounce,new T.HemisphereLight(0xfffcfa,0xe2c9d2,.83),keyLight,keyLight.target,rim)
}
const shadow=new T.Mesh(new T.PlaneGeometry(1200,700),new T.ShadowMaterial({opacity:.076}))
shadow.position.set(208,-65,lower?-23.35:-9.63);if(lower)shadow.rotation.x=-.12217;shadow.receiveShadow=true;scene.add(shadow)
const rebake=contact(renderer,scene,meshes.concat(hardware),shadow)
const tray=new T.Group(), samples=[]
tray.visible=false;scene.add(tray)
for(const [code,x] of [['KeyG',107.2],['ShiftLeft',141.2]]){
 const orig=physical[code].children[0]
 const sample=new T.Mesh(orig.geometry,orig.material)
 sample.userData={orig:orig.material,role:'key'}
 sample.position.set(x,-68,20);sample.rotation.x=Math.PI
 tray.add(sample);samples.push(sample)
}
let pose='whole',style='studio',yaw=0,tilt=0,zoom=1,mode=0,gridMode=0,volume=6,mute=false,history='all',side=1,pressed=false,manualBar=false,detail=0,ends=0,counter=0,target='Q',backlit=false,drag=null,dirty=true
const ink={rubber:0x52495b,chrome:0xd1dfea,foil:0x8ebacc,label:0x967e8d,glass:0x7579ac,tinted:0x654588,polished:0xf2b873,mirror:0xefe6e3,rimmed:0xffb255,satin:0xe1a3c1,black:0x222341,pink:0xf6b4ba,shade:0x382b4d,rose:0xdf8aa0,trim:0xf2ad55,dark:0x38294e,silk:0xf0bd58,gasket:0x635398,smoke:0x2f2540,touch:0x4c8791,display:0x96b0ff,emitter:0x68f8d4,lamp:0x5effdd,key:0x95dbe1}
const wireframes=new Map()
const diagnostic={}, hardwareInk={stem:0xffae51,switch:0x9bcecd,plate:0x859dc4,wire:0x997069}
let lines
function drawStyle(id){
 style=id;shadow.visible=id==='studio'&&Math.cos(yaw)*Math.cos(tilt)>.2&&pose!=='panel'&&pose!=='socket'
 if(!lines&&id!=='studio'){
  lines=new T.LineBasicMaterial({color:0x342d41,transparent:true,opacity:.84})
  for(const obj of [...meshes,...samples]){
   const edges=new T.LineSegments(new T.EdgesGeometry(obj.geometry,21),lines);edges.raycast=()=>{};edges.renderOrder=4;obj.add(edges)
  }
 }
 for(const obj of [...meshes,...samples]){
  const u=obj.userData
  if(id==='studio')obj.material=u.orig
  else{
   u[id]??=new T.MeshStandardMaterial({color:id==='tone'?ink[u.role]:0xfffdfa,roughness:1,metalness:0,transparent:u.orig.transparent,opacity:u.orig.transparent?.29:1,depthWrite:!u.orig.transparent,polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:1})
   obj.material=u[id]
  }
  obj.children.forEach(c=>c.visible=id!=='studio')
 }
 for(const m of hardware){
  const {orig,role}=m.userData
  if(id!=='studio'&&!m.userData.lines){
   if(!wireframes.has(m.geometry))wireframes.set(m.geometry,new T.EdgesGeometry(m.geometry,24))
   const rim=new T.LineSegments(wireframes.get(m.geometry),lines)
   rim.raycast=()=>{};rim.renderOrder=4
   m.add(rim);m.userData.lines=rim
  }
  if(m.userData.lines)m.userData.lines.visible=id!=='studio'
  m.material=id==='studio'?orig:(diagnostic[role+id]??=new T.MeshStandardMaterial({color:id==='tone'?hardwareInk[role]:0xfff9fa,roughness:.88}))
 }
 renderer.shadowMap.enabled=id==='studio';renderer.shadowMap.needsUpdate=true
 dirty=true;refresh()
}
document.querySelectorAll('aside button').forEach(b=>b.onclick=()=>activate(b.dataset.to))
const sceneLabel={studio:'材质',tone:'结构分色',edge:'线稿'}
function activate(id){
 const change=(id!==pose)&&[pose,id].some(p=>p==='mechanical'||p==='stabilizer'||p==='socket')
 root.visible=id!=='socket';tray.visible=!root.visible
 for(const code of expose)physical[code].visible=id!=='mechanical'
 physical.ShiftLeft.visible=id!=='stabilizer'
 if(change&&id!=='socket')rebake()
 renderer.shadowMap.needsUpdate=true
 rig?.illuminate(id)
 pose=id;$('#readout').textContent='';const a=modes[id];yaw=a[7];tilt=a[8];zoom=1
 $('h2').textContent=a[1];$('#desc').textContent=a[2]
 $('#action').textContent=({mechanical:'试按六颗轴芯',stabilizer:'试按左 Shift',socket:'查看轴体',esc:'切换背光',bottom:'查看底标',badge:'返回底面',port:'查看拨杆',[rig?'slider':'rear']:'查看接口',grid:'打字 / 雨滴',lcd:'切换屏幕示意',bar:'声律 / 音量'})[id]||'试敲 Q K 1 0 0'
 refresh();resize()
}
function buttons(selector,entries,cb){
 for(const [id,item] of Object.entries(entries)){
  const b=document.createElement('button');b.value=id;b.textContent=typeof item==='string'?item:item[0]
  b.onclick=()=>{cb(id);b.blur()}
  $(selector).append(b)
 }
}
buttons('#poses',{...options.modes,...modes},activate);buttons('#styles',sceneLabel,drawStyle)
function refresh(){
 for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-pressed',String(b.value===style||b.value===pose))
 $('#caption').textContent=modes[pose][0]+'　/　'+sceneLabel[style]
}
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight,a=w/h
 renderer.setSize(w,h,false)
 if(rig?.poses[pose]){
  $('aside').classList.remove('show')
  camera=rig.cameraFor(pose,a,yaw,tilt,zoom)
  shadow.visible=style==='studio'&&camera.userData.dir[2]>.2
  dirty=true
  return
 }
 if(!camera.isOrthographicCamera)camera=new T.OrthographicCamera(-1,1,1,-1,.1,1600)
 const [,,,cx,y,W,H]=modes[pose],s=Math.max(H,W/a)/zoom
 const diagram=pose==='panel'&&w>=724&&a>1.91&&zoom===1&&yaw===0&&tilt===0
 $('aside').classList.toggle('show',diagram)
 const x=pose==='panel'?(diagram?415.05-.176*s*a:350):cx
 const z=modes[pose][9]||0
 camera.left=-s*a/2;camera.right=s*a/2;camera.top=s/2;camera.bottom=-s/2
 const ct=Math.cos(tilt),st=Math.sin(tilt),cy=Math.cos(yaw),sy=Math.sin(yaw)
 shadow.visible=style==='studio'&&cy*ct>.2&&pose!=='panel'&&pose!=='socket'
 camera.position.set(x+620*sy,-y-620*cy*st,z+620*cy*ct)
 camera.up.set(0,ct,st)
 camera.lookAt(x,-y,z)
 camera.updateProjectionMatrix();camera.updateMatrixWorld()
 dirty=true
}
const ray=new T.Raycaster()
function hit(e){
 const r=canvas.getBoundingClientRect()
 ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera)
 if(pose==='socket')return
 const visible=pose==='mechanical'||pose==='stabilizer'?[...meshes.filter(m=>m.parent.visible),...hardware.filter(m=>physical[m.userData.key]?.visible===false)]:meshes
 const first=ray.intersectObjects(visible,false)[0]
 if(first?.object.name==='touch.mesh')first.object=parts['touch.surface']
 return first
}
const held=new Set()
function release(code){
 if(held.delete(code)&&code in active)active[code]=Math.max(active[code],performance.now()-119)
}
window.addEventListener('keyup',e=>release(e.code))
window.addEventListener('blur',()=>{for(const k of held)release(k)})
let active={},lastKey=0,previewEnd=0
const note=s=>{$('#readout').textContent=s;dirty=true}
function paint(hand=0){display.draw(hand,mode,'12:30',detail,counter,target);dirty=true}
function themeAction(){
 if(mode===1){detail=(detail+1)%3;note(['状态栏展开','状态栏缩小','状态栏隐藏'][detail])}
 else if(mode===2){
  ends=ends?0:performance.now()+60000;counter=ends?60:0;target='Q'
  note(ends?'试按屏中所示字母':'已结束')
 }else note('打字猫 · 直接按字母键')
 paint()
}
function axisLight(){
 backlit=!backlit
 mechanism.deck.userData.orig.emissive.setHex(backlit?0xbb2d66:0)
 mechanism.units.KeyG.fixed.children[0].userData.orig.emissive.setHex(backlit?0x762344:0)
 mats.shade.emissive.setHex(backlit?0x7c244c:0)
 note(backlit?'轴灯亮起示意':'轴灯关闭示意')
}
function tap(code){
 const key=physical[code]
 if(!key)return
 active[code]=performance.now();lastKey=performance.now();history=code
 if(mode===2&&counter&&code==='Key'+target)target=String.fromCharCode(65+((target.charCodeAt(0)-65+7)%26))
 pressed=true;side=3-side;dirty=true
 paint(side)
 $('#readout').textContent=code.replace(/^Key|^Digit/,'')
}
function slide(x){
 volume=Math.min(9,Math.max(0,drag.base+Math.round((x-drag.hit.point.x)/4.5)))
 mute=false;manualBar=true;$('#readout').textContent='音量示意  '+volume+' / 9';dirty=true
}
canvas.onpointerdown=e=>{
 const h=hit(e)
 drag={x:e.clientX,y:e.clientY,yaw,tilt,base:volume,hit:h,move:false}
 canvas.setPointerCapture(e.pointerId)
 if(buttonTravel[h?.object.name])touches[h.object.name]=performance.now()
 const code=h?.object.userData.key
 if(code&&!held.has(code)){drag.code=code;held.add(code);tap(code)}
}
canvas.onpointermove=e=>{
 if(!drag)return
 let dx=e.clientX-drag.x,dy=e.clientY-drag.y
 if(Math.hypot(dx,dy)>3)drag.move=true
 if(!drag.move)return
 if(drag.code){release(drag.code);drag.code=null}
 if(drag.hit?.object.name==='touch.surface'){
  hit(e)
  const p=ray.ray.intersectPlane(new T.Plane(new T.Vector3(0,0,1),.312),new T.Vector3())
  if(p)slide(p.x)
 }else{
  yaw=drag.yaw+.004*dx;tilt=drag.tilt+.005*dy;resize()
 }
}
canvas.onpointerup=e=>{
 if(drag&&!drag.move&&drag.hit){
  const name=drag.hit.object.name
  if(name==='touch.surface'&&Math.abs(drag.hit.point.x-358.555)<6.4){mute=!mute;manualBar=true;$('#readout').textContent=mute?'静音示意':'音量示意  '+volume+' / 9'}
  if(name==='control.0')screenMode()
  if(name==='control.1')themeAction()
  if(name==='grid.pill')matrixMode()
  if(name==='rgb.button')axisLight()
 }
 if(drag?.code)release(drag.code)
 drag=null;dirty=true
}
canvas.onpointercancel=()=>{if(drag?.code)release(drag.code);drag=null}
canvas.onwheel=e=>{e.preventDefault();zoom=T.MathUtils.clamp(zoom*Math.exp(-e.deltaY*.001),.66,3.1);resize()}
canvas.ondblclick=()=>activate(pose)
window.addEventListener('keydown',e=>{
 if(e.altKey||e.metaKey||e.ctrlKey||!physical[e.code])return
 if(e.target.tagName==='BUTTON'&&(e.code==='Enter'||e.code==='Space'))return
 if(['Space','Tab','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))e.preventDefault()
 if(e.repeat||held.has(e.code))return
 held.add(e.code);tap(e.code)
})
function screenMode(){mode=(mode+1)%3;detail=0;ends=counter=0;note(['打字猫','灵动岛','动物市场 · 计时示意'][mode]);paint()}
function matrixMode(){gridMode=1-gridMode;note(gridMode?'点阵 · 雨滴':'点阵 · 打字')}
$('#action').onclick=()=>{
 if(style!=='studio')drawStyle('studio')
 if(pose==='socket')activate('mechanical')
 else if(pose==='stabilizer')tap('ShiftLeft')
 else if(pose==='mechanical'){
  if(performance.now()>previewEnd){
   previewEnd=performance.now()+1510
   expose.forEach((code,i)=>setTimeout(()=>{if(pose==='mechanical')tap(code)},i*245))
  }
 }
 else if(pose==='esc')axisLight()
 else if(pose==='bottom')activate('badge')
 else if(pose==='badge')activate('bottom')
 else if(pose==='port')activate(rig?'slider':'rear')
 else if(pose===(rig?'slider':'rear'))activate('port')
 else if(pose==='lcd')screenMode()
 else if(pose==='grid')matrixMode()
 else if(pose==='bar'){manualBar=!manualBar;mute=false;$('#readout').textContent=manualBar?'音量示意  '+volume+' / 9':'模拟声律'}
 else if(performance.now()>previewEnd){
  previewEnd=performance.now()+1900
  ;['KeyQ','KeyK','Digit1','Digit0','Digit0'].forEach((code,i)=>setTimeout(()=>tap(code),i*380))
 }
}
let oldFrame=-1
function frame(t){
 requestAnimationFrame(frame)
 if(ends){const left=Math.max(0,Math.ceil((ends-t)/1000));if(counter!==left){counter=left;paint();if(!left){ends=0;note('时间到')}}}
 for(const k of Object.keys(touches)){
  const dt=t-touches[k]
  parts[k].position.z=-buttonTravel[k]*Math.max(0,Math.min(1,dt/49,(195-dt)/91))
  if(dt>=195){delete touches[k];parts[k].position.z=0}
  renderer.shadowMap.needsUpdate=true;dirty=true
 }
 const alive=Object.keys(active)
 for(const k of alive){
  const dt=held.has(k)?Math.min(100,t-active[k]):t-active[k],p=physical[k]
  const last=p.position.z
  p.position.z=-3.6*Math.max(0,Math.min(1,dt/52,(211-dt)/92))
  if(dt>211){delete active[k];p.position.z=0}
  mechanism.units[k].moving.position.z=p.position.z
  if(last===p.position.z)continue
  renderer.shadowMap.needsUpdate=true;dirty=true
 }
 if(pressed&&t-lastKey>162){paint();pressed=false;dirty=true}
 const tick=Math.floor(t/130)
 if(oldFrame!==tick||dirty){
  const peak=manualBar?(mute?0:volume):Math.round(5+1.9*Math.sin(t*.004)+1.8*Math.sin(t*.011))
  let changed=false
  function apply(m,hex){if(m.userData.hex!==hex){m.color.setHex(hex);m.userData.hex=hex;changed=true}}
  const pattern=glyph(history)
  mats.tinted.userData.hot.value=history==='all'&&!gridMode?0:1
  chips.forEach((m,i)=>{
   const x=i%5,y=Math.floor(i/5)
   const on=gridMode?(y===(tick+x*3)%7):pattern[y]&(16>>x)
   mats.tinted.userData.dots.value[i]=on?1:0
   apply(m,on?(history==='all'&&!gridMode?0xfffefe:0xff3627):0x473a43)
  })
  levels.forEach((m,i)=>apply(m,cfg?(i<peak?0x9deaff:0x304966):(i<peak?0xd84c45:0x77382f)))
  dirty=dirty||(changed&&style==='studio'&&['panel','bar','grid','whole','typing','top','front','left','lcd','reference'].includes(pose))
  oldFrame=tick
 }
 if(dirty){renderer.render(scene,camera);dirty=false}
}
window.addEventListener('resize',resize)
renderer.shadowMap.needsUpdate=true
activate(rig?'typing':'whole')
window.study={mechanism,modes,activate,drawStyle,tap,parts,scene,caps,renderer,layout,get state(){return {pose,style,history,volume,manualBar,gridMode,mode,detail,counter,mute,backlit}},resize,get camera(){return camera},cameraFor:rig?.cameraFor}
frame(performance.now())
