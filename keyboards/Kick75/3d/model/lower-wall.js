// The underside ribs turn over the short edges. A single perimeter mesh lets
// this relief catch light continuously as the keyboard is rotated.
export function lowerWall(THREE, outline, bottom, seamAt, base, cover) {
  const points=outline.getSpacedPoints(1440);
  if(points[0].distanceToSquared(points.at(-1))<1e-6) points.pop();
  const n=points.length, pos=[], indices=[];
  const edgeSlots=[-60.7,-55.8,-50.9,-46.0,-41.1,-36.2,-31.3,26.8,31.8,36.8,41.8,46.8,51.8,57.0];
  const gripSlots=[-17.5,-13.3,-9.1,-4.9,-.7,3.5,7.7,11.9,16.1];
  const geometry=new THREE.BufferGeometry();
  const subsets=[[],[]];
  for(let i=0;i<n;i++){
    const {x,y}=points[i],z=-y,prev=points[(i+n-1)%n],next=points[(i+1)%n];
    const dx=next.x-prev.x, dz=prev.y-next.y, tangent=Math.hypot(dx,dz);
    const nx=-dz/tangent,nz=dx/tangent;
    const side=Math.abs(nx), onCover=side>.9 && z>=-22.6 && z<=18.8;
    // The magnetic panel curls up both short sides and steps above the
    // joint. Its middle is smooth; the visible grip flutes turn underneath.
    const endDistance=Math.min(z+22.6,18.8-z);
    const tab=onCover?2.55*Math.sqrt(Math.max(0,1-Math.pow(1-Math.min(1,endDistance/2.8),2))):0;
    const low=bottom(z)+1.65,high=seamAt(z)+tab,round=Math.min(4.1,(high-low)*.62);
    const slots=onCover?gripSlots:edgeSlots;
    const nearest=Math.min(...slots.map(value=>Math.abs(z-value)));
    const slotRadius=onCover?1.0:1.38;
    const depth=nearest<slotRadius ? (1+Math.cos(Math.PI*nearest/slotRadius))*(onCover?(x>0?0:.24):.58)*side : 0;
    const grooveHeight=onCover ? 2.85 : 3.0+(71.65-z)*.038;
    const roundedEnd=slotRadius-Math.sqrt(Math.max(0,slotRadius*slotRadius-nearest*nearest));
    const width=onCover?-.57:-.08;
    // Grow from a rolled lower lip into a vertical skirt, closing the top
    // with an inward ledge that meets the clear upper rail.
    const loop=[
      [-round,low],[-round*.5,low+round*.134],[-round*.134,low+round*.50],
      [0,low+round],
    ];
    // Several samples across each blind flute also keep a short flute's
    // normals from being interpolated all the way up to the seam.
    for(let j=1;j<=18;j++) loop.push([0,low+round+(high-.34-low-round)*j/18]);
    loop.push([-.10,high-.12],[-.33,high],[-3.1,high]);
    for(const [inset,h] of loop){
      const height=h-low;
      const fade=Math.min(1,Math.max(0,(grooveHeight-roundedEnd-height)/.82));
      const r=inset+width-depth*fade;
      pos.push(x+nx*r,h,z+nz*r);
    }
    for(let row=0;row<loop.length-1;row++){
      const a=i*loop.length+row,b=((i+1)%n)*loop.length+row;
      subsets[onCover?1:0].push(a,b,a+1,b,b+1,a+1);
    }
  }
  subsets.forEach((subset,index)=>{
    geometry.addGroup(indices.length,subset.length,index);
    for(const vertex of subset) indices.push(vertex);
  });
  geometry.setIndex(indices);
  geometry.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  geometry.computeVertexNormals();
  const mesh=new THREE.Mesh(geometry,[base,cover]);
  mesh.name='Moulded lower sidewall and wraparound cover grips';
  mesh.castShadow=true; mesh.receiveShadow=true;
  // In NuPhy's Main02 view the right-hand end of the magnetic cover has ten
  // dark bands: each turns over the radius and ends in a staggered small
  // square. The opposite end has a nameplate and is deliberately independent.
  const assembly=new THREE.Group();assembly.add(mesh);
  const bars=[], stripIndices=[];
  const xs=points.map(p=>p.x), outside=Math.max(...xs)-.57;
  const radius=4.1,surfaceOffset=.055;
  function vertex(z,arclength){
    const v=arclength/radius,low=bottom(z)+1.65;
    if(arclength<0)return [outside-radius+arclength,low-surfaceOffset,z];
    if(v<Math.PI/2)return [outside-radius+(radius+surfaceOffset)*Math.sin(v),
      low+radius-(radius+surfaceOffset)*Math.cos(v),z];
    return [outside+surfaceOffset,low+radius+arclength-Math.PI*radius/2,z];
  }
  function stripe(z,w,start,end) {
    // Sample the same four tangent stations as the shell return; add small
    // spans along the vertical wall so each stripe has a clean end.
    const path=[start,...[0,Math.PI*radius/6,Math.PI*radius/3,Math.PI*radius/2].filter(s=>s>start&&s<end),end];
    const v0=bars.length/3;
    for(const s of path)bars.push(...vertex(z-w/2,s),...vertex(z+w/2,s));
    for(let j=0;j+1<path.length;j++){
      const a=v0+2*j;stripIndices.push(a,a+2,a+1,a+1,a+2,a+3);
    }
  }
  for(let i=0;i<10;i++){
    const z=-18.25+3.65*i;
    stripe(z,1.66,-.46,9.04);stripe(z+1.66,1.66,9.04,10.50);
  }
  const bands=new THREE.BufferGeometry();
  bands.setAttribute('position',new THREE.Float32BufferAttribute(bars,3));
  bands.setIndex(stripIndices);bands.computeVertexNormals();
  const bandMat=new THREE.MeshStandardMaterial({name:'Magnetic cover end bands',
    color:0x6e7170,roughness:.62,metalness:0,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1});
  const endPrint=new THREE.Mesh(bands,bandMat);
  endPrint.name='Ten wraparound dark end bands and staggered terminals';
  assembly.add(endPrint);
  return assembly;
}

// Real wall thickness and rounded shoulders keep the two highlights on the
// inside and outside of the clear PC rail separated at grazing angles.
export function clearRail(THREE, outline, roofAt, height, material) {
  const points=outline.getSpacedPoints(600);
  if(points[0].distanceToSquared(points.at(-1))<1e-6) points.pop();
  const rings=[
    [-2.95,-height+.12],[-.8,-height+.12],[-.30,-height+.30],[-.12,-height+.57],
    [-.05,-height+1.05],[0,-4.6],[-.15,-3.41],[-.62,-2.30],[-1.35,-1.35],
    [-2.30,-.62],[-3.41,-.15],[-4.60,0],[-4.95,-.10],[-4.95,-1.50],[-2.95,-height+.12]
  ];
  const pos=[],faces=[],n=points.length;
  for(let i=0;i<n;i++) {
    const p=points[i], before=points[(i+n-1)%n], after=points[(i+1)%n];
    const dx=after.x-before.x,dz=before.y-after.y,len=Math.hypot(dx,dz);
    const nx=-dz/len,nz=dx/len,z=-p.y;
    for(const [inset,h] of rings) pos.push(p.x+nx*inset,roofAt(z)+h,z+nz*inset);
    for(let j=0;j<rings.length-1;j++){
      const a=i*rings.length+j,b=((i+1)%n)*rings.length+j;
      faces.push(a,b,a+1,b,b+1,a+1);
    }
  }
  const geo=new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  geo.setIndex(faces);geo.computeVertexNormals();
  const mesh=new THREE.Mesh(geo,material);
  mesh.name='Optically thick clear upper rail with rolled shoulder';
  mesh.receiveShadow=true;mesh.renderOrder=1;
  return mesh;
}
