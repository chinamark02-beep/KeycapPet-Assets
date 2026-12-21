// The rear crossmember and both window towers are one casting in the teardown.
// Develop its wall into a straight strip, mill the three recesses there, and
// fold the solid cross section around the two clipped corners in plan.
import profiles from './side-profiles.json';
import {smoothFillets} from './surface.js';

const rearTangent=143.45, sideTangent=-54.80, turnLength=7.66;
const sideStart=rearTangent+turnLength;
export const sideStation=z=>sideStart+z-sideTangent;
export const rearBend=[0,.055,.11,.165,.22,.5,.78,.835,.89,.945,1]
  .map(fraction=>rearTangent+fraction*turnLength);
// The fluted back panel sits above a wider bottom rail than the small
// end pocket. Its lower lip rises into the latch seat on each side.
export const rearSeat=depth=>-20.80+(depth+60.36)*.133;

// Height at a point on the finished crest, not the centreline of the
// developed strip. This also drives the horizontal land beside Backspace.
export const shoulderStations=[136.8,137.7,138.6,139.5,140.4,141.3,142.2,143.1,143.9,144.7];
export function rearHeight(x,z=sideTangent) {
  const t=Math.min(1,Math.max(0,(x-136.8)/7.9));
  const u=Math.min(1,Math.max(0,(z+60.36)/(sideTangent+60.36)));
  return 3.04+1.86*t*t*(3-2*t)*u*u*(3-2*u);
}

function cornerPlan(t) {
  if(t<.22) {
    const u=t/.22;
    return [.36*u-.06*u*u,.12*u*u];
  }
  if(t>.78) {
    const u=(1-t)/.22;
    return [1-.12*u*u,1-.36*u+.06*u*u];
  }
  const u=(t-.22)/.56;
  return [.30+.58*u,.12+.58*u];
}

export function folded(s,y,d) {
  const k=Math.abs(s),sign=Math.sign(s);
  const rear=-60.14+d,side=148.43-1.28*d;
  if(k<=rearTangent)return [s,y,rear];
  if(k>=sideStart)return [sign*side,y,sideTangent+k-sideStart];
  const [a,b]=cornerPlan((k-rearTangent)/turnLength);
  return [sign*(rearTangent+a*(side-rearTangent)),y,rear+b*(sideTangent-rear)];
}

// The end of the plate and the inside of its seat share a plan curve.
// The opening is offset from the metal on both legs of the turn.
export const badgeEndX=-141.03, badgeRun=3.44;
export function badgeTurn(x) {
  return 2.46*Math.pow(Math.max(0,(badgeEndX-x)/badgeRun),2.72);
}

function castingPoint(s,y,d) {
  const p=folded(s,y,d);
  if(s>shoulderStations[0] && y>0 && s<=sideStart+.01)
    p[1]+=(rearHeight(p[0],p[2])-rearHeight(s))*Math.min(1,y/2.7);
  if(s>badgeEndX || s< -sideStart-1 || d<=0 || y<=-1)return p;
  const inner=folded(s,y,2.94);
  const alongSide=Math.max(0,-s-sideStart);
  const target=-57.20+badgeTurn(inner[0]+.075);
  const lift=(target-Math.min(sideTangent,inner[2]))*(1-alongSide);
  p[2]+=lift*(d/2.94)*Math.min(1,(y+1)/3);
  return p;
}

// ExtrudeGeometry triangulates large planar caps with very long diagonals. Cut
// those triangles at each bend station, including the inside wall and fillet.
function splitAt(loop,s,axis=0) {
  const low=[],high=[];
  for(let i=0;i<loop.length;i++){
    const a=loop[i], b=loop[(i+1)%loop.length];
    if(a[axis]<=s)low.push(a);
    if(a[axis]>=s)high.push(a);
    if((a[axis]<s&&b[axis]>s)||(a[axis]>s&&b[axis]<s)) {
      const t=(s-a[axis])/(b[axis]-a[axis]);
      const v=a.map((n,j)=>n+t*(b[j]-n)); v[axis]=s;
      low.push(v); high.push(v);
    }
  }
  return [low,high];
}

export function buildRearCasting(T,group,{rounded},contour,shell) {
  const wing=profiles.rearTower.slice(5).map(([z,y])=>[sideStation(z),y]);
  // Carry the same lip across the entire clipped heel.
  const heel=rearBend.map(station=>{
    const depth=folded(station,0,-.22)[2];
    return [station,rearSeat(depth)];
  });
  // Ease the crest into the side rail before it reaches the straight wall.
  // A linear ramp leaves a bright crease across the top at the tangent.
  const crest=[141.1,141.88,142.66,...rearBend].reverse().map(station=>{
    const t=T.MathUtils.smoothstep(station,141.1,sideStart);
    return [station,2.43+2.25*t];
  });
  const tower=[...heel,...wing.slice().reverse()];
  const right=[...rearBend,...shoulderStations.filter(x=>x<rearTangent)]
    .sort((a,b)=>b-a).map(s=>[s,rearHeight(s)-.22]);
  const edge=[...tower,...right,[-75,2.82]];
  const left=[...tower,...crest,[79,2.43],[77.3,2.57],[76.4,2.82]];
  const outline=contour(T,edge.concat(left.reverse().map(([s,y])=>[-s,y])),.39);
  outline.holes.push(rounded(T,-143.04,-19.78,286.08,15.15,2.13));
  for(const sign of [-1,1]){
    const toStrip=ring=>ring.map(([z,y])=>[sign*sideStation(z),y]);
    const window=contour(T,profiles.switchWindow,.62);
    const center=new T.Box2().setFromPoints(window.getPoints(6)).getCenter(new T.Vector2());
    outline.holes.push(contour(T,toStrip(profiles.switchWindow.map(([z,y])=>
      [center.x+(z-center.x)*1.08,center.y+(y-center.y)*1.08])),.67),
      contour(T,toStrip(profiles.rearPocket),.8));
  }
  const strip=new T.ExtrudeGeometry(outline,{depth:2.72,curveSegments:8,
    bevelEnabled:true,bevelThickness:.22,bevelSize:.22,bevelSegments:3});
  smoothFillets(strip);
  const p=strip.attributes.position, n=strip.attributes.normal;
  const seatCuts=[badgeEndX,-141.8,-142.35,-142.9,-sideStart-1];
  const cuts=rearBend.concat(rearBend.map(s=>-s),seatCuts,shoulderStations)
    .map(Math.fround).sort((a,b)=>a-b);
  const vertices=[],normals=[];
  const triangle=new T.Triangle(),flat=new T.Triangle();
  function put([s,y,d,ns,ny,nd],point) {
    const a=castingPoint(s-.008,y,d), b=castingPoint(s+.008,y,d);
    const c=castingPoint(s,y,d-.008), e=castingPoint(s,y,d+.008);
    const xs=(b[0]-a[0])/.016,zs=(b[2]-a[2])/.016;
    const xd=(e[0]-c[0])/.016,zd=(e[2]-c[2])/.016,det=xs*zd-xd*zs;
    if(s>shoulderStations[0] && y>0 && s<=sideStart+.01) {
      const rise=(b[1]-a[1])/.016,bevel=(e[1]-c[1])/.016;
      if(y<2.7)ny/=1+(rearHeight(point.x,point.z)-rearHeight(s))/2.7;
      ns-=ny*rise;nd-=ny*bevel;
    }
    const nx=(zd*ns-zs*nd)/det,nz=(xs*nd-xd*ns)/det;
    if(s<badgeEndX && y>=-1 && y<=2)
      ny-=nz*(castingPoint(s,2,d)[2]-folded(s,2,d)[2])/3;
    const length=Math.hypot(nx,ny,nz);
    vertices.push(point.x,point.y,point.z);normals.push(nx/length,ny/length,nz/length);
  }
  function emit(poly) {
    if(poly.length<3)return;
    // A thin strip at a bend can collapse when written into the GPU buffer.
    // Test the folded coordinates at the precision used by that buffer.
    const points=poly.map(([s,y,d])=>castingPoint(s,y,d).map(Math.fround));
    triangle.a.fromArray(points[0]);
    flat.a.fromArray(poly[0]);
    for(let k=1;k<poly.length-1;k++){
      // A collinear edge in the developed strip has no usable source normal.
      flat.b.fromArray(poly[k]);flat.c.fromArray(poly[k+1]);
      if(flat.getArea()<1e-6)continue;
      triangle.b.fromArray(points[k]);triangle.c.fromArray(points[k+1]);
      if(triangle.getArea()<5e-8)continue;
      put(poly[0],triangle.a);put(poly[k],triangle.b);put(poly[k+1],triangle.c);
    }
  }
  // Deep, narrow triangles across the roll can fold back on themselves
  // after bending. Subdivide in depth as well as along the rear bridge.
  function emitSection(loop) {
    if(loop.length<3)return;
    if(loop.some(([s,y])=>s>=136.8 && s<=sideStart+.01 && y>2.7)) {
      let low=Infinity,high=-Infinity;
      for(const p of loop){low=Math.min(low,p[2]);high=Math.max(high,p[2]);}
      for(let j=1;j<16;j++) {
        const d=2.72*j/16;
        if(d<=low||d>=high)continue;
        const [slice,rest]=splitAt(loop,d,2);
        emitByHeight(slice);loop=rest;
      }
    }
    emitByHeight(loop);
  }
  function emitByHeight(loop) {
    if(loop.some(([s])=>s>=shoulderStations[0])){
      for(const height of [0,2.7]){
        if(loop.some(v=>v[1]<height)&&loop.some(v=>v[1]>height)){
          const [below,above]=splitAt(loop,height,1);
          emit(below);loop=above;
        }
      }
    }
    if(loop.some(([s])=>s<=badgeEndX && s>=-sideStart-1)){
      for(const height of [-1,2]){
        if(loop.some(v=>v[1]<height)&&loop.some(v=>v[1]>height)){
          const [below,above]=splitAt(loop,height,1);
          emit(below);loop=above;
        }
      }
    }
    emit(loop);
  }
  for(let i=0;i<p.count;i+=3){
    let loop=[i,i+1,i+2].map(j=>[p.getX(j),p.getY(j),p.getZ(j),n.getX(j),n.getY(j),n.getZ(j)]);
    const min=Math.min(...loop.map(v=>v[0])),max=Math.max(...loop.map(v=>v[0]));
    for(const s of cuts)if(s>min&&s<max) {
      const [before,after]=splitAt(loop,s);emitSection(before);loop=after;
    }
    emitSection(loop);
  }
  strip.dispose();
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  geometry.setAttribute('normal',new T.Float32BufferAttribute(normals,3));
  const casting=new T.Mesh(geometry,shell);
  casting.name='Rear bridge and both return towers with continuous clipped corner arrises';
  casting.castShadow=true;casting.receiveShadow=true;group.add(casting);
}
