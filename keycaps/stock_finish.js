// Millimetre-space material pass for independently movable OEM keycaps.
// Each finish is an appearance fit. No grain or shading is baked into UV0.
const profiles = {
  // mean roughness, roughness deviation, RMS slope, tile in mm
  dp:    {r:.555, spread:.039, slope:.097, mm:10.0, label:'DP104 matte PBT'},
  evo:   {r:.580, spread:.037, slope:.109, mm:10.8, label:'EVO75 dye-sub PBT'},
  ivory: {r:.637, spread:.044, slope:.119, mm:11.2, label:'EVO80 matte PBT'},
  nsa:   {r:.532, spread:.035, slope:.090, mm:10.4, label:'Kick75 nSA PBT'},
  nut:   {r:.607, spread:.037, slope:.092, mm:10.0, label:'NUT65 matte polymer'},
  abs:   {r:.425, spread:.029, slope:.063, mm:8.4,  label:'QK100 double-shot ABS'},
  paint: {r:.317, spread:.033, slope:.040, mm:7.6,  label:'EVO80 metallic paint',
          metal:.65, coat:.46, coatRoughness:.205},
  gold:  {r:.187, spread:.015, slope:.012, mm:6.4,  label:'EVO80 gold plate', metal:1},
};

const size=256, mask=size-1, length=size*size;

// Periodic smoothing avoids seams at every mip. Normalize each octave so
// the coarse lobe and fine mould grain can be mixed independently.
function field(seed) {
  function octave(passes) {
    const a=new Float32Array(length), b=new Float32Array(length);
    for(let i=0;i<length;i++){
      seed=(Math.imul(seed,1664525)+1013904223)>>>0;
      a[i]=seed/4294967296-.5;
    }
    for(let pass=0;pass<passes;pass++){
      for(let i=0;i<length;i++){
        const row=i&~mask;
        b[i]=(a[row|((i-1)&mask)]+2*a[i]+a[row|((i+1)&mask)])*.25;
      }
      for(let i=0;i<length;i++)
        a[i]=(b[(i-size)&(length-1)]+2*b[i]+b[(i+size)&(length-1)])*.25;
    }
    const mean=a.reduce((s,v)=>s+v,0)/length;
    const sigma=Math.sqrt(a.reduce((s,v)=>s+(v-mean)**2,0)/length);
    return a.map(v=>(v-mean)/sigma);
  }
  const fine=octave(1), broad=octave(8), satin=octave(3);
  const height=fine.map((v,i)=>v+.73*broad[i]);
  const dx=new Float32Array(length), dy=new Float32Array(length);
  let variance=0;
  for(let i=0;i<length;i++){
    const row=i&~mask;
    dx[i]=height[row|((i-1)&mask)]-height[row|((i+1)&mask)];
    dy[i]=height[(i-size)&(length-1)]-height[(i+size)&(length-1)];
    variance+=dx[i]*dx[i]+dy[i]*dy[i];
  }
  return {fine,broad,satin,dx,dy,rms:Math.sqrt(variance/length)};
}

function surfaceMaps(T, id) {
  const p=profiles[id], f=field(0xf4d62e+p.mm*100);
  const normals=new Uint8ClampedArray(length*4), packed=new Uint8ClampedArray(length*4);
  const peak=p.r+3*p.spread;
  for(let i=0;i<length;i++){
    const x=f.dx[i]*p.slope/f.rms, y=f.dy[i]*p.slope/f.rms;
    const inv=127.5/Math.hypot(1,x,y);
    normals[i*4]=127.5+x*inv;
    normals[i*4+1]=127.5+y*inv;
    normals[i*4+2]=127.5+inv;
    normals[i*4+3]=255;
    // The clear layer over pigmented paint stays much smoother than the
    // flake bed. Its isolated glints vary in reflectance, never albedo.
    const fleck=id==='paint' ? Math.max(0,f.fine[i]-.85) : 0;
    const variation=.75*f.satin[i]+.48*f.broad[i]-.45*f.fine[i]-.42*fleck;
    packed[i*4]=255;
    packed[i*4+1]=255*(p.r+p.spread*variation)/peak;
    packed[i*4+2]=id==='paint' ? 206+26*f.fine[i]+36*fleck : 255;
    packed[i*4+3]=255;
  }
  function texture(data, kind) {
    const tex=new T.DataTexture(new Uint8Array(data.buffer),size,size);
    tex.name=p.label+' / '+kind;
    tex.channel=1;
    tex.wrapS=tex.wrapT=T.RepeatWrapping;
    tex.magFilter=T.LinearFilter;
    tex.minFilter=T.LinearMipmapLinearFilter;
    tex.anisotropy=8;
    tex.generateMipmaps=true;
    tex.needsUpdate=true;
    return tex;
  }
  const mr=texture(packed,'roughness + metallic');
  return {normalMap:texture(normals,'mould normal'),roughnessMap:mr,metalnessMap:mr,
    roughness:peak, metalness:p.metal||0, clearcoat:p.coat||0,
    clearcoatRoughness:p.coatRoughness||0,ior:1.5};
}

// Spread the skirt away from the striking face. Separate X/Y falloff
// prevents a 6.25U bar from stretching the grain on its long front wall.
function grainUV(T, g, zUp, tile, code) {
  let hash=5381;
  for(const c of code) hash=(Math.imul(hash,33)^c.charCodeAt(0))>>>0;
  const phaseU=(hash&65535)/65536, phaseV=(hash>>>16)/65536;
  g.computeBoundingBox();
  const {min,max}=g.boundingBox, a=g.attributes.position;
  const halfX=(max.x-min.x)/2, halfY=zUp?(max.y-min.y)/2:(max.z-min.z)/2;
  const top=zUp?max.z:max.y;
  const uv=new Float32Array(a.count*2);
  for(let i=0;i<a.count;i++){
    const x=a.getX(i), y=zUp?a.getY(i):-a.getZ(i), h=zUp?a.getZ(i):a.getY(i);
    const skirt=Math.max(0,top-h-1.25);
    const u=(x+skirt*Math.tanh(x/halfX*2.2))/tile;
    const v=(y+skirt*Math.tanh(y/halfY*2.2))/tile;
    uv[i*2]=phaseU+u;
    uv[i*2+1]=phaseV+v;
  }
  g.setAttribute('uv1',new T.BufferAttribute(uv,2));
}

function profile(kit,key) {
  if(kit.startsWith('DP104-')) return 'dp';
  if(kit.startsWith('EVO75-')) return 'evo';
  if(kit.startsWith('QK100MK2-')) return 'abs';
  if(kit==='Kick75-nSA') return 'nsa';
  if(kit==='NUT65-CU-Owner-Set') return 'nut';
  if(kit==='EVO80-Owner-Mix'){
    const id={'matte PBT':'ivory','metallic paint':'paint','gold plated':'gold'}[key.userData.finish];
    if(id) return id;
  }
  throw new Error('Unsupported stock finish '+kit+' / '+key.name);
}

/** Pass only the movable parts, in their source millimetre frames, after
 * atlas decoding. Existing pigment, indices, vertices and UV0 stay intact.
 * The material replaces any studio-specific baked-in shader highlights. */
export function applyStockFinish(T,kit,keys) {
  const maps=new Map(), counts={};
  for(const key of keys){
    const id=profile(kit,key), p=profiles[id];
    if(!maps.has(id)) maps.set(id,surfaceMaps(T,id));
    const code=key.userData.code||key.name;
    const zUp=id==='abs'||id==='evo';
    counts[id]=(counts[id]||0)+1;
    key.userData.stockFinish=id;
    key.traverse(mesh=>{
      if(!mesh.isMesh) return;
      const old=mesh.material;
      const material=new T.MeshPhysicalMaterial({
        color:old.color, map:old.map, vertexColors:old.vertexColors, side:old.side,
        ...maps.get(id),
      });
      material.name=code+' / '+p.label;
      material.userData={...old.userData,stockFinish:id,grainTileMm:p.mm};
      // A caller can share one CAD geometry between multiple keys.
      mesh.geometry=mesh.geometry.clone();
      grainUV(T,mesh.geometry,zUp,p.mm,code);
      mesh.material=material;
    });
  }
  return counts;
}
