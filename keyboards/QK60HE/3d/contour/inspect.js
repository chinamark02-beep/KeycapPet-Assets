import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {createPetLighting} from '../../../../../src/three/pet-light.js';
import {prepareKeys,finishKey} from '../../../../../src/three/pet.js';
import {buildQK60HE} from './assembly.js';

// The standalone viewer uses the same fitted parts as the installed pet.
async function inspect() {
  document.title='QK60 HE 超淡粉 · 同机位 A / B / C';
  document.documentElement.lang = 'zh-CN';
  const canvas = document.querySelector('canvas');
  const renderer = new T.WebGLRenderer({canvas, antialias:true, alpha:true});
  renderer.outputColorSpace = T.SRGBColorSpace;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = .83;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const scene = new T.Scene();
  scene.background = new T.Color('#403e40');
  const board = new T.Group();
  scene.add(board);
  const model = await buildQK60HE(T, board);
  const byCode = prepareKeys(model.keys);
  board.updateMatrixWorld(true);
  const bounds = new T.Box3().setFromObject(board);
  const size = bounds.getSize(new T.Vector3());
  const lights = (model.createLighting || createPetLighting)(T,renderer,scene,size);
  scene.children.find(light=>light.isDirectionalLight).shadow.mapSize.set(2048,2048);
  const floor = new T.Mesh(new T.PlaneGeometry(1400,1400),
    new T.ShadowMaterial({color:0x241d20,opacity:.16,depthWrite:false}));
  floor.rotation.x = -Math.PI/2;
  floor.position.y = bounds.min.y-.1;
  floor.receiveShadow = true;
  scene.add(floor);
  const camera = new T.PerspectiveCamera(30,1,.4,2200);
  const target = new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,samples:2});
  const composer = new EffectComposer(renderer,target);
  const colorPass = new RenderPass(scene,camera);
  const occlusion = new GTAOPass(scene,camera,1,1,undefined,
    {radius:4.2,thickness:2.7,samples:12},{radius:3,samples:8});
  occlusion.blendIntensity = .64;
  composer.addPass(colorPass);
  composer.addPass(occlusion);
  composer.addPass(new OutputPass());
  let lastWidth=0,lastHeight=0;
  function draw(view,width,height) {
    if(width!==lastWidth || height!==lastHeight) {
      composer.setSize(width,height);
      lastWidth=width;lastHeight=height;
    }
    const perspective = view.isPerspectiveCamera ? 1 : 0;
    if(occlusion.gtaoMaterial.defines.PERSPECTIVE_CAMERA!==perspective) {
      occlusion.gtaoMaterial.defines.PERSPECTIVE_CAMERA=perspective;
      occlusion.gtaoMaterial.needsUpdate=true;
    }
    colorPass.camera=view;
    occlusion.camera=view;
    floor.visible=view.position.y>floor.position.y+1;
    composer.render();
  }
  const controls = new OrbitControls(camera, canvas);
  controls.minDistance = 14;
  controls.maxDistance = 1150;
  controls.zoomSpeed = .8;
  const cap = model.keys.find(key=>key.code === 'KeyH').obj;
  const macro = 'H 键微距';
  const cameraPoses = {
    '整机': {target:[0,-4,0], direction:[.68,.57,.83], span:357, light:'typing'},
    '俯视': {target:[0,-2,0], direction:[0,1,.015], span:321, light:'top'},
    '正面': {target:[0,-5,12], direction:[.12,.31,1.25], span:358, light:'front'},
    '右侧': {target:[146,-3,0], direction:[1,.16,.025], span:141, light:'rightFront'},
    '后面': {target:[0,-7,-55], direction:[0,.06,-1], span:325, light:'backPanel'},
    '左侧': {target:[-146,-3,0], direction:[-1,.26,.025], span:139, light:'left'},
    '底盖': {target:[0,-18,0], direction:[.035,-1,-.15], span:342, light:'rear'},
    [macro]: {target:[cap.position.x,6,cap.position.z-3], direction:[.025,1,.52], span:60, light:'top'},
  };
  const shellViews = {
    '左前 · 梁端衔接': {target:[-141,1,53],direction:[-.2,.33,1],span:33,light:'front'},
    '右前 · 沉孔与收边': {target:[143,.25,54],direction:[.68,.74,1],span:24,light:'rightFront'},
    '侧面上下梁': {target:[-147,-5,-1],direction:[-1,.15,.07],span:132,light:'left'},
    '键区上梁与铭牌': {target:[-112,2,-53],direction:[-.17,.85,.62],span:93,light:'badge'},
    '键区下梁与前脸': {target:[-112,-3,54],direction:[-.29,.5,1],span:94,light:'front'},
    '后脸与 USB-C': {target:[-111,-11,-56],direction:[-.22,.19,-1],span:101,light:'backPanel'},
    '底盖镂空字': {target:[0,-22,-4],direction:[.12,-1,-.45],span:170,light:'rear'},
  };
  const cornerViews = {
    '左侧 · 斜撑与下梁': {target:[-146,-9,6], direction:[-1,.074,-.05],span:73,light:'left'},
    '右侧 · 下梁分层': {target:[146,-10,7],direction:[1,-.12,.33],span:78,light:'rightFront'},
    '底部 · 嵌件': {target:[-111,-20,-35],direction:[.08,-1,-.24],span:72,light:'rear'},
    '左前角 · Ctrl': {target:[-137,-4,51],direction:[-.88,.62,.91],span:69,light:'front'},
    '右前角 · Fn': {target:[137,-4,51],direction:[.84,.54,1],span:69,light:'rightFront'},
    '右前 · 分件线俯视': {target:[143,1,53],direction:[.02,1,.08],span:26,light:'top'},
    '右前 · 沿前梁看': {target:[141,1,53],direction:[.11,.20,1],span:35,light:'front'},
    '右前 · 侧梁转角': {target:[145,.5,52],direction:[1,.38,.20],span:29,light:'rightFront'},
    '右前 · 内缘斜面': {target:[143,1,54],direction:[.12,1,-.36],span:24,light:'front'},
    '右前 · 底边': {target:[142,-13,54],direction:[.6,-.41,1],span:26,light:'rear'},
    '左后角 · Esc': {target:[-137,-4,-47],direction:[-.94,.77,-.65],span:71,light:'badge'},
    '右后角 · 退格': {target:[137,-5,-47],direction:[.9,.69,-.83],span:71,light:'backPanel'},
  };
  const rearViews={
    '右后 · 上梁转折': {target:[142,2,-52],direction:[.52,.45,-1],span:29,light:'rightFront'},
    '铭牌 · 数字 3 端': {target:[-76,3,-53],direction:[.33,.52,-1],span:29,light:'backPanel'},
    '铭牌 · 端面收弧': {target:[-140,5,-51],direction:[-1,1.78,.48],span:26,light:'badge'},
    '铭牌 · 键区内侧': {target:[-136,4,-51],direction:[.44,1,.62],span:45,light:'left'},
    '右后 · 键区内侧': {target:[135,3,-51],direction:[-.44,1,.62],span:45,light:'rightFront'},
    '铭牌 · 侧向低视角': {target:[-140,2,-55],direction:[-1,.18,-.38],span:39,light:'left'},
    '右后 · 侧向低视角': {target:[140,2,-55],direction:[1,.18,-.38],span:39,light:'backPanel'},
    '下层板 · 后视': {target:[139,-17,-54],direction:[.24,-.18,-1],span:43,light:'backPanel'},
    '下层板 · 仰视': {target:[135,-20,-49],direction:[.28,-1,-.34],span:53,light:'rear'},
  };
  const detailPoses={...shellViews,...cornerViews,...rearViews};
  const grazingLights={typing:'grazeFront',front:'grazeFront',top:'grazeDeck',badge:'grazeDeck',left:'grazeSide',
    backPanel:'grazeBack',rightFront:'grazeBack',rear:'grazeBase'};

  const style = document.createElement('style');
  style.textContent = `
    body {background:#403e40;color:#f7f4f4;font:15px "Microsoft YaHei UI",sans-serif}
    #tools {position:fixed;top:14px;left:14px;right:14px;display:flex;gap:6px;align-items:center;flex-wrap:wrap;pointer-events:none}
    #tools[hidden]{display:none}
    button,select {pointer-events:auto;background:#28272b;color:#eee7e8;border:1px solid #797377;
      font:inherit;border-radius:6px;min-height:38px;padding:5px 13px;cursor:pointer}
    button[aria-pressed="true"] {background:#e9cdd1;border-color:#f1e0e2;color:#34272a}
    button:focus-visible,select:focus-visible {outline:3px solid #99d9d2;outline-offset:2px}
    #hint {position:fixed;bottom:10px;left:16px;margin:0;color:#ede6e6;font-size:12px;pointer-events:none}
    @media (max-width:550px){button,select{padding:3px 8px;min-height:32px} #tools{gap:4px;left:8px;top:8px}}
  `;
  document.head.append(style);
  const bar = document.createElement('nav');
  bar.id='tools'; bar.setAttribute('aria-label','观察机位');
  const hint = document.createElement('p'); hint.id='hint';
  hint.textContent='拖动旋转 · 滚轮缩放 · 右键平移 · 按键盘可查看行程';
  document.body.append(bar,hint);
  const buttons = new Map();
  let posed = '整机', removed = false, queued = false, grazing = false;
  function render() {
    if(queued) return;
    queued = true;
    requestAnimationFrame(()=>{queued=false; draw(camera,canvas.width,canvas.height);});
  }
  controls.addEventListener('change',render);
  const held = new Set();
  function press(code,down) {
    const key=byCode.get(code);
    if(!key || held.has(code)===down) return;
    if(down) held.add(code); else held.delete(code);
    key.depth=down?1:0;
    key.obj.position.copy(key.rest).addScaledVector(model.pressAxis,-model.travel*key.depth);
    finishKey(key,'color');
    renderer.shadowMap.needsUpdate=true;
    render();
  }
  addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.repeat) return;
    if(byCode.has(e.code) && e.target.tagName!=='SELECT' && !(e.target.tagName==='BUTTON' && ['Space','Enter'].includes(e.code))) {
      e.preventDefault();press(e.code,true);
    }
  });
  addEventListener('keyup',e=>press(e.code,false));
  addEventListener('blur',()=>{for(const code of held) press(code,false);});
  function setCap(hidden) {
    removed = hidden;
    for (const part of cap.children) if (!part.userData.switchMoving) part.visible=!hidden;
    reveal.textContent = hidden ? '装回 H 键帽' : '取下 H 键帽';
    reveal.setAttribute('aria-pressed',String(hidden));
    renderer.shadowMap.needsUpdate=true;
    render();
  }
  function pose(name) {
    if(name===macro&&isolated)hideOriginal(false);
    const p=cameraPoses[name]||detailPoses[name];
    posed=name;
    details.value=detailPoses[name]?name:'';
    for(const [key,button] of buttons) button.setAttribute('aria-pressed',String(name===key));
    const target=board.localToWorld(new T.Vector3(...p.target));
    const facing=new T.Vector3(...p.direction).normalize();
    if(detailPoses[name])facing.transformDirection(board.matrixWorld);
    const tan=Math.tan(T.MathUtils.degToRad(camera.fov/2));
    let distance=p.span / (2*tan*Math.min(camera.aspect,2.35));
    if(!detailPoses[name] && name!==macro && name!=='左侧' && name!=='右侧') {
      const right=new T.Vector3().crossVectors(camera.up,facing).normalize();
      const up=new T.Vector3().crossVectors(facing,right);
      const sx=tan*camera.aspect*.90, sy=tan*.76;
      let xMax=-Infinity,xMin=Infinity,yMax=-Infinity,yMin=Infinity;
      for(const x of [bounds.min.x,bounds.max.x]) for(const y of [bounds.min.y,bounds.max.y])
        for(const z of [bounds.min.z,bounds.max.z]) {
          const corner=new T.Vector3(x,y,z).sub(target);
          const depth=corner.dot(facing), across=corner.dot(right), high=corner.dot(up);
          xMax=Math.max(xMax,across+sx*depth); xMin=Math.min(xMin,across-sx*depth);
          yMax=Math.max(yMax,high+sy*depth); yMin=Math.min(yMin,high-sy*depth);
        }
      distance=Math.max((xMax-xMin)/(2*sx),(yMax-yMin)/(2*sy));
      target.addScaledVector(right,(xMax+xMin)/2).addScaledVector(up,(yMax+yMin)/2);
    }
    camera.position.copy(target).addScaledVector(facing,distance);
    controls.target.copy(target);
    if(name!==macro && removed) setCap(false);
    lights(grazing?grazingLights[p.light]:p.light);
    controls.update();
    render();
  }
  for(const name of Object.keys(cameraPoses)) {
    const button=document.createElement('button'); button.textContent=name;
    button.onclick=()=>pose(name);
    bar.append(button); buttons.set(name,button);
  }
  const details=document.createElement('select');
  details.setAttribute('aria-label','外壳特写');
  details.add(new Option('外壳特写',''));
  for(const [title,views] of [['四角收边',cornerViews],['后角细节',rearViews],['横梁与底盖',shellViews]]) {
    const group=document.createElement('optgroup');
    group.label=title;
    for(const name of Object.keys(views))group.append(new Option(name,name));
    details.append(group);
  }
  details.onchange=()=>pose(details.value||'整机');
  bar.append(details);
  const rake=document.createElement('button');
  rake.textContent='侧光检查';
  rake.setAttribute('aria-pressed','false');
  rake.onclick=()=>{
    grazing=!grazing;
    rake.setAttribute('aria-pressed',String(grazing));
    const p=cameraPoses[posed]||detailPoses[posed];
    lights(grazing?grazingLights[p.light]:p.light);
    render();
  };
  bar.append(rake);
  const reveal=document.createElement('button');
  reveal.onclick=()=>{if(isolated)hideOriginal(false);if(posed!==macro) pose(macro); setCap(!removed);};
  bar.append(reveal); setCap(false);
  const isolate=document.createElement('button');
  const visibility=new Map();
  let isolated=false;
  function hideOriginal(flag) {
    if(flag) {
      if(removed)setCap(false);
      for(const obj of board.children) {
        visibility.set(obj,obj.visible);
        obj.visible=!!obj.userData.cad;
      }
    }else{
      for(const [obj,value] of visibility)obj.visible=value;
      visibility.clear();
    }
    isolated=flag;
    isolate.textContent=flag?'恢复装配':'仅看 CAD 件';
    isolate.setAttribute('aria-pressed',String(flag));
    renderer.shadowMap.needsUpdate=true;
    render();
  }
  isolate.textContent='仅看 CAD 件';
  isolate.setAttribute('aria-pressed','false');
  isolate.onclick=()=>hideOriginal(!isolated);
  const versions=document.createElement('div');
  versions.style.cssText='display:flex;gap:3px;margin-left:5px';
  versions.setAttribute('role','group');
  versions.setAttribute('aria-label','模型版本');
  for(const [v,title] of [['A','A 原版'],['B','B 实体版'],['C','C 线稿重建']]) {
    const button=document.createElement('button');
    button.textContent=title;
    button.dataset.version=v;
    button.setAttribute('aria-pressed',String(model.version===v));
    button.onclick=()=>{
      if(isolated)hideOriginal(false);
      isolate.hidden=v==='A';
      model.setVersion(v);
      for(const b of versions.children)b.setAttribute('aria-pressed',String(b===button));
      renderer.shadowMap.needsUpdate=true;
      render();
    };
    versions.append(button);
  }
  bar.append(versions,isolate);
  function resize() {
    const previousAspect=camera.aspect;
    camera.aspect=innerWidth/innerHeight;
    camera.updateProjectionMatrix();
    if(lastWidth && previousAspect!==camera.aspect) {
      const ratio=Math.min(previousAspect,2.35)/Math.min(camera.aspect,2.35);
      camera.position.sub(controls.target).multiplyScalar(ratio).add(controls.target);
      controls.update();
    }
    renderer.setPixelRatio(Math.min(2,devicePixelRatio));
    renderer.setSize(innerWidth,innerHeight,false);
    render();
  }
  addEventListener('resize',resize);
  resize(); pose('整机');
  if(typeof __INSPECT__!=='undefined' && __INSPECT__)
    window.qkDetail={THREE:T,scene,board,model,camera,renderer,controls,lights,pose,setCap,draw};
}

inspect().catch(error=>{
  document.getElementById('error').textContent='三维预览加载失败。请使用支持 WebGL 2 的浏览器打开。';
  console.error(error);
});
