// Build a height field from the actual crowns. The field attenuates indirect
// light within the switch wells and on the shaded sides of neighbouring caps.
// All coordinates are in millimetres in the assembly's unpitched frame.
export function prepareKickContacts(T, renderer, assembly, byCode) {
  assembly.updateMatrixWorld(true);
  const toBoard = assembly.matrixWorld.clone().invert();
  const width = 344, depth = 152;
  const field = new T.WebGLRenderTarget(1032,456,{
    minFilter:T.NearestFilter,magFilter:T.NearestFilter,depthBuffer:true,
  });
  const heightScene = new T.Scene();
  const camera = new T.OrthographicCamera(-width/2,width/2,depth/2,-depth/2,1,100);
  camera.position.y=40; camera.up.set(0,0,-1); camera.lookAt(0,0,0);
  const owners = new Map(), markers = [];
  let id=0;
  for (const {obj} of byCode.values()) {
    id++;
    const marker = new T.ShaderMaterial({
      uniforms:{owner:{value:id/255}},
      vertexShader:`varying float level;
        void main() { vec4 p=modelMatrix*vec4(position,1.); level=p.y;
          gl_Position=projectionMatrix*viewMatrix*p; }`,
      fragmentShader:`varying float level; uniform float owner;
        void main() { gl_FragColor=vec4(clamp((level+12.)/32.,0.,1.),owner,0.,1.); }`,
    });
    markers.push(marker);
    obj.traverse(mesh=>{
      if (!mesh.isMesh) return;
      for (const m of [].concat(mesh.material)) owners.set(m,id);
      const mask=new T.Mesh(mesh.geometry,marker);
      mask.matrixAutoUpdate=false;
      mask.matrix.multiplyMatrices(toBoard,mesh.matrixWorld);
      heightScene.add(mask);
    });
  }
  const target=renderer.getRenderTarget();
  const clear=renderer.getClearColor(new T.Color()), alpha=renderer.getClearAlpha();
  try {
    renderer.setRenderTarget(field);
    renderer.setClearColor(0,0);
    renderer.clear();
    renderer.render(heightScene,camera);
  } finally {
    renderer.setRenderTarget(target);
    renderer.setClearColor(clear,alpha);
    markers.forEach(m=>m.dispose());
  }

  const directions=Array.from({length:8},(_,i)=>{
    const angle=Math.PI*(i+.35)/4;
    return `blocked += kcBlocked(kcPosition, n, vec2(${Math.cos(angle).toFixed(6)},${Math.sin(angle).toFixed(6)}));`;
  }).join('\n');
  const helpers=`
    varying vec3 kcPosition;
    uniform sampler2D kcHeights;
    uniform mat4 kcToBoard;
    uniform float kcOwner;
    float kcSlope(vec3 p, vec2 dir, float dist) {
      vec2 xz=p.xz+dir*dist;
      vec2 m=texture2D(kcHeights,vec2(.5+xz.x/${width}.,.5-xz.y/${depth}.)).rg;
      if(m.g<.001 || abs(m.g-kcOwner)<.001) return 0.;
      return max(0.,(m.r*32.-12.-p.y-.22)/dist);
    }
    float kcBlocked(vec3 p, vec3 n, vec2 d) {
      float h=max(kcSlope(p,d,1.9),max(kcSlope(p,d,4.5),kcSlope(p,d,10.)));
      float inv=1./(1.+h*h);
      return max(0.,n.y)*h*h*inv + max(0.,dot(n.xz,d))*(atan(h)+h*inv);
    }
    float kcVisibility(vec3 n) {
      float nearDeck=smoothstep(-8.,-4.,kcPosition.y);
      if(nearDeck==0. || kcPosition.y>7. || n.y<-.35) return 1.;
      float blocked=0.;
      ${directions}
      return 1.-nearDeck*min(.80,blocked*.177);
    }
  `;
  const done=new Set();
  assembly.traverse(mesh=>{
    if(!mesh.isMesh)return;
    for(const m of [].concat(mesh.material)){
      if(done.has(m)||!m.isMeshStandardMaterial||m.transparent||m.transmission>0)continue;
      done.add(m);
      const prior=m.onBeforeCompile;
      const priorKey=m.customProgramCacheKey();
      m.onBeforeCompile=function(shader,r){
        prior.call(this,shader,r);
        Object.assign(shader.uniforms,{kcHeights:{value:field.texture},kcToBoard:{value:toBoard},
          kcOwner:{value:(owners.get(m)||0)/255}});
        shader.vertexShader='uniform mat4 kcToBoard; varying vec3 kcPosition;\n'+shader.vertexShader.replace(
          '#include <project_vertex>','#include <project_vertex>\nkcPosition=(kcToBoard*modelMatrix*vec4(transformed,1.)).xyz;');
        shader.fragmentShader=helpers+shader.fragmentShader.replace('#include <aomap_fragment>',`
          #include <aomap_fragment>
          vec3 kcN=mat3(kcToBoard)*inverseTransformDirection(normal,viewMatrix);
          float kcV=kcVisibility(kcN);
          reflectedLight.indirectDiffuse*=kcV;
          reflectedLight.indirectSpecular*=mix(1.,kcV,.36);
        `);
      };
      m.customProgramCacheKey=()=>priorKey+'-kick-wells-v1';
      m.needsUpdate=true;
    }
  });
}
