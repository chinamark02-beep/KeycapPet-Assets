// QK100 Mk2, Radiant Silver. CAD units are mm. Only the neutral aluminium
// assembly and its darker weight receive the close reflection environment.
const alloy = {
  shell:  {metalness:.92, roughness:.358, gain:1.0},
  weight: {metalness:.89, roughness:.37,  gain:.57}
}

// Soft wall panels at finite distance so a long flat rail sees different
// parts of the studio at each end. Directions are in the CAD coordinate
// system. Project the reflected ray onto a sphere around the whole product.
const studio = `
varying vec3 alloyPt;
uniform float silverGain;
float lobe(float q, float width) {
  return exp(-.5*q*q/(width*width));
}
vec3 roomLight(vec3 ray, float rough){
  vec3 p=(alloyPt-vec3(207.525,-65.405,-7.))/325.;
  float b=dot(p,ray);
  vec3 d=p+ray*(sqrt(max(.001, b*b+1.-dot(p,p)))-b);
  float blur=rough*rough;
  float overhead=smoothstep(-.32,.42,d.z+.50*d.y);
  float scrim=smoothstep(-.25,.40,d.y+.08*d.x)*smoothstep(.04,.52,d.z);
  float key=lobe(d.x-.35*d.z+.16*d.y, .27+blur);
  float rim=lobe(d.z-.23-.19*d.x, .061+blur);
  float endWall=smoothstep(.58,.96,abs(d.x));
  float side=endWall*lobe(d.y+.08,.43+blur);
  float window=lobe(d.x+.13*d.z+.47, .027+blur*.45);
  float flag=lobe(d.x-.37*d.z-.24,.26+blur);
  float lower=smoothstep(-.05,.65,-d.z);
  float floorLight=lower*(.064+.83*window+.085*key+.15*side);
  // Broad silk behind the display and a raking highlight at each end.
  float softEnd=lobe(abs(d.x)-.46,.11+blur)*lobe(d.z-.86,.12+blur);
  float horizon=lobe(d.x+.12,.23+blur)*lobe(d.y-.82,.19+blur)*lobe(d.z+.42,.25+blur);
  float corner=lobe(abs(d.x)-.91,.058+blur*.36)*lobe(d.y+.20,.21+blur);
  float bar=lobe(d.x-.22*d.y-.53,.025+blur*.36)*lobe(d.z+.58,.17+blur);
  float intensity=.018+overhead*.127+scrim*(.355+.345*key)+rim*.32+.155*softEnd+.28*horizon
                 +.56*side+floorLight+.87*corner+.42*bar;
  intensity*=1.-.60*flag*(1.-scrim);
  return intensity*mix(vec3(.992,.99,1.),vec3(.985,.995,1.018),overhead);
}
// Height field from the actual keyset, sampled at rest as in the contact shadow pass.
// Only attenuate specular rays that re-enter the keys above the deck.
#if defined(MK2_HEIGHT_FIELD)
float screenByKeys(vec3 R, vec3 n) {
  if(n.z<.98 || alloyPt.z<-.12 || R.z<=.0) return 1.;
  vec2 across=vec2(-R.y,R.x);
  float blocked=0.;
  for(int i=1;i<=6;i++){
    float t=float(i)*1.25;
    vec3 at=alloyPt+t*R;
    float obscured=0.;
    for(int j=-1;j<=1;j++){
      vec2 p=at.xy+float(j)*across*(.45+.17*t);
      float h=texture2D(heights,(p+vec2(2.,132.))/vec2(420.,134.)).r*20.-10.;
      obscured+=smoothstep(.1,2.2,h-at.z)*(j==0 ? .50 : .25);
    }
    blocked=max(blocked,(1.-t*.065)*obscured);
  }
  return 1.-.68*blocked;
}
#endif
// Band-limit the bead-blasted finish in object space. Subpixel features
// average out on the desktop while near shots retain a fine matte grain.
float blast(vec3 p) {
  vec3 q=fract(floor(p)*vec3(.1031,.1030,.0973));
  q+=dot(q,q.yxz+33.33);
  return fract((q.x+q.y)*q.z)-.5;
}
`
export function silverFinish(o){
 const type=o.name==='lower.weight'?'weight':
   ['frame','lower.base','lower.hatch'].includes(o.name)?'shell':null
 if(!type)return false
 const f=alloy[type], m=o.material
 m.metalness=f.metalness
 m.roughness=f.roughness
 m.name='Radiant Silver / '+type
 m.customProgramCacheKey=()=> 'qk100-silver-'+type
 m.onBeforeCompile=s=>{
  s.uniforms.silverGain={value:f.gain}
  s.vertexShader='varying vec3 alloyPt;\n'+s.vertexShader.replace('#include <begin_vertex>',`
    #include <begin_vertex>
    alloyPt=(modelMatrix*vec4(position,1.)).xyz;
  `)
  s.fragmentShader=studio+s.fragmentShader.replace('#include <lights_fragment_maps>',`
    #include <lights_fragment_maps>
    vec3 silverRay=inverseTransformDirection(reflect(-geometryViewDir,geometryNormal),viewMatrix);
    radiance=.40*radiance+silverGain*roomLight(silverRay, material.roughness);
  `).replace('#include <opaque_fragment>',`
    #if defined(MK2_HEIGHT_FIELD)
      vec3 Nw=inverseTransformDirection(geometryNormal,viewMatrix);
      outgoingLight-=reflectedLight.indirectSpecular*(1.-screenByKeys(silverRay,Nw));
    #endif
    float fp=max(length(dFdx(alloyPt)),length(dFdy(alloyPt)));
    float fine=blast(alloyPt*13.7)*(1.-smoothstep(.08,.29,fp));
    float coarse=blast(alloyPt*5.9)*(1.-smoothstep(.16,.52,fp));
    outgoingLight*=1.+.085*fine+.026*coarse;
    float hi=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b));
    if(hi>.45)outgoingLight*=(.45+.526*(1.-exp(-max(0.,hi-.45)/.74)))/hi;
    outgoingLight*=1.+.082*fine+.033*coarse;
    #include <opaque_fragment>
  `)
 }
 return true
}
