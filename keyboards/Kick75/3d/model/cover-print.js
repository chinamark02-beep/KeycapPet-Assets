import runs from './cover-pixels.json';

// Independently drawn keyboard-themed 8-bit print. Artwork x follows
// -model X on the underside with the back (red strip) uppermost.
export function addCoverPrint(T,group,bottom) {
  const canvas=document.createElement('canvas');
  canvas.width=1280;canvas.height=164;
  const ctx=canvas.getContext('2d');
  ctx.fillStyle='#ffffff';
  for(const [x,y,n] of runs)ctx.fillRect(2*x,2*y,2*n,2);
  const map=new T.CanvasTexture(canvas);
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
  const ink=new T.MeshStandardMaterial({name:'Neutral pad print · keyboard assembly',
    map,color:0x777a78,metalness:0,roughness:.63,transparent:true,depthWrite:false});
  const g=new T.BufferGeometry(), x=161.9, rear=-22.13, front=18.34;
  const surface=1.34; // 0.035 mm outward from the inlay's bevelled outer face.
  const xyz=[x,bottom(rear)+surface,rear, -x,bottom(rear)+surface,rear,
    -x,bottom(front)+surface,front, x,bottom(front)+surface,front];
  g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
  g.setAttribute('uv',new T.Float32BufferAttribute([0,1,1,1,1,0,0,0],2));
  g.setIndex([0,2,1,0,3,2]);g.computeVertexNormals();
  const part=new T.Mesh(g,ink);
  part.name='Magnetic cover · original keyboard silkscreen';part.renderOrder=1;
  group.add(part);
}
