import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {keys} from './keys.js';
import meshes from './frame.json';
const $=s=>document.getElementById(s), v=(...xyz)=>new T.Vector3(...xyz);
const r=new T.WebGLRenderer({canvas:$('scene'),antialias:true,preserveDrawingBuffer:true,alpha:true,powerPreference:'high-performance'});
r.setPixelRatio(1);
const scene=new T.Scene(),camera=new T.OrthographicCamera(-160,160,90,-90,1,1750);
const controls=new OrbitControls(camera,r.domElement);
controls.minZoom=.29;controls.maxZoom=25;controls.zoomToCursor=true;controls.screenSpacePanning=true;
const env=new RoomEnvironment(),pm=new T.PMREMGenerator(r);
scene.environment=pm.fromScene(env,.026).texture;scene.environmentIntensity=.525;env.dispose();pm.dispose();
function keyLight(pos,color,energy){const l=new T.DirectionalLight(color,energy);l.position.set(...pos);scene.add(l)}
keyLight([-6,9,4],0xfff7ee,.95);keyLight([7,3,-6],0xf4f8ff,.79);keyLight([1,-4,-2],0xffefe8,.72);
scene.add(new T.HemisphereLight(0xfff9f7,0xfbf5f4,.3));
const palette={opal:[0xf1f0eb,.54,.04],foam:[0x373942,.96,0],shell:[0xf5d9d8,.335,.35],rose:[0xeacac7,.32,.53],insert:[0xe5b9ac,.29,.81],silver:[0xe0dedc,.27,.75],steel:[0x888485,.33,.75],dark:[0x24252a,.59,.18],light:[0xf3efe6,.52,.09],rubber:[0xc4bfc0,.71,.08],mirror:[0xbcb9ba,.18,.92]};
const mats={};for(const [key,[color,roughness,metalness]] of Object.entries(palette))mats[key]=new T.MeshStandardMaterial({color,roughness,metalness,name:key});
// Porous side edge. Physical sampling in millimetres so rotation and zoom preserve the grain.
const pores=document.createElement('canvas');pores.width=pores.height=256;
const ctx=pores.getContext('2d'),ico=ctx.createImageData(256,256);
let seed=3795;
function nextRand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
for(let j=0;j<ico.data.length;j+=4){
 const c=80+125*nextRand()+48*(nextRand()>.87?1:0);
 ico.data[j]=ico.data[j+1]=ico.data[j+2]=c;ico.data[j+3]=255;
}
ctx.putImageData(ico,0,0);
const grain=new T.CanvasTexture(pores);
grain.wrapS=grain.wrapT=T.RepeatWrapping;grain.colorSpace=T.SRGBColorSpace;
mats.foam.map=grain;
// Satin roughness variations have their own UVs on machined stock.
// Normals and mesh outlines remain those of the CAD body.
const satin=document.createElement('canvas');satin.width=satin.height=256;
const surface=satin.getContext('2d'),salt=surface.createImageData(256,256);
for(let j=0;j<salt.data.length;j+=4){
 salt.data[j]=salt.data[j+2]=255;salt.data[j+1]=149+nextRand()*105;salt.data[j+3]=255;
}
surface.putImageData(salt,0,0);
const satinMap=new T.CanvasTexture(satin);
satinMap.wrapS=satinMap.wrapT=T.RepeatWrapping;
for(const key of ['insert','shell','rose','silver']){
 const m=mats[key];m.roughnessMap=satinMap;m.roughness*=key==='insert'?1.02:1.22;
}
function unpack(txt,Ty){let s=atob(txt),a=new Uint8Array(s.length);for(let i=0;i<a.length;i++)a[i]=s.charCodeAt(i);return new Ty(a.buffer)}
const board=new T.Group();board.name='QK60 HE F';scene.add(board);
let highlight=false,unframed=false;
import {mapFaces,stock,keyMap} from './surface.js';
const diagnostics=new Map();
function prepareFaces(o,m){
 diagnostics.set(o,{original:o.material,cols:mapFaces(m,o.geometry)});
}
function selectFaces(){
 for (const [o,t] of diagnostics){
  if(highlight){o.geometry.setAttribute('review',t.cols);o.material=stock}
  else {o.geometry.deleteAttribute('review');o.material=t.original}
 }
 for(const [o,m] of keysPaint)o.material=m[+highlight];
 $('legend').hidden=!highlight;
 $('facet').classList.toggle('on',highlight);
}
const frame=new T.Group();frame.name='FRAME';board.add(frame);
for(const m of meshes){
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.BufferAttribute(unpack(m.p,Float32Array),3));
 g.setAttribute('normal',new T.BufferAttribute(unpack(m.n,Float32Array),3));
 g.setIndex(new T.BufferAttribute(unpack(m.i,Uint32Array),1));
 if(m.material==='foam'||mats[m.material].roughnessMap){
  const {position:P,normal:N}=g.attributes,uvs=[];
  for(let i=0;i<P.count;i++)uvs.push((Math.abs(N.getX(i))>.7?P.getZ(i):P.getX(i))/14,(Math.abs(N.getY(i))>.7?P.getZ(i):P.getY(i))/14);
  g.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));
 }
 const o=new T.Mesh(g,mats[m.material]);o.name=m.id;o.userData.category=m.kind;
 frame.add(o);prepareFaces(o,m);
}
const kit=keys(T),H=kit.items.find(k=>k.code==='KeyH'),slope=T.MathUtils.degToRad(5.5);
kit.group.rotation.x=slope;
const plate=29.05+(-2.05-58)*Math.tan(slope)-8.5;
kit.group.position.set(0,plate,2.05);board.add(kit.group);
const keysPaint=keyMap(kit);
const analysis=new T.WebGLRenderTarget(16,16,{minFilter:T.NearestFilter,magFilter:T.NearestFilter});
const normal=new T.MeshNormalMaterial(),nd=new T.WebGLRenderTarget(16,16,{depthTexture:new T.DepthTexture(16,16,T.UnsignedIntType)}),beauty=new T.WebGLRenderTarget(16,16,{samples:4});
const flat=new T.OrthographicCamera(-1,1,1,-1,0,1),pass=new T.Scene();
const uniforms={surface:{value:false},perspectiveMode:{value:false},depthTex:{value:nd.depthTexture},N:{value:nd.texture},b:{value:beauty.texture},screen:{value:new T.Vector2()},line:{value:false},mm:{value:1}};
const filter=new T.ShaderMaterial({uniforms,vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,
fragmentShader:`uniform sampler2D N,depthTex,b;uniform vec2 screen;uniform bool line;uniform float mm;varying vec2 v;
uniform bool perspectiveMode,surface;float dist(vec2 uv){float q=texture2D(depthTex,uv).x;return perspectiveMode?1750./(1750.-q*1749.):q*1749.;}
void main(){
 vec4 c=texture2D(b,v);float z=dist(v);vec3 n=normalize(texture2D(N,v).rgb*2.-1.);
 if(surface){
  float edge=0.;float joint=0.;
  for(int j=0;j<4;j++){
   float a=1.57079633*float(j);vec2 w=vec2(cos(a),sin(a))/screen;
   vec3 other=normalize(texture2D(N,v+w).rgb*2.-1.);
   vec4 nearCol=texture2D(b,v+w);
   float diff=abs(z-dist(v+w));
   float slope=mm*abs(dot(n.xy,w*screen))/max(.045,n.z);
   float stepEdge=smoothstep(.026,.19,diff-1.2*slope);
   float crease=smoothstep(.058,.38,1.-dot(n,other));
   float face=step(.00199,abs(c.a-nearCol.a));
   float tone=smoothstep(.047,.18,length(c.rgb-nearCol.rgb));
   edge=max(edge,max(crease,max(stepEdge,.83*tone)));
   joint=max(joint,face);
  }
  vec3 fill=z>=1748.9?vec3(1.):c.rgb;
  float ink=max(.96*edge,.69*joint);
  gl_FragColor=vec4(mix(fill,vec3(.059,.065,.092),ink),1.);return;
 }
 if(line){
 float e=0.;
 for(int j=0;j<4;j++){
 float a=1.57079633*float(j);vec2 w=vec2(cos(a),sin(a))*.89/screen;
 vec3 s=normalize(texture2D(N,v+w).rgb*2.-1.);
 float delta=abs(dist(v+w)-z);float baseline=mm*abs(dot(n.xy,w*screen))/max(.045,n.z);
 e=max(e,max(smoothstep(.025,.27,1.-dot(n,s)),smoothstep(.06,.33,delta-1.28*baseline)));}
 gl_FragColor=vec4(mix(vec3(1.),vec3(.021,.042,.047),e),1.);
 }else{
 float ao=0.;
 if(z<1748.5){
 for(int i=0;i<18;i++){
 float a=float(i)*2.39996;float d=1.15+min(60.,4.1/mm)*pow(float(i)/18.,1.57);
 vec2 offs=d*vec2(cos(a),sin(a));
 float dz=z-dist(v+offs/screen);
 vec3 dp=vec3(offs*mm,dz);float l=length(dp);
 ao+=max(0.,dot(n,dp)/l-.09)*(1.-smoothstep(.14,13.,l));
 }
 }
 gl_FragColor=vec4(c.rgb*max(.21,1.-ao*.22)*.935,c.a);
 }
 #include <colorspace_fragment>
}`});
pass.add(new T.Mesh(new T.PlaneGeometry(2,2),filter));
let width=1,height=1,mode=false,isolated=false,lift=false,loose=false,manual=false;
const presets={
 overview:['整机',[.78,.9,1.52],[0,16,0],338,175],
 top:['顶面',[0,1,0],[0,16,0],321,138],
 bottom:['底面',[0,-1,0],[0,16,0],321,138],
 front:['前面',[0,0,1],[0,18.3,0],321,52],
 rear:['后面',[0,0,-1],[0,18.3,0],321,52],
 left:['左侧',[-1,0,0],[0,18.3,0],142,54],
 right:['右侧',[1,0,0],[0,18.3,0],142,54],
 lb:['左后 · 铭牌',[-.63,.88,.48],[-122,22,-36],112,63],
 rb:['右后 · 后梁',[1,.41,-.63],[129,19,-36],102,58],
 lf:['左前 · Ctrl',[-.88,.49,1.2],[-127,14,41],98,60],
 rf:['右前 · Fn',[.86,.49,1.01],[127,14,41],98,60],
 usb:['USB-C',[-.32,.88,-1],[-118,18,-51],88,53],
 window:['侧窗',[1,0,0],[144,14,1],129,48,[0,Math.cos(slope),Math.sin(slope)]],
 turn:['后角转面',[1,.38,-.73],[145,17,-47],62,46],
 latch:['金属件托台',[1,.47,-.68],[146,10,-28.3],33,23],
 stem:['H 轴体',[.07,1,.26],[-4.76,20,1.3],64,52]
};
let active='overview',renderQueued=false;
function size(w,h){
 width=w;height=h;r.setSize(w,h,false);
 for(const t of [beauty,nd,analysis])t.setSize(w,h);
 uniforms.screen.value.set(w,h);
}
let customCamera;
function draw(){
 renderQueued=false;
 scene.updateMatrixWorld(true);
 uniforms.surface.value=highlight;uniforms.b.value=highlight?analysis.texture:beauty.texture;
 uniforms.line.value=mode;uniforms.perspectiveMode.value=!!customCamera;
 uniforms.mm.value=(camera.right-camera.left)/camera.zoom/width;
 const decals=[];board.traverse(o=>{if(o.name==='Printed crown'&&o.visible){o.visible=false;decals.push(o)}});
 scene.overrideMaterial=normal;r.setRenderTarget(nd);r.render(scene,customCamera||camera);scene.overrideMaterial=null;
 for(const o of decals)o.visible=true;
 if(!mode){r.setRenderTarget(highlight?analysis:beauty);r.render(scene,customCamera||camera)}
 r.setRenderTarget(null);r.render(pass,flat);
}
function schedule(){if(!renderQueued&&!manual){renderQueued=true;requestAnimationFrame(draw)}}
controls.addEventListener('change',schedule);
function setView(dir,target,W,H,up){
 const span=Math.max(W,H*width/height),hh=span*height/width/2;
 Object.assign(camera,{left:-span/2,right:span/2,top:hh,bottom:-hh,zoom:1});
 camera.up.set(...(up||((!dir[0]&&!dir[2])?[0,0,-1]:[0,1,0])));
 controls.target.set(...target);camera.position.copy(controls.target).addScaledVector(v(...dir).normalize(),810);
 camera.lookAt(controls.target);camera.updateProjectionMatrix();
}
function layout(){
 $('probe').hidden=true;
 document.querySelector('.hint').textContent=highlight?'点击可见表面查看模型进深　·　拖动旋转　滚轮缩放':'拖动旋转　滚轮缩放　右键拖动平移　点击或按键试压';
 $('unframe').textContent=unframed?'装回侧框':'取下侧框';
 selectFaces();
 kit.group.visible=!isolated;H.cap.visible=!loose;
 kit.group.position.y=plate+(lift?26:0);
 for(const o of frame.children){
 const kind=o.userData.category;
 o.visible=!(unframed&&kind==='side');
 const sign=o.name.endsWith('_L')?-1:1;
 o.position.set(...(!lift?[0,0,0]:kind==='floor'?[0,-27,0]:o.name.startsWith('Mount_support')?[0,-24,0]:o.name==='Mount_cellular_foam'?[0,-14,0]:o.name==='Mount_pcb'?[0,-7,0]:kind==='side'?[sign*20,0,0]:kind==='rear'?[0,0,-19]:kind==='apron'?[0,0,18]:[0,0,0]));
 }
 for(const [id,val] of [['unframe',unframed],['ink',mode],['case',isolated],['peel',loose],['pop',lift]])$(id).classList.toggle('on',val);
}
function view(id){
 active=id;const [name,d,t,w,h,up]=presets[id];
 $('name').textContent=name+'　/　'+(mode?'可见轮廓':highlight?'曲面分色':'三维模型');
 document.querySelectorAll('[data-id]').forEach(el=>el.classList.toggle('on',el.dataset.id===id));
 if(id==='window'||id==='latch'){loose=false;isolated=false;lift=false}
 if(id==='stem'){loose=true;isolated=false;lift=false}
 layout();setView(d,t,lift?w*1.37:w,lift?h+75:h,up);
 controls.update();schedule();
}
for(const [i,[id,p]] of Object.entries(Object.entries(presets))){
 let b=document.createElement('button');b.dataset.id=id;b.textContent=p[0];b.onclick=()=>view(id);
 $(i<7?'views':'corners').append(b);
}
function toggle(){layout();schedule()}
$('facet').onclick=()=>{highlight=!highlight;mode=false;$('name').textContent=presets[active][0]+'　/　'+(highlight?'曲面分色':'三维模型');toggle()};
$('ink').onclick=()=>{highlight=false;mode=!mode;$('name').textContent=presets[active][0]+'　/　'+(mode?'可见轮廓':highlight?'曲面分色':'三维模型');toggle()};
$('unframe').onclick=()=>{
 unframed=!unframed;
 if(unframed){isolated=false;lift=false}
 $('unframe').textContent=unframed?'装回侧框':'取下侧框';
 toggle()
};
$('case').onclick=()=>{unframed=false;isolated=!isolated;toggle()};
$('peel').onclick=()=>{loose=!loose;isolated=false;toggle()};
$('pop').onclick=()=>{unframed=false;lift=!lift;view('overview')};
$('reset').onclick=()=>{unframed=false;loose=false;lift=false;isolated=false;highlight=false;mode=false;view('overview')};
for(const [s,q] of [['in',1.32],['out',.76]])$('zoom'+s).onclick=()=>{camera.zoom=T.MathUtils.clamp(camera.zoom*q,.29,25);camera.updateProjectionMatrix();schedule()};
function resize(){if(manual)return;const b=$('scene').getBoundingClientRect(),k=Math.min(2,Math.max(1.1,devicePixelRatio),2460/b.width);size(Math.round(b.width*k),Math.round(b.height*k));view(active)}
const hit=new T.Raycaster(),cursor=new T.Vector2();
function press(item){
 if(!item)return;const t=performance.now();item.t=t;
 let elapsed=0,previous=t;
 function step(now){
 if(item.t!==t)return;
 elapsed+=Math.min(85,Math.max(0,now-previous));previous=now;
 const p=Math.min(1,elapsed/315);const travel=-3.4*Math.min(1,Math.sin(p*Math.PI)*1.65);
 item.cap.position.y=item.stem.position.y=travel;schedule();if(p<1)requestAnimationFrame(step)
 }
 requestAnimationFrame(step);
}
let down;$('scene').addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY]});
$('scene').addEventListener('pointerup',e=>{
 if(e.button!==0||!down||(isolated&&!highlight)||Math.hypot(down[0]-e.clientX,down[1]-e.clientY)>4)return;
 const b=$('scene').getBoundingClientRect();cursor.set((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2);
 hit.setFromCamera(cursor,camera);
 if(highlight){
   const probe=$('probe'),hits=hit.intersectObjects(board.children,true);
   const first=hits.find(t=>{if(t.object.name==='Printed crown')return false;for(let a=t.object;a;a=a.parent)if(!a.visible)return false;return true});
   probe.hidden=!first;if(!first)return;
   const {object:o,point:pt}=first,tag=o.name,x=Math.abs(pt.x),z=pt.z;
   const part=tag.startsWith('Side_lintel')?(Math.abs(x-146.1)<.012?'内收斜撑':Math.abs(x-146.44)<.012?'楔形梁':Math.abs(x-146.68)<.012?'上边梁':'侧框过渡面')
     :tag.startsWith('Mount_plate_edge')?'定位板侧沿与刻字':tag.includes('foam')?'泡棉':tag.startsWith('Side_bottom')?'底边梁':tag.startsWith('Side_hood')?'后角侧框':tag.startsWith('Side_clevis')?'前角侧框'
     :tag.includes('Skirt')?'键帽':tag.includes('bolt')?'紧固件':tag.startsWith('Apron')?'前框':tag.startsWith('floor_')?'底部组件':tag.startsWith('rear_')?'后框':tag.startsWith('Side_release')?'侧扣':!o.userData.category?'轴体与卫星轴':tag;
   const ref=x>116?(pt.x>0?'右':'左')+'侧最外平面内 '+(148.95-x).toFixed(2)+' mm':'横向 X = '+pt.x.toFixed(2)+' mm';
   probe.textContent=part+'　·　'+(lift?'分层状态，装回后显示深度':ref+'　·　距前端 '+(60.45-z).toFixed(2)+' mm　·　距桌面 '+pt.y.toFixed(2)+' mm');
   return;
 }
 const pick=hit.intersectObjects(kit.items.flatMap(k=>k.cap.visible?[k.cap]:[k.stem]),true)[0];
 if(pick)press(kit.items.find(k=>[k.cap,k.stem].includes(pick.object.parent)));
});
window.addEventListener('keydown',e=>{if(!e.repeat&&!e.metaKey&&!e.ctrlKey&&!e.altKey)press(kit.items.find(k=>k.code===e.code))});
window.addEventListener('resize',resize);$('status').remove();resize();
if(location.hash==='#window')view('window');
if(location.hash==='#surfaces'){highlight=true;view('window')}
if(location.hash==='#turn'){highlight=true;view('turn')}
if(location.hash==='#latch')view('latch')
window.studio={
 board,kit,draw,view,
 photo(id,w,h,lines,custom,cut=false,hide=false){
 manual=true;unframed=lines==='open'||lines==='exposed';mode=lines===true;highlight=lines==='facets'||lines==='exposed';isolated=hide;lift=false;loose=cut;size(w,h);view(id);
 customCamera=null;
 if(custom){
  setView(...custom);
  let [dir,center,span,fH,up,d]=custom;
  if(d){
   const a=new T.PerspectiveCamera(2*Math.atan(fH/(2*d))*180/Math.PI,w/h,1,1750);
   a.up.set(...up);a.position.set(...center).addScaledVector(v(...dir).normalize(),d);a.lookAt(v(...center));customCamera=a;
  }
 }draw();
 return r.domElement.toDataURL('image/png').split(',')[1]
 },
 async glb(){
 manual=true;unframed=false;highlight=false;lift=false;loose=false;isolated=false;layout();
 board.scale.setScalar(.001);board.updateMatrixWorld(true);
 const data=await new GLTFExporter().parseAsync(board,{binary:true,onlyVisible:true});
 board.scale.setScalar(1);board.updateMatrixWorld(true);
 const restored=(await new GLTFLoader().parseAsync(data,'')).scene;
 const bounds=o=>new T.Box3().setFromObject(o,true).getSize(v()).toArray();
 const sizes=[bounds(board),bounds(restored).map(x=>x*1000)];
 const a=new Uint8Array(data);
 for(let i=0;i<a.length;i+=196608){
 let text='';for(let j=i;j<Math.min(i+196608,a.length);j+=8192)text+=String.fromCharCode(...a.subarray(j,j+8192));
 await window.sendPart(btoa(text))
 }
 return {sizes,parts:frame.children.length,keys:kit.items.length,bytes:data.byteLength}
 }
};