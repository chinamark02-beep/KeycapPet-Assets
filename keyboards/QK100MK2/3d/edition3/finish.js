import * as T from 'three'
// Rectangular studio sources in an HDR radiance field. Orthographic views change
// specular response while the case, marking paths and lamp layout stay fixed.
export function lightTent(renderer,scene){
 const w=768,h=384,data=new Float32Array(w*h*4)
 const flags=[
  [-.87,.18, .65,.56,.32,4.2],
  [ .53,.86, .43,.29,.86,3.5],
  [ .80,-.45,.21,.70,.095,6.1],
  [-.41,.08,1,.115,.82,4.1],
  [ .50,.25,1,.16,.79,2.3],
  [ .48,-.27,-1,.47,.14,6.5],
  [-.53,.21,-1,.21,.68,5.5],
  [-.08,-1,-.43,.62,.25,1.85]
 ].map(([x,y,z,a,b,energy])=>{
  const n=new T.Vector3(x,y,z).normalize()
  const t=n.clone().cross(new T.Vector3(.18,1,.12)).normalize()
  return {n,t,u:n.clone().cross(t),a,b,energy}
 })
 let v=new T.Vector3()
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const lon=((i+.5)/w-.5)*2*Math.PI,lat=((j+.5)/h-.5)*Math.PI
  v.set(Math.cos(lat)*Math.cos(lon),Math.sin(lat),Math.cos(lat)*Math.sin(lon))
  let light=.15+.27*(v.z+1)*.5
  for(const {n,t,u,a,b,energy} of flags){
   const s=n.dot(v)
   if(s<=0)continue
   const p=Math.max(Math.abs(t.dot(v))/(a*s),Math.abs(u.dot(v))/(b*s))
   light+=energy*(1-T.MathUtils.smoothstep(p,.81,1.05))
  }
  const k=4*(i+j*w)
  data[k]=light;data[k+1]=light*.985;data[k+2]=light*(.985+.052*v.x);data[k+3]=1
 }
 const hdr=new T.DataTexture(data,w,h,T.RGBAFormat,T.FloatType)
 hdr.mapping=T.EquirectangularReflectionMapping;hdr.needsUpdate=true
 const pmrem=new T.PMREMGenerator(renderer)
 scene.environment=pmrem.fromEquirectangular(hdr).texture
 pmrem.dispose();hdr.dispose()
 scene.environmentIntensity=.24
}
const colors={
 pink:[0xf8ebec,.31,.44],shade:[0x29151a,.08,.75],rose:[0xf7c7c2,.64,.316],
 trim:[0xb07e7d,.61,.31],silk:[0xffdfd7,.62,.316],polished:[0xc38a82,.78,.222],
 rimmed:[0xffe1d9,.73,.225],mirror:[0xe8d9d6,.938,.127],satin:[0xf6dedc,.46,.42],
 gasket:[0x674f52,.34,.52],dark:[0x392734,.28,.48],smoke:[0x27222a,.23,.20],
 touch:[0x504e52,.23,.52],black:[0x100d16,.09,.78],foil:[0xd4caca,.72,.33],
 chrome:[0xf2f2f4,.93,.17],rubber:[0x9c9394,.02,.83]
}
function metal(name,color,metalness,roughness){
 const m=new T.MeshStandardMaterial({color,metalness,roughness})
 m.name=name
 if(name==='foil'){
  const size=128,data=new Uint8Array(size*size)
  for(let i=0;i<size;i++)for(let j=0;j<size;j++){
   const f=Math.abs(Math.sin((i+j)*Math.PI/64)*Math.sin((j-i)*Math.PI/64))
   data[i+j*size]=Math.round(232*f)
  }
  const b=new T.DataTexture(data,size,size,T.RedFormat);b.needsUpdate=true
  b.wrapS=b.wrapT=T.RepeatWrapping;b.generateMipmaps=true;b.minFilter=T.LinearMipmapLinearFilter;b.magFilter=T.LinearFilter
  m.bumpMap=b;m.bumpScale=.45
 }
 // Grain is evaluated in object space so it stays on the same piece during orbit.
 if(metalness>=.29||name==='rubber'){
  m.customProgramCacheKey=()=>name+'-02'
  m.onBeforeCompile=s=>{
   s.vertexShader='varying vec3 mm;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nmm=position;')
   s.fragmentShader='varying vec3 mm;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
     vec3 cell = floor(mm * 14.0);
     vec3 v3=fract(cell * vec3(.1031,.1030,.0973));
     v3+=dot(v3,v3.yzx+33.33);
     float d=length(fwidth(mm));
     float grain=(fract((v3.x+v3.y)*v3.z)-.5)*(1.0-smoothstep(.06,.32,d));
     vec3 Nw=inverseTransformDirection(normal,viewMatrix);
     // Keep the highlight colour of the satin metal, including at the softbox centre.
     vec3 spec=reflectedLight.directSpecular;
     float energy=max(spec.r,max(spec.g,spec.b));
     outgoingLight-=spec*(1.-.36/(.58+energy*1.65));
     float h=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b));
     if (h>.81) outgoingLight*=(.81+.18*(1.-exp(-5.3*(h-.81))))/h;
     vec3 rw=inverseTransformDirection(reflect(-geometryViewDir,normal),viewMatrix);
     vec3 rear=vec3(0.,-.12186934,-.99254615);
     float along=dot(mm-vec3(0.,0.,-29.811),vec3(0.,-.99254615,.12186934));
     float dep=dot(mm-vec3(0.,0.,-29.811),rear);
     // Light cards close to the case have parallax across the wide lettering.
     if(dot(Nw,rear)>.1){
       float q=dot(rw,rear);
       float axis=along+rw.y*min(-10.,-33./max(q,.12));
       float broad=1.-smoothstep(56.,106.,axis);
       float card=1.-smoothstep(66.,88.,axis);
       float gap=smoothstep(-.12,.015,dep);
       ${name==='chrome'?`
          vec3 silver=vec3(.026+.96*card);
          outgoingLight=mix(outgoingLight,silver,.90*smoothstep(.86,.993,dot(Nw,rear)));
       `:name==='foil'?`
          outgoingLight=outgoingLight*(1.06+.56*card)+vec3(.025+.055*broad);
       `:name==='rose'?`
          outgoingLight*=vec3(.75,.71,.71)+vec3(.57,.64,.64)*broad;
          outgoingLight+=vec3(.22,.245,.26)*broad;
          if (dep> -1.15) outgoingLight*=mix(.51,1.,gap);
       `:''}
     }
     ${name==='rose'?`
       if(mm.x>312.5 && mm.x<332. && mm.y < -74. && mm.y > -103.3 && mm.z<-.262 && mm.z>-1.3) outgoingLight*=.93;
       if(mm.x>369.4 && mm.y> -13.9 && mm.z<-.18 && mm.z>-.7) outgoingLight*=.54;
     `:''}
     ${name==='silk'||name==='polished'||name==='rose'||name==='satin'?`
       if(mm.z > -2. && Nw.z>.20){
         float xx = mm.x < 50.0 ? mm.x-36. : (mm.x > 334.?mm.x-358.:mm.x-322.);
         float xxNorm= mm.x>334.?0.048:.084;
         float card2 = smoothstep(.08,.84,(xx*xxNorm-rw.x*.88)*.5+.32);
         float edge2 = 1.-smoothstep(.12,.95,abs(xx*xxNorm-rw.x*1.31));
         outgoingLight *= .84 + .285*card2;
         float nd=mm.x>334.?1.:1.45;
         float band=1.-smoothstep(.04,.72,abs(xx*xxNorm-rw.x*1.03-.79));
         outgoingLight+=vec3(1.,.99,.97)*band*band*.365*nd;
         outgoingLight += (card2*.070+edge2*.036)*vec3(1.,.94,.88);
       }`:''}
     ${name==='pink'?`
        if(Nw.y<-.72 && mm.y < -128.)outgoingLight*=vec3(.80,.72,.70);
        if (mm.z>-.25&&Nw.z>.3){
          outgoingLight*=mix(vec3(.804,.89,.89),vec3(1.1,1.107,1.105),smoothstep(0.,130.,-mm.y));
          float card3=1.-smoothstep(.05,.73,abs((mm.x-200.)/218.+.15*rw.x));
          outgoingLight += (.044+card3*.047)*vec3(.93,1.,1.);
        }
     `:''}
     ${name==='silk'?`
        if (mm.z>.1&&Nw.z>.5)outgoingLight+=vec3(.30,.28,.26);
     `:''}
     ${name==='mirror'?`
       outgoingLight=outgoingLight*.55+vec3(.58,.51,.48)*(1.-smoothstep(323.,337.,mm.x+rw.x*31.0));
     `:''}
     ${name==='rose'?`
       if(mm.x<46. && mm.z> -2. && Nw.z>.3)outgoingLight *= .438 + .322*smoothstep(30.,44.,mm.x-rw.x*9.);
       if(mm.x>334. && mm.z> -1. && mm.y> -24. && Nw.z>.2)outgoingLight += vec3(.33,.51,.58)*(.42+.58*smoothstep(.15,.56,Nw.z));
     `:''}
     outgoingLight *= 1.0+grain*.118;
     outgoingLight=min(outgoingLight,vec3(.82))+vec3(.18)*(1.-exp(-max(outgoingLight-vec3(.82),vec3(0.))/.18));
     #include <opaque_fragment>`)
  }
 }
 return m
}
function pane(dark){
 // Separate top skin. A reflected highlight and tint are drawn over, never baked
 // into the animated LCD / physical points. A transparent pane must not cast an opaque shadow.
 const m=new T.MeshPhysicalMaterial({color:dark?0x3a3541:0xf9eff5,roughness:.125,metalness:.04,
  envMapIntensity:1.25,clearcoat:.8,clearcoatRoughness:.077,transparent:true,depthWrite:false,
  opacity:dark?.093:.067,specularIntensity:dark?.47:1})
 m.customProgramCacheKey=()=>dark?'smoked':'lcd'
 m.userData.dots={value:new Float32Array(25)}
 m.userData.hot={value:0}
 m.onBeforeCompile=s=>{
  s.uniforms.mask25=m.userData.dots
  s.uniforms.hot=m.userData.hot
  s.uniforms.coverStrength={value:dark?.17:1}
  s.vertexShader='varying vec3 lens;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlens=position;')
  s.fragmentShader='uniform float coverStrength;uniform float mask25[25];uniform float hot; varying vec3 lens;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 refl=inverseTransformDirection(reflect(-geometryViewDir,normal),viewMatrix);
    float glint=1.-smoothstep(.07,.35,abs(.089*(lens.x-322.)+.039*(lens.y+46.)+.90*refl.x-.32*refl.y+.24));
    float f=1.0-max(0.0,dot(normal,vec3(0.,0.,1.)));
    diffuseColor.a=clamp(diffuseColor.a+.19*glint*coverStrength+.55*pow(f,2.0),0.,.82);
    outgoingLight+=reflectedLight.indirectSpecular*2.3+vec3(.51,.57,.61)*glint;
    ${dark?`
      float fog=0.;
      vec2 ref=vec2(320.135,-86.265)-lens.xy;
      for (int i=0;i<25;i++){
        vec2 v=ref+vec2(mod(float(i),5.)*2.012,-floor(float(i)/5.)*1.978);
        float d2=dot(v,v);
        fog+=mask25[i]*(exp(-.77*d2)+.114*exp(-.248*d2));
      }
      float glow=clamp(fog*(.24+.13*hot),0.,.58);
      vec3 col=mix(vec3(1.,.95,.9),vec3(1.,.014+.047*glow,.007),hot);
      outgoingLight=mix(outgoingLight,col,glow/(glow+diffuseColor.a));
      diffuseColor.a+=glow*(1.-diffuseColor.a);
      if(hot<.5){diffuseColor.a*=.497;outgoingLight+=vec3(.1);}
    `:''}
    #include <opaque_fragment>`)
 }
 return m
}
export function finish(display){
 const m={}
 for(const [name,args] of Object.entries(colors))m[name]=metal(name,...args)
 m.display=new T.MeshBasicMaterial({map:display.tex})
 m.glass=pane(false);m.tinted=pane(true)
 return m
}
export function legend(name,wide){
 const c=document.createElement('canvas')
 c.width=768;c.height=128
 const g=c.getContext('2d')
 g.clearRect(0,0,c.width,c.height)
 g.fillStyle='#fff0ec';g.textAlign='center';g.textBaseline='middle'
 g.font='500 '+(wide?109:102)+'px Arial'
 g.fillText(name,c.width*.5,68,725)
 const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8
 return new T.MeshStandardMaterial({map:tex,alphaTest:.35,roughness:.45})
}
export function led(){
 const m=new T.MeshBasicMaterial()
 m.onBeforeCompile=s=>{
  s.vertexShader='varying vec2 field;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfield=uv*2.-1.;')
  s.fragmentShader='varying vec2 field;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   float bleed=1.0-smoothstep(.43,1.46,length(field));
   outgoingLight=(.76+.33*bleed)*outgoingLight+vec3(.08,.071,.052)*bleed*bleed*outgoingLight.r;
   #include <opaque_fragment>`)
 }
 return m
}