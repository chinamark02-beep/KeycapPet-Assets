import * as T from 'three'
// Orthographic height pass for the upper assembly. Use the actual holes and cap
// profiles to shade nearby recesses. Freeze the small-radius ambient term in the
// rest pose, leave the key light's shadow map dynamic during a keypress.
export function contact(renderer,scene,meshes,shadow){
 const target=new T.WebGLRenderTarget(3584,1144,{depthBuffer:true,minFilter:T.LinearFilter,magFilter:T.LinearFilter})
 const oc=new T.OrthographicCamera(-2,418,2,-132,.1,40)
 oc.position.set(0,0,20)
 const prepass=new T.ShaderMaterial({
  vertexShader:'varying float h;void main(){vec4 p=modelMatrix*vec4(position,1.);h=p.z;gl_Position=projectionMatrix*viewMatrix*p;}',
  fragmentShader:'varying float h;void main(){gl_FragColor=vec4(vec3((10.+h)/20.),1.);}'
 })
 scene.overrideMaterial=prepass
 const transparent=meshes.filter(q=>q.material.transparent)
 for(const o of transparent)o.visible=false
 shadow.visible=false
 renderer.setRenderTarget(target)
 renderer.clear()
 renderer.render(scene,oc)
 renderer.setRenderTarget(null)
 scene.overrideMaterial=null
 shadow.visible=true
 for(const o of transparent)o.visible=true
 prepass.dispose()
 let n=0
 const shaded=new Set()
 for(const obj of meshes){
  const mat=obj.material
  if(obj.name.startsWith('lower.')||!mat.isMeshStandardMaterial||mat.transparent||shaded.has(mat))continue
  shaded.add(mat)
  const before=mat.onBeforeCompile.bind(mat),key='AO-'+n++
  mat.customProgramCacheKey=()=>key
  mat.onBeforeCompile=s=>{
   before(s)
   s.uniforms.heights={value:target.texture}
   s.vertexShader='varying vec3 ambientPos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nambientPos=(modelMatrix*vec4(position,1.)).xyz;')
   s.fragmentShader=`varying vec3 ambientPos;
   uniform sampler2D heights;
   float obscurance(vec3 at,vec3 N){
    float exposure=0.;
    vec2 wheel=vec2(.924,.383);
    mat2 spiral=mat2(-.73737,.67549,-.67549,-.73737);
    for(int i=0;i<20;i++){
     float d=.23+.016*float(i*i);
     vec2 offset=d*wheel;
     wheel=spiral*wheel;
     float z=texture2D(heights,(at.xy+offset+vec2(2.,132.))/vec2(420.,134.)).r*20.-10.;
     vec3 ray=vec3(offset,z-at.z-.079);
     float cosA=dot(normalize(ray),N);
     exposure+=max(0.,cosA-.025)/(1.+.14*d);
    }
    return min(1.,exposure*.065);
   }
   `+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 ambientN=inverseTransformDirection(normal,viewMatrix);
    float occ=obscurance(ambientPos+ambientN*.10,ambientN);
    outgoingLight*=max(vec3(.12),1.0-occ*vec3(.855,.96,.96));
    #include <opaque_fragment>`)
  }
 }
}