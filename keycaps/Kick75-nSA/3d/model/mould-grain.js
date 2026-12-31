// A periodic, isotropic height field. Convolution gives each mould scale a
// soft bandwidth without imposing repeated diagonal grooves on a flat crown.
const SIZE=256, TILE_MM=28;

function blurWrapped(field,sigma) {
  const radius=Math.ceil(3*sigma), weights=[];
  let total=0;
  for(let i=-radius;i<=radius;i++){
    const w=Math.exp(-i*i/(2*sigma*sigma));
    weights.push(w);total+=w;
  }
  const row=new Float32Array(field.length),out=new Float32Array(field.length);
  for(let y=0;y<SIZE;y++)for(let x=0;x<SIZE;x++){
    let value=0;
    for(let i=-radius;i<=radius;i++)value+=weights[i+radius]*field[y*SIZE+((x+i+SIZE)%SIZE)];
    row[y*SIZE+x]=value/total;
  }
  for(let y=0;y<SIZE;y++)for(let x=0;x<SIZE;x++){
    let value=0;
    for(let i=-radius;i<=radius;i++)value+=weights[i+radius]*row[((y+i+SIZE)%SIZE)*SIZE+x];
    out[y*SIZE+x]=value/total;
  }
  return out;
}

export function createKickGrain(T){
  const height=new Float32Array(SIZE*SIZE);
  let seed=0x95e8cd1;
  for(const [sigma,amplitude] of [[.61,1],[1.32,1.37],[2.64,.82]]){
    const noise=new Float32Array(height.length);
    for(let i=0;i<noise.length;i++){
      seed=(Math.imul(seed,1664525)+1013904223)>>>0;
      noise[i]=seed/4294967296-.5;
    }
    const octave=blurWrapped(noise,sigma);
    for(let i=0;i<height.length;i++)height[i]+=octave[i]*amplitude;
  }
  const dx=new Float32Array(height.length),dy=new Float32Array(height.length);
  let total=0;
  for(let y=0;y<SIZE;y++)for(let x=0;x<SIZE;x++){
    const i=y*SIZE+x;
    dx[i]=(height[y*SIZE+(x+1)%SIZE]-height[y*SIZE+(x+SIZE-1)%SIZE])/2;
    dy[i]=(height[((y+1)%SIZE)*SIZE+x]-height[((y+SIZE-1)%SIZE)*SIZE+x])/2;
    total+=dx[i]*dx[i]+dy[i]*dy[i];
  }
  const scale=.104/Math.sqrt(total/height.length),pixels=new Uint8Array(height.length*4);
  for(let i=0;i<height.length;i++){
    const nx=-dx[i]*scale,ny=-dy[i]*scale,len=Math.hypot(nx,ny,1);
    pixels[i*4]=Math.round(127.5*(1+nx/len));
    pixels[i*4+1]=Math.round(127.5*(1+ny/len));
    pixels[i*4+2]=Math.round(127.5*(1+1/len));pixels[i*4+3]=255;
  }
  const t=new T.DataTexture(pixels,SIZE,SIZE);
  t.name='Kick75 mould grain · continuous 28 mm field';
  t.channel=1;t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;
  t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;
  return t;
}

export function applyKickGrain(T,geometry,material,texture,p,centerX,centerZ) {
  const position=geometry.getAttribute('position'),uv=new Float32Array(position.count*2);
  for(let i=0;i<position.count;i++){
    const x=position.getX(i),z=position.getZ(i)-p.rearOffset;
    // Unfold the skirt so a pattern on the crown continues down the side.
    const apron=Math.max(0,p.height-position.getY(i));
    const radial=1+apron/Math.hypot(x,z,3);
    uv[i*2]=(centerX+x*radial)/TILE_MM;
    uv[i*2+1]=-(centerZ+z*radial)/TILE_MM;
  }
  geometry.setAttribute('uv1',new T.BufferAttribute(uv,2));material.normalMap=texture;
  material.normalScale.set(1,1);
}
