import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';

// Identical cap positions, exposure and lens for both materials. The third
// frame reverses the key light, so the shoulder highlight must move.
export function studio(kit){
  const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
  renderer.setSize(864,354);
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFSoftShadowMap;
  const scene=new T.Scene();
  const pmrem=new T.PMREMGenerator(renderer);
  scene.environment=pmrem.fromScene(new RoomEnvironment(),.035).texture;
  scene.environmentIntensity=.39;
  scene.background=new T.Color(0x868b91);
  const key=new T.DirectionalLight(0xfffaf0,1.48);
  key.castShadow=true;
  Object.assign(key.shadow.camera,{left:-60,right:60,top:60,bottom:-60,near:1,far:300});
  key.shadow.mapSize.set(1024,1024);
  key.shadow.normalBias=.05;
  key.shadow.bias=-.00015;
  const fill=new T.DirectionalLight(0xe3efff,.36);
  fill.position.set(-30,55,75);
  scene.add(key,fill);
  const floor=new T.Mesh(new T.PlaneGeometry(500,500),new T.MeshStandardMaterial({color:0x8f959d}));
  floor.rotation.x=-Math.PI/2;
  floor.receiveShadow=true;
  scene.add(floor);
  const camera=new T.OrthographicCamera(-43,43,17.62,-17.62,.1,800);
  camera.position.set(20,107,93);
  camera.lookAt(0,4,0);
  const codes=kit.startsWith('EVO80')?['Escape','F1','KeyA','ArrowUp']:['Escape','KeyA','KeyF','ArrowUp'];
  return async (root,pass)=>{
    const stage=new T.Group();
    const zUp=kit.startsWith('EVO75-')||kit.startsWith('QK100');
    codes.forEach((code,i)=>{
      const source=root.children.find(o=>o.userData.code===code);
      if(!source) throw new Error(kit+' missing '+code);
      const cap=source.clone(true);
      cap.rotation.set(zUp?-Math.PI/2:0,0,0);
      cap.position.set((i-1.5)*19.05,0,0);
      cap.traverse(o=>{
        o.receiveShadow=o.castShadow=true;
        for(const texture of [o.material?.map,o.material?.normalMap,o.material?.roughnessMap])
          if(texture) texture.anisotropy=8;
      });
      stage.add(cap);
    });
    const bounds=new T.Box3().setFromObject(stage,true);
    floor.position.y=bounds.min.y-.05;
    scene.add(stage);
    key.position.set(pass==='reverse'?69:-69,92,-56);
    renderer.render(scene,camera);
    const image=await new Promise(resolve=>renderer.domElement.toBlob(resolve,'image/png'));
    await fetch('/'+pass+'.png',{method:'POST',body:image});
    scene.remove(stage);
  };
}
