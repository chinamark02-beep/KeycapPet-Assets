// The manufacturer's 220-mesh finish informs the choice of a satin lobe.
// Perceptual roughness is fitted in the V5 studio, not converted from grit.
export function makeFaceFinish(base, roughness) {
  const finish=base.clone();
  finish.name='Scarlet · fine blasted upper face';
  finish.roughness=roughness;
  // Use an averaged subpixel surface lobe. The coarser V5 roughness noise
  // stays on the rear casting and weight, which have separate finishes.
  finish.roughnessMap=null;
  return finish;
}

// The ring is shared by the front, rear and sides. Give the user-facing
// portion an interpolated roughness without adding edges or altering normals.
export function applyFrontReturn(THREE,mesh,outline,frontRoughness) {
  const geometry=mesh.geometry;
  const original=mesh.material;
  const finish=makeFaceFinish(original,1);
  finish.name='Scarlet · satin front return';
  // The legacy grain has mean factor (213+255)/(2*255). Start the transition
  // at its averaged roughness where the rounded front corner meets the side.
  const originalMean=original.roughness*(213+255)/(2*255);
  const width=128;
  const rgba=new Uint8Array(width*4);
  for(let i=0;i<width;i++){
    const r=Math.round(255*THREE.MathUtils.lerp(originalMean,frontRoughness,i/(width-1)));
    rgba.set([255,r,255,255],i*4);
  }
  // Canvas-backed textures can be embedded by the standard Three GLB exporter.
  let map;
  if(typeof document!=='undefined'){
    const tile=document.createElement('canvas');tile.width=width;tile.height=1;
    const ctx=tile.getContext('2d'), data=ctx.createImageData(width,1);
    data.data.set(rgba);ctx.putImageData(data,0,0);
    map=new THREE.CanvasTexture(tile);
  }else map=new THREE.DataTexture(rgba,width,1);
  map.channel=1;
  map.colorSpace=THREE.NoColorSpace;
  map.minFilter=map.magFilter=THREE.LinearFilter;
  map.generateMipmaps=false;
  map.needsUpdate=true;
  finish.roughnessMap=map;
  const n=outline.length;
  const normals=geometry.getAttribute('normal');
  const uv=new Float32Array(2*normals.count);
  for(let i=0;i<normals.count;i++){
    const x=normals.getX(i), z=normals.getZ(i);
    const f=THREE.MathUtils.smoothstep(z/Math.max(1e-6,Math.hypot(x,z)),0,1);
    uv[i*2]=(.5+f*(width-1))/width;
    uv[i*2+1]=.5;
  }
  geometry.setAttribute('uv1',new THREE.BufferAttribute(uv,2));
  mesh.material=[original,finish];
  let begin=0, previous=null;
  for(let i=0;i<n;i++){
    const a=outline[i],b=outline[(i+1)%n];
    // Our clockwise x/z outline goes right-to-left along the front side.
    const forward=a.x-b.x>1e-7 && (a.y+b.y)>0 ? 1 : 0;
    if(previous!==null && previous!==forward){
      geometry.addGroup(begin*6,(i-begin)*6,previous);
      begin=i;
    }
    previous=forward;
  }
  geometry.addGroup(begin*6,(n-begin)*6,previous);
}
