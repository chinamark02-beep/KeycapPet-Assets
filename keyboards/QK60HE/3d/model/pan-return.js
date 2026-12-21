import {folded,rearBend,rearSeat,sideStation} from './rear-corners.js';

// The machined seam and its inset wall follow the same cutter path as the
// upper bridge. Only the step below each latch departs from this datum.
export function buildPanReturn(T,base,material) {
  const board=base.parent, pitch=Math.tan(-base.rotation.x);
  const reveal=new T.MeshStandardMaterial({color:'#80514c',roughness:.67,metalness:.25});
  const outerDepth=-.34;
  const joint=station=>{
    // Measure from the bridge's outer face. Its lower round takes up .22 mm.
    // Leave .05 mm at the crest while the exposed seam opens up towards the latch.
    const depth=folded(station,0,-.22)[2];
    const seat=rearSeat(depth)-.22;
    const gap=.73+(depth+60.36)*.010;
    return [station,seat-gap,gap-.05,0];
  };
  const side=(depth,top,lip=0,footShift=0)=>[sideStation(depth),top,lip,footShift];
  const half=[
    joint(0),joint(136),...rearBend.map(joint),joint(sideStation(-43.30)),
    // Ease the locating lip down around the rolled underside of the latch.
    side(-42.90,-19.56,.76),side(-42.65,-19.53,.65),side(-42.40,-19.51,.48),
    side(-42.00,-19.45,.26),side(-41.60,-19.40,.19),side(-40,-19.24,.15),
    side(-30.5,-18.26,.15),side(-29.25,-18.13,.10),
    side(-28.80,-17.96),side(-28.36,-17.65),side(-27.96,-15.86),
    side(-27.85,-15.60),side(-27.63,-15.41),side(-27.23,-15.31),
    side(-21.20,-15.18,0,.30),side(-20.68,-15.16,0,1.52)
  ];
  const stations=half.slice(1).reverse()
    .map(([x,...rest])=>[-x,...rest]).concat(half);
  const ringAt=([station,top,lip,shift])=>{
    const depth=folded(station,0,outerDepth)[2];
    const bottom=base.position.y+(depth+shift)*pitch-.40;
    // Keep the raised lip behind the .53 mm outer inspection line even
    // after fitting the long side wall to the narrower web section.
    const compensation=T.MathUtils.smoothstep(Math.abs(station),143.45,145.65);
    const at=(inset,height)=>{
      const relief=.19*compensation*T.MathUtils.smoothstep(inset,.24,.52)
        * (1-T.MathUtils.smoothstep(inset,.85,2.75));
      const vertex=folded(station,height,outerDepth+inset+relief);
      vertex[2]+=shift*(top-height)/(top-bottom);
      return vertex;
    };
    const sole=(inset,offset)=>{
      const vertex=at(inset,bottom);
      vertex[1]=base.position.y+vertex[2]*pitch+offset/Math.cos(base.rotation.x);
      return vertex;
    };
    const outside=[
      sole(3.10,-.18),sole(1.38,-.44),sole(1.03,-.51),
      sole(.82,-.48),sole(.67,-.40),sole(.16,.13),sole(.08,.24),
      sole(.025,.37),sole(0,.51),at(0,top-.45),at(.02,top-.31),
      at(.07,top-.20),at(.15,top-.11),at(.25,top-.04),at(.39,top)
    ];
    const shoulder=[
      at(.51,top),at(.58,top+.035*lip),at(.62,top+.08*lip),at(.645,top+.16*lip),
      at(.665,top+.88*lip),at(.68,top+.95*lip),at(.71,top+.985*lip),at(.75,top+lip)
    ];
    return {section:[...outside,...shoulder,at(3.10,top+lip)],lipStart:outside.length,lip};
  };
  const rings=stations.map(ringAt),points=[],indices=[],lipIndices=[];
  const {lipStart,section}=rings[0];
  for(let k=0;k<section.length;k++){
    const start=points.length/3, next=(k+1)%section.length;
    const shoulder=k>=lipStart && next!==0;
    for(const ring of rings)points.push(...ring.section[k],...ring.section[next]);
    for(let i=0;i<rings.length-1;i++){
      const a=start+2*i;
      const band=shoulder && (rings[i].lip || rings[i+1].lip)?lipIndices:indices;
      band.push(a,a+1,a+2,a+2,a+1,a+3);
    }
  }
  // The terminal cut is inclined towards the keywell. Its interior meets the
  // next side casting across the narrow joint visible from below.
  for(const i of [0,rings.length-1]){
    const ring=rings[i].section,start=points.length/3;
    for(const p of ring)points.push(...p);
    const triangles=T.ShapeUtils.triangulateShape(ring.map(p=>new T.Vector2(p[0],p[1])),[]);
    // Both ends of the U face towards the space bar (positive Z).
    for(const tr of triangles)indices.push(...tr.map(j=>start+j));
  }
  const geom=new T.BufferGeometry();
  geom.setAttribute('position',new T.Float32BufferAttribute(points,3));
  geom.setIndex(indices.concat(lipIndices));geom.computeVertexNormals();
  geom.addGroup(0,indices.length,0);
  geom.addGroup(indices.length,lipIndices.length,1);
  const casting=new T.Mesh(geom,[material,reveal]);
  casting.name='Machined rear pan return turning into both interlocking shoes';
  casting.castShadow=true;casting.receiveShadow=true;board.add(casting);
}
