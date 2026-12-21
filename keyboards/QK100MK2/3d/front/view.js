import * as T from 'three'
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js'
import {keyset} from './keys.js'
import {texture,glyph} from './surfaces.js'
import board from './panel.json'
import layout from './layout.json'
const $=s=>document.querySelector(s),canvas=$('canvas'), scene=new T.Scene(), camera=new T.OrthographicCamera(-1,1,1,-1,.1,1600)
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true})
renderer.setPixelRatio(Math.min(2,Math.max(1.4,devicePixelRatio)))
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
const room=new RoomEnvironment(),env=new T.PMREMGenerator(renderer)
scene.environment=env.fromScene(room,.04).texture
env.dispose();room.dispose()
scene.environmentIntensity=.19
scene.environmentRotation.set(.31,1.1,.44)
const root=new T.Group()
scene.add(root)
const TINT={pink:[0xffdedb,.32,.48],shade:[0x513541,.2,.61],rose:[0xefbbb1,.46,.39],trim:[0xad6c6b,.50,.34],dark:[0x42242e,.39,.49],silk:[0xffe2d6,.41,.37],gasket:[0x613e44,.31,.4],smoke:[0x211e28,.21,.25]}
const display=texture(T,'screen'),touch=texture(T,'touch')
const caps=keyset(T,layout)
const modes={whole:['整机','草莓粉 · 100 键','Esc 旁的小圆键独立控制轴灯。主键与数字区之间有一列双屏组件，右上方另设音量触控与声律灯。',207.5,65.4,451,157,0,.36],
 panel:['三区','两块屏幕与一组声律灯','点击字母键或直接打字，看交互屏和点阵分别反馈。网纹区左右滑动调音量，按中央静音。',350,65,146,152,0,0],
 lcd:['交互屏','竖向 LCD · 交互与状态','灵动岛、动图、打字猫和小游戏共用这块屏。下方配有两颗实体键。左键换主题，右键可调整灵动岛或启停计时示意。',322.5,51,63,64,-.10,.17],
 grid:['点阵','独立 RGB 点阵 · 5 × 5','25 个独立发光单元。试按字母、数字或方向键，在打字模式下显示最近输入。按点阵右下的小胶囊键，可切换雨滴效果。',322.5,85.5,49,43,.12,.21],
 bar:['触控条','九段声律灯 · 音量触控','品牌标下方是灯段，深色网纹面用来调节音量。拖动网纹区，按中央静音。声律为模拟信号。',362.8,15,81,35,-.04,.27]}
const mats={};for(const [name,[color,metalness,roughness]] of Object.entries(TINT))mats[name]=new T.MeshStandardMaterial({color,metalness,roughness})
mats.touch=new T.MeshStandardMaterial({map:touch.tex,roughness:.57,metalness:.24})
mats.display=new T.MeshBasicMaterial({map:display.tex})
const chips=[],levels=[],parts={},meshes=[]
function decode(data,type=Float32Array){const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));return new type(bytes.buffer)}
for(const d of board.parts){
 const g=new T.BufferGeometry(),v=decode(d.p)
 g.setAttribute('position',new T.BufferAttribute(v,3))
 g.setAttribute('normal',new T.BufferAttribute(decode(d.n),3))
 g.setIndex(new T.BufferAttribute(decode(d.i,Uint32Array),1))
 if(d.mat==='display'||d.mat==='touch'){
  const [x,y,z,X,Y]=d.box,uv=[]
  for(let i=0;i<v.length;i+=3)uv.push((v[i]-x)/(X-x),(v[i+1]-y)/(Y-y))
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 }
 const m=mats[d.mat]||new T.MeshBasicMaterial({color:0xfffbf5})
 const obj=new T.Mesh(g,m)
 if(d.mat==='emitter')chips.push(m)
 if(d.mat==='lamp')levels.push(m)
 obj.userData={role:d.mat,orig:m};obj.name=d.name
 obj.castShadow=obj.receiveShadow=true
 root.add(obj);parts[obj.name]=obj;meshes.push(obj)
}
root.add(caps)
const physical={}
for(const k of caps.children){physical[k.name]=k;const m=k.children[0];m.userData={orig:m.material,role:'key',key:k.name};meshes.push(m)}
const keyLight=new T.DirectionalLight(0xfff8f3,1.47)
keyLight.target.position.set(207,-65,0);keyLight.position.set(73,32,249)
keyLight.castShadow=true
Object.assign(keyLight.shadow.camera,{left:-255,right:255,top:224,bottom:-224,near:20,far:550})
keyLight.shadow.mapSize.set(4096,4096);keyLight.shadow.normalBias=.035;keyLight.shadow.bias=-.00012
const rim=new T.DirectionalLight(0xffeef4,.41)
rim.position.set(120,-200,120)
scene.add(new T.HemisphereLight(0xfffcfa,0xe2c9d2,1.13),keyLight,keyLight.target,rim)
const shadow=new T.Mesh(new T.PlaneGeometry(1200,700),new T.ShadowMaterial({opacity:.063}))
shadow.position.set(208,-65,-9.63);shadow.receiveShadow=true;scene.add(shadow)
let pose='whole',style='studio',yaw=0,tilt=0,zoom=1,mode=0,gridMode=0,volume=6,mute=false,history='all',side=1,pressed=false,manualBar=false,detail=0,ends=0,counter=0,target='Q',backlit=false,drag=null,dirty=true
const ink={pink:0xf6b4ba,shade:0x382b4d,rose:0xdf8aa0,trim:0xf2ad55,dark:0x38294e,silk:0xf0bd58,gasket:0x635398,smoke:0x2f2540,touch:0x4c8791,display:0x96b0ff,emitter:0x68f8d4,lamp:0x5effdd,key:0x95dbe1}
let lines
function drawStyle(id){
 style=id;shadow.visible=id==='studio'
 if(!lines&&id!=='studio'){
  lines=new T.LineBasicMaterial({color:0x342d41,transparent:true,opacity:.84})
  for(const obj of meshes){
   const edges=new T.LineSegments(new T.EdgesGeometry(obj.geometry,21),lines);edges.raycast=()=>{};edges.renderOrder=4;obj.add(edges)
  }
 }
 for(const obj of meshes){
  const u=obj.userData
  if(id==='studio')obj.material=u.orig
  else{
   u[id]??=new T.MeshStandardMaterial({color:id==='tone'?ink[u.role]:0xfffdfa,roughness:1,metalness:0,polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:1})
   obj.material=u[id]
  }
  obj.children.forEach(c=>c.visible=id!=='studio')
 }
 renderer.shadowMap.enabled=id==='studio';renderer.shadowMap.needsUpdate=true
 dirty=true;refresh()
}
document.querySelectorAll('aside button').forEach(b=>b.onclick=()=>activate(b.dataset.to))
const sceneLabel={studio:'材质',tone:'结构分色',edge:'线稿'}
function activate(id){
 pose=id;$('#readout').textContent='';const a=modes[id];yaw=a[7];tilt=a[8];zoom=1
 $('h2').textContent=a[1];$('#desc').textContent=a[2]
 $('#action').textContent=({grid:'打字 / 雨滴',lcd:'切换屏幕示意',bar:'声律 / 音量'})[id]||'试敲 Q K 1 0 0'
 refresh();resize()
}
function buttons(selector,entries,cb){
 for(const [id,item] of Object.entries(entries)){
  const b=document.createElement('button');b.value=id;b.textContent=typeof item==='string'?item:item[0]
  b.onclick=()=>{cb(id);b.blur()}
  $(selector).append(b)
 }
}
buttons('#poses',modes,activate);buttons('#styles',sceneLabel,drawStyle)
function refresh(){
 for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-pressed',String(b.value===style||b.value===pose))
 $('#caption').textContent=modes[pose][0]+'　/　'+sceneLabel[style]
}
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight,a=w/h
 renderer.setSize(w,h,false)
 const [,,,cx,y,W,H]=modes[pose],s=Math.max(H,W/a)/zoom
 const diagram=pose==='panel'&&w>=724&&a>1.91&&zoom===1&&yaw===0&&tilt===0
 $('aside').classList.toggle('show',diagram)
 const x=pose==='panel'?diagram?415.05-.176*s*a:415.05-.435*s*a:cx
 camera.left=-s*a/2;camera.right=s*a/2;camera.top=s/2;camera.bottom=-s/2
 camera.position.set(x+620*Math.sin(yaw)*Math.sin(tilt),-y-620*Math.cos(yaw)*Math.sin(tilt),620*Math.cos(tilt))
 camera.up.set(Math.sin(yaw),Math.cos(yaw),0)
 camera.lookAt(x,-y,0)
 camera.updateProjectionMatrix();camera.updateMatrixWorld()
 dirty=true
}
const ray=new T.Raycaster()
function hit(e){
 const r=canvas.getBoundingClientRect()
 ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera)
 return ray.intersectObjects(meshes,false)[0]
}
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
 if(h?.object.userData.key)tap(h.object.userData.key)
}
canvas.onpointermove=e=>{
 if(!drag)return
 let dx=e.clientX-drag.x,dy=e.clientY-drag.y
 if(Math.hypot(dx,dy)>3)drag.move=true
 if(!drag.move)return
 if(drag.hit?.object.name==='touch.surface'){
  hit(e)
  const p=ray.ray.intersectPlane(new T.Plane(new T.Vector3(0,0,1),.285),new T.Vector3())
  if(p)slide(p.x)
 }else{
  yaw=drag.yaw+.004*dx;tilt=Math.min(1.16,Math.max(0,drag.tilt+.005*dy));resize()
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
 drag=null;dirty=true
}
canvas.onpointercancel=()=>{drag=null}
canvas.onwheel=e=>{e.preventDefault();zoom=T.MathUtils.clamp(zoom*Math.exp(-e.deltaY*.001),.66,3.1);resize()}
canvas.ondblclick=()=>activate(pose)
window.addEventListener('keydown',e=>{
 if(e.altKey||e.metaKey||e.ctrlKey||e.repeat||!physical[e.code])return
 if(e.target.tagName==='BUTTON'&&(e.code==='Enter'||e.code==='Space'))return
 if(['Space','Tab','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))e.preventDefault()
 tap(e.code)
})
function screenMode(){mode=(mode+1)%3;detail=0;ends=counter=0;note(['打字猫','灵动岛','动物市场 · 计时示意'][mode]);paint()}
function matrixMode(){gridMode=1-gridMode;note(gridMode?'点阵 · 雨滴':'点阵 · 打字')}
$('#action').onclick=()=>{
 if(style!=='studio')drawStyle('studio')
 if(pose==='lcd')screenMode()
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
 const alive=Object.keys(active)
 for(const k of alive){
  const dt=t-active[k],p=physical[k]
  p.position.z=-3.6*Math.max(0,Math.min(1,dt/52,(211-dt)/92))
  if(dt>211){delete active[k];p.position.z=0}
  renderer.shadowMap.needsUpdate=true;dirty=true
 }
 if(pressed&&t-lastKey>162){paint();pressed=false;dirty=true}
 const tick=Math.floor(t/130)
 if(oldFrame!==tick||dirty){
  const peak=manualBar?(mute?0:volume):Math.round(5+1.9*Math.sin(t*.004)+1.8*Math.sin(t*.011))
  let changed=false
  function apply(m,hex){if(m.userData.hex!==hex){m.color.setHex(hex);m.userData.hex=hex;changed=true}}
  const pattern=glyph(history)
  chips.forEach((m,i)=>{
   const x=i%5,y=Math.floor(i/5)
   const on=gridMode?(y===(tick+x*3)%7):pattern[y]&(16>>x)
   apply(m,on?(history==='all'&&!gridMode?0xfff7ef:0xff5675):0x392936)
  })
  levels.forEach((m,i)=>apply(m,i<peak?0xff5165:0x88464c))
  dirty=dirty||(changed&&style==='studio')
  oldFrame=tick
 }
 if(dirty){renderer.render(scene,camera);dirty=false}
}
window.addEventListener('resize',resize)
renderer.shadowMap.needsUpdate=true
activate('whole')
window.study={activate,drawStyle,tap,parts,scene,caps,renderer,layout,get state(){return {pose,style,history,volume,manualBar,gridMode,mode,detail,counter,mute,backlit}},resize,camera}
frame(performance.now())
