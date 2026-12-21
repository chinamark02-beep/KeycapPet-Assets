import profile from './front-profile.json';
// Contact shadow on the opposing faces of the existing 0.098 mm fillets.
// Integrate the narrow occlusion across the pixel footprint at distant views.
export function shadeFront(parts){
 const [seam,z1,bend,z2]=profile.junctionAndBend;
 for(const m of parts){
  if(!/crown end wing|rolled apron shoulder|front clevis with triangular|Stepped end wing|Rounded front apron shoulder/.test(m.name))continue;
  const parent=m.material;
  const mat=parent.clone();m.material=mat;
  mat.customProgramCacheKey=()=>parent.customProgramCacheKey()+'-edge-occlusion-c';
  mat.onBeforeCompile=(shader,r)=>{
   parent.onBeforeCompile.call(mat,shader,r);
   shader.vertexShader='varying vec3 edgeSample;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nedgeSample=position;');
   shader.fragmentShader='varying vec3 edgeSample;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 pt=vec3(abs(edgeSample.x),edgeSample.yz);
    vec2 a=vec2(${bend},${z2}), b=vec2(${seam},${z1}), ab=b-a;
    vec2 pr=pt.xz-a;
    float curve=length(pr-ab*clamp(dot(pr,ab)/dot(ab,ab),0.,1.));
    float gap=min(curve,length(vec2(max(0.,pr.x),pr.y)));
    float vgap=abs(pt.x-b.x);
    float px=max(.016,max(fwidth(pt.x),fwidth(pt.z)));
    float ramp=smoothstep(119.2,125.66,pt.x)*smoothstep(2.31,2.45,pt.y);
    float border=smoothstep(49.70,50.14,pt.z);
    float shadow=max(ramp*exp(-pow(gap/(.123+.30*px),2.)),border*exp(-pow(vgap/(.094+.33*px),2.)));
    outgoingLight*=mix(vec3(1.),vec3(.51,.405,.38),shadow*.90/(1.+2.5*px));
    #include <opaque_fragment>`);
  }
 }
}