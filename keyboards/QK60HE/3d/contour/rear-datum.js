// Exterior return in the installed frame. The rear rim, pan wall, foot beds
// and elastomer use one datum. Keep the USB cutter and keybed stationary.
export function rearDatum(T,board,old,fresh){
  board.updateMatrixWorld(true);
  const local=board.matrixWorld.clone().invert();
  const originals=new Map(),formed=new Map();
  const rim=/Machined rear pan return|Rear corner with inset foot|Wraparound raised rim|Rear central field|Underside recess floor|Lower pan with routed weight|Ribbed elastomer foot|Rounded walls and runout|Floor of blind machined slot/;
  function press(obj,matrix){
    matrix=local.clone().multiply(matrix);
    const g=obj.geometry.clone(),pos=g.attributes.position,n=g.attributes.normal;
    const inv=matrix.clone().invert(),v=new T.Vector3(),d=new T.Vector3();
    const toNormal=new T.Matrix3().getNormalMatrix(matrix),fromNormal=toNormal.clone().invert();
    // Keep the interlocking seam rigid from 20.8 mm below the deck
    // through the pan. Turn only the upright wall above its mating land.
    const span=17.8, slope=1.61561/(span*Math.cos(5.5*Math.PI/180));
    for(let i=0;i<pos.count;i++){
      v.fromBufferAttribute(pos,i).applyMatrix4(matrix);
      if(v.y>=-3||v.z>=-47)continue;
      const r=Math.min(1,(-v.z-47)/10.3),u=r*r*(3-2*r),h=Math.min(span,-3-v.y);
      // Inverse-transpose of the YZ map at this material point.
      const dy=h<span?-slope*u:0,dz=1-slope*h*6*r*(1-r)/10.3;
      d.fromBufferAttribute(n,i).applyMatrix3(toNormal);
      d.z/=dz;d.y-=dy*d.z;
      d.applyMatrix3(fromNormal).normalize();
      n.setXYZ(i,d.x,d.y,d.z);
      v.z+=slope*h*u; v.applyMatrix4(inv);pos.setXYZ(i,v.x,v.y,v.z);
    }
    g.computeBoundingBox();g.computeBoundingSphere();
    return g;
  }
  const bridge=fresh.find(o=>o.name.startsWith('Rear bridge and both'));
  bridge.updateMatrix();
  bridge.geometry=press(bridge,board.matrixWorld.clone().multiply(bridge.matrix));
  board.traverse(o=>{
    if(!o.isMesh||old.includes(o)||!rim.test(o.name))return;
    originals.set(o,o.geometry);formed.set(o,press(o,o.matrixWorld));
  });
  return c=>{for(const [part,g] of (c?formed:originals))part.geometry=g;};
}