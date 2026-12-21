// All surface maps live in metric / planar UV space. Textures are linear data,
// including the tangent-space normals, and survive the GLB export.
export function finishes(T) {
  let state=817238317;
  const random=()=>{ state=(Math.imul(1664525,state)+1013904223)>>>0;return state/4294967296; };
  function bitmap(name,type) {
    const side=256, pixels=new Uint8Array(4*side*side);
    for(let j=0;j<side;j++){
      const brush=(random()-.5)*32;
      for(let i=0;i<side;i++){
        const n=(j*side+i)*4;
        const dev=()=>random()+random()+random()-1.5;
        if(type==='normal')pixels.set([128+Math.round(16*dev()),128+Math.round(16*dev()),254,255],n);
        else{
          const g=Math.min(255,Math.round(220+dev()* (type==='brush'?7:24)+(type==='brush'?brush:0)));
          pixels.set([g,g,g,255],n);
        }
      }
    }
    let tex;
    if(typeof document==='undefined')tex=new T.DataTexture(pixels,side,side);
    else{
      const tile=document.createElement('canvas');tile.height=tile.width=side;
      const ctx=tile.getContext('2d'),d=ctx.createImageData(side,side);
      d.data.set(pixels);ctx.putImageData(d,0,0);
      tex=new T.CanvasTexture(tile);
    }
    tex.name=name;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.colorSpace=T.NoColorSpace;
    tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;
    tex.anisotropy=4;tex.needsUpdate=true;
    return tex;
  }
  const grain=bitmap('Glass bead roughness','satin'), normal=bitmap('Isotropic microrelief','normal'),
        brush=bitmap('Badge linear satin','brush');
  function metal(name,color,metalness,roughness,relief=.38, map=grain) {
    const m=new T.MeshStandardMaterial({name,color,metalness,roughness:roughness*255/220,
      roughnessMap:map,normalMap:normal,normalScale:new T.Vector2(relief,relief)});
    return m;
  }
  const solid=(name,color,metalness,roughness,extra={})=>new T.MeshStandardMaterial({name,color,metalness,roughness,...extra});
  return {
    // EW80.05. Same dye on all exposed surfaces. Microbevels scatter
    // less than the 220-mesh flats. Shadow inside the pockets comes from light.
    red:metal('Scarlet | blasted flanks',0xc51c31,.79,.405,.30),
    redCut:metal('Scarlet | rolled perimeter',0xcd2237,.82,.297,.18),
    deckFinish:metal('Scarlet | satin upper deck',0xc51c31,.79,.385,.30),
    recessFinish:metal('Scarlet | pocket wall',0xb11a2b,.76,.435,.33),
    shadowRed:solid('Scarlet | lower gasket',0x391719,.43,.58),
    shadow:solid('Socket | graphite',0x292626,.16,.57),
    plate:metal('Plate | gunmetal',0x373032,.35,.52),
    brass:metal('Champagne | satin housing',0xeed6ac,.80,.365,.29),
    champagne:metal('Champagne | anodized rim and web',0xf3daab,.83,.325,.24),
    weight:metal('Copper | spray coated insert',0xc47a43,.29,.484,.39),
    insert:metal('Champagne | fine brushed indicator',0xf4d7a7,.87,.29,.24,brush),
    recess:metal('Champagne | badge recess',0x8d6143,.78,.44),
    rubber:solid('Feet | charcoal silicone',0x242224,0,.84),
    nickel:solid('Socket | bright nickel',0xb9b6b1,.88,.248),
    black:solid('Socket | cavity',0x111217,.08,.7),
    lens:solid('Indicator | opal bar',0xccdecd,.05,.3,{emissive:0x93bfa4,emissiveIntensity:.12}),
    tinyLens:solid('Indicator | opal icon',0xd6d3df,.04,.29,{emissive:0xb2b4cd,emissiveIntensity:.15})
  };
}
