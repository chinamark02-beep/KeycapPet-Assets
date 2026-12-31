import {RectAreaLightUniformsLib} from 'three/addons/lights/RectAreaLightUniformsLib.js';

export const KICK_EXPOSURE=.94;

// Broad neutral scrims illuminate the low-profile caps. Narrower strips on
// either side of a dark flag give the clear polycarbonate rim readable edges.
function makeEnvironment(T, renderer) {
  const room=new T.Scene(), geometry=new T.PlaneGeometry(1,1);
  room.background=new T.Color().setRGB(.13,.14,.14);
  const panels=[
    [[-4,7,-2],[8.4,5.1],3.5], [[6.0,3.5,-4],[6.2,.76],4.3],
    [[-5,.15,2],[2.5,3.8],1.15], [[.3,-6,1.4],[7.2,5.5],1.3],
    [[0,1.15,6.4],[8.8,.4],2.2], [[1.6,.05,7.3],[7.8,1.6],.038],
    [[5.55,-.4,1.3],[1.2,5.3],.022],
  ];
  for (const [position,size,radiance] of panels) {
    const m=new T.MeshBasicMaterial({color:new T.Color().setRGB(radiance,radiance,radiance),toneMapped:false});
    const card=new T.Mesh(geometry,m);
    card.position.fromArray(position);card.lookAt(0,0,0);card.scale.set(...size,1);room.add(card);
  }
  const pmrem=new T.PMREMGenerator(renderer);
  const env=pmrem.fromScene(room,.012,.1,40);
  pmrem.dispose();geometry.dispose();room.children.forEach(card=>card.material.dispose());
  return env;
}

export function createKickStudio(T,renderer,scene,size) {
  const env=makeEnvironment(T,renderer), reach=Math.max(size.x,size.z)*.61;
  scene.environment=env.texture;
  // This camera response preserves the hue of the yellow, blue and green
  // pigments as bright regions approach display white. Three supports
  // CustomToneMapping through the corresponding shader-chunk function.
  const original='vec3 CustomToneMapping( vec3 color ) { return color; }';
  T.ShaderChunk.tonemapping_pars_fragment=T.ShaderChunk.tonemapping_pars_fragment.replace(original,`
    vec3 CustomToneMapping(vec3 color) {
      color=max(color*toneMappingExposure-vec3(.021),vec3(0.0));
      float peak=max(color.r,max(color.g,color.b));
      if(peak<=.79)return color;
      float shoulder=1.-.21*exp(-((peak-.79)/.21));
      return color*(shoulder/peak);
    }`);
  renderer.toneMapping=T.CustomToneMapping;
  renderer.toneMappingExposure=KICK_EXPOSURE;
  const key=new T.DirectionalLight(0xffffff,1.8);
  key.castShadow=true;key.shadow.mapSize.set(2048,2048);
  Object.assign(key.shadow.camera,{left:-reach,right:reach,top:reach,bottom:-reach,near:12,far:870});
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.bias=-.00007;key.shadow.normalBias=.06;
  scene.add(key,key.target);
  RectAreaLightUniformsLib.init();
  const right=new T.RectAreaLight(0xfafcfe,1.7,245,48);
  right.position.set(112,95,-170);right.lookAt(0,0,-23);scene.add(right);
  const bounce=new T.RectAreaLight(0xffffff,1.76,590,150);
  bounce.position.set(-35,24,380);bounce.lookAt(0,0,0);scene.add(bounce);
  // A distant strip grazes the shallow dish and the long convex space bar.
  // Its distance keeps the two ends of the grey modifier row similarly lit.
  const strip=new T.RectAreaLight(0xffffff,5.2,650,68);
  strip.position.set(570,460,-295);strip.lookAt(-38,0,43);scene.add(strip);
  const endCard=new T.RectAreaLight(0xffffff,1.42,108,152);
  endCard.position.set(-275,39,5);endCard.lookAt(-104,0,3);scene.add(endCard);
  const bottom=new T.RectAreaLight(0xffffff,3.35,225,142);
  bottom.position.set(-66,-136,89);bottom.lookAt(0,0,0);scene.add(bottom);
  let active='';
  return function setLighting(id) {
    if(id===active)return false;
    active=id;
    const rear=id==='rear';
    scene.environmentRotation.y=rear?.46:id==='left'?-.13:.12;
    scene.environmentIntensity=rear?.84:.75;
    const pos=rear?[-185,185,-204]:[-185,326,-151];
    key.position.fromArray(pos);key.intensity=rear?1.25:1.80;
    bottom.visible=rear;renderer.shadowMap.needsUpdate=true;
    return true;
  };
}
