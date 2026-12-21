// ExtrudeGeometry duplicates the vertices at every triangle. Keep its flat
// front/back lands while averaging adjacent normals on a rounded cutter path.
// In particular this removes polygonal highlights on the bore and badge bevels.
export function smoothFillets(geometry) {
  const position=geometry.attributes.position, normal=geometry.attributes.normal;
  const groups=new Map();
  for(let i=0;i<position.count;i++){
    const id=Math.round(position.getX(i)*1000)+','+Math.round(position.getY(i)*1000)+','+Math.round(position.getZ(i)*1000);
    let faces=groups.get(id);
    if(!faces){faces=[];groups.set(id,faces);}
    const x=normal.getX(i),y=normal.getY(i),z=normal.getZ(i);
    let face=faces.find(f=>Math.abs(f.x-x)+Math.abs(f.y-y)+Math.abs(f.z-z)<.0008);
    if(!face){face={x,y,z,vertices:[]};faces.push(face);}
    face.vertices.push(i);
  }
  for(const faces of groups.values()){
    if(faces.length<2)continue;
    for(const f of faces){
      if(Math.abs(f.z)>.9999)continue;
      let x=0,y=0,z=0;
      for(const other of faces){
        if(f.x*other.x+f.y*other.y+f.z*other.z<.89)continue;
        x+=other.x;y+=other.y;z+=other.z;
      }
      const length=Math.hypot(x,y,z);
      if(length)for(const i of f.vertices)normal.setXYZ(i,x/length,y/length,z/length);
    }
  }
}

// The studio environment is captured at the centre of the board. Intersect
// each reflected ray with a finite room so a long metal surface can reflect
// different parts of a softbox at each end, even in an orthographic view.
export function fitStudioReflections(T, assembly) {
  const materials=new Set();
  assembly.traverse(object=>{
    if(object.isMesh)for(const m of [].concat(object.material))if(m.metalness>=.19)materials.add(m);
  });
  const reflection=T.ShaderChunk.envmap_physical_pars_fragment.replace(
    'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );',
    `reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
     vec3 sides = mix(vec3(-265.,-145.,-210.),vec3(265.,220.,210.),step(vec3(0.),reflectVec));
     vec3 t = abs(sides - frameWorld) / max(abs(reflectVec),vec3(.0001));
     reflectVec = normalize(frameWorld + min(t.x,min(t.y,t.z)) * reflectVec);`);
  for(const m of materials){
    const prepare=m.onBeforeCompile, originalKey=m.customProgramCacheKey();
    const blasted=m.name==='Bead-blasted badge';
    const textured=m.roughness>=.36 && m.roughness<=.7;
    m.onBeforeCompile=function(shader,renderer){
      prepare.call(this,shader,renderer);
      shader.vertexShader='varying vec3 frameWorld;\n'+shader.vertexShader.replace(
        '#include <project_vertex>', '#include <project_vertex>\nframeWorld = (modelMatrix * vec4(transformed,1.)).xyz;');
      shader.fragmentShader='varying vec3 frameWorld;\n'+shader.fragmentShader.replace(
        '#include <envmap_physical_pars_fragment>',reflection);
      if(blasted){
        // The satin insert has finer, more reflective grains than the coating.
        // Filter in millimetres to keep the relief stationary during orbit.
        shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',
          `#include <normal_fragment_maps>
           float coverage=1.-smoothstep(.038,.16,length(fwidth(frameWorld)));
           if(coverage>0.) {
             vec3 p=frameWorld*24.;
             vec3 cell=floor(p-dot(p,vec3(.666667)));
             vec3 grain=fract(cell*vec3(.1031,.1030,.0973));
             grain+=dot(grain,grain.yxz+33.33);
             grain=fract((grain.xxy+grain.yxx)*grain.zyx)-.5;
             normal=normalize(normal+grain*.24*coverage);
             roughnessFactor+=grain.z*.18*coverage;
             diffuseColor.rgb*=1.+grain.y*.36*coverage;
           }`);
      }else if(textured){
        // Coherent grains perturb the specular normal only while the camera
        // can resolve them. A long front panel and its separately milled lip
        // therefore retain the same grain scale when seen side by side.
        shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',
          `#include <normal_fragment_maps>
           float resolution = 1. - smoothstep(.026,.125,length(fwidth(frameWorld)));
           if(resolution > 0.001) {
             vec3 p=frameWorld*9., corner=floor(p), t=fract(p);
             t=t*t*(3.-2.*t);
             vec4 h=dot(corner,vec3(1.,113.,241.))+vec4(0.,113.,241.,354.);
             vec4 band=mix(fract(sin(h)*4375.31),fract(sin(h+1.)*4375.31),t.x);
             float height=mix(mix(band.x,band.y,t.y),mix(band.z,band.w,t.y),t.z);
             vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);
             vec3 a=cross(dy,normal),b=cross(normal,dx);
             float area=dot(dx,a);
             vec3 gradient=dFdx(height)*a+dFdy(height)*b;
             normal=normalize(normal-.0042*resolution*gradient/max(abs(area),1e-9)*sign(area));
             roughnessFactor=clamp(roughnessFactor+(height-.5)*.14*resolution,.15,1.);
           }`);
      }
    };
    const finish=blasted?'blasted':textured?'satin':'polished';
    m.customProgramCacheKey=()=>originalKey+'-'+finish+'-studio';
  }
}

// Two diffusion strips below the board with a dark flag between them. The
// mirror exposed by the stencil sees the flag or a strip as the board turns.
export function createFrameStudio(T, renderer) {
  const scene=new T.Scene();
  scene.background=new T.Color().setRGB(.075,.063,.067);
  const geometry=new T.PlaneGeometry();
  const panels=[
    [[-7,8,2],10.5,7.8,3.4,0xfff4ed],[[3,3,-9],12,2.1,4.1,0xf5f6ff],
    [[8,1,4],3.8,8,2.5,0xfff5ee],[[-7,0,-3],2.4,6,1.8,0xffe9e1],
    [[-5,-7,1.9],4,11,3.6,0xfff2e9],[[6,-6,-4],4.8,9,2.7,0xfbfbff],
    [[1,-3,8],8,2.7,1.8,0xffe2d7]
  ];
  for(const [position,w,h,power,color] of panels){
    const lamp=new T.Mesh(geometry,new T.MeshBasicMaterial({
      color:new T.Color(color).multiplyScalar(power),toneMapped:false
    }));
    lamp.position.set(...position); lamp.lookAt(0,0,0);lamp.scale.set(w,h,1);
    scene.add(lamp);
  }
  const pmrem=new T.PMREMGenerator(renderer), result=pmrem.fromScene(scene,.04);
  pmrem.dispose(); geometry.dispose(); scene.children.forEach(panel=>panel.material.dispose());
  return result;
}
