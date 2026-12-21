// The clevis has a straight mating face against the apron and a curved outside
// face. The last few millimetres turn towards the front. In a straight-on
// photograph this exposes the outer walls of both screw counterbores.
// The width of the long webs is independent of the tip-to-tip dimension.
// Keep the inner faces on the aperture datum, including the plate and pan.
const seam=144.73, width=3.92, webScale=.68;
export function seatSideWalls(T,board) {
  for(const part of board.children) {
    if(!part.isMesh||part.userData.formedCheek)continue;
    const g=part.geometry;
    g.computeBoundingBox();part.updateMatrix();
    const b=g.boundingBox.clone().applyMatrix4(part.matrix);
    if(b.min.x>=-seam && b.max.x<=seam)continue;
    const p=g.attributes.position,n=g.attributes.normal;
    const inv=part.matrix.clone().invert(),v=new T.Vector3(),normal=new T.Vector3();
    for(let i=0;i<p.count;i++) {
      v.fromBufferAttribute(p,i).applyMatrix4(part.matrix);
      if(Math.abs(v.x)<=seam)continue;
      v.x=Math.sign(v.x)*(seam+(Math.abs(v.x)-seam)*webScale);
      v.applyMatrix4(inv);
      p.setXYZ(i,v.x,v.y,v.z);
      normal.fromBufferAttribute(n,i).transformDirection(part.matrix);
      normal.x/=webScale;
      normal.transformDirection(inv);
      n.setXYZ(i,normal.x,normal.y,normal.z);
    }
    g.computeBoundingBox();g.computeBoundingSphere();
  }
}

// Surveyed outer contour in plan. The flange widens before the screws,
// holds a short tangent beside Fn and Ctrl, then rolls into the apron.
const profile=[
  [44.5,seam+width*webScale,0],[46,147.68,.30],[49.8,148.86,.29],
  [50.58,148.95,0],[55.3,148.95,0],[56,148.82,-.34],
  [56.8,148.31,-.90],[59.3,145.78,-1.02],[59.85,145.15,-1.40],
  [60.15,144.97,0]
];
// The last two limits are already vertices of the end face. Recutting the
// float32 end at the double precision limit produces zero-width triangles.
const cuts=[...profile.slice(0,-1).map(p=>p[0]),45.25,48.5,50.25,52,54,55.65,56.4,57.6,58.6,59.6,60.0].sort((a,b)=>a-b);
function outer(z) {
  if(z<=profile[0][0])return profile[0][1];
  for(let i=1;i<profile.length;i++){
    const [end,b,db]=profile[i];
    if(z>end)continue;
    const [start,a,da]=profile[i-1],len=end-start,t=(z-start)/len;
    return a+(b-a)*t*t*(3-2*t)+len*t*(1-t)*(da*(1-t)-db*t);
  }
  return profile.at(-1)[1];
}

function plan(T,x,z) {
  const u=(x-seam)/width;
  const thickness=outer(z)-seam;
  return [seam+thickness*u,z];
}

// The slanted opening cuts into the side panel while the screw stays round.
// Only the lip of its seat follows the outer contour.
function fastener(T,x,z) {
  const h=x-147.52,cos=.958244,sin=.285951;
  const px=146.33+h*cos-(z-57)*sin;
  const pz=z+h*sin-(z-57)*(1-cos);
  const blend=T.MathUtils.smoothstep(h,.45,.96);
  const [a,b]=plan(T,x,z);
  return [px+(a-px)*blend,pz+(b-pz)*blend];
}

// Splitting the large cap triangles on section planes retains the curved
// silhouette even on lands that have no bores to add intermediate vertices.
function splitAcrossNose(T,geometry) {
  const pos=geometry.attributes.position,norm=geometry.attributes.normal;
  const positions=[],normals=[];
  const interpolate=(a,b,z)=>{
    const t=(z-a[2])/(b[2]-a[2]);
    return a.map((v,i)=>i===2?z:v+(b[i]-v)*t);
  };
  function clip(points,z,upper) {
    const out=[];
    for(let i=0;i<points.length;i++){
      const a=points[(i+points.length-1)%points.length],b=points[i];
      if((a[2]-z)*(b[2]-z)<0)out.push(interpolate(a,b,z));
      if(upper?b[2]>=z:b[2]<=z)out.push(b);
    }
    return out;
  }
  const a=new T.Vector3(),ab=new T.Vector3(),ac=new T.Vector3();
  function emit(poly) {
    for(let k=2;k<poly.length;k++) {
      a.fromArray(poly[0]);ab.fromArray(poly[k-1]).sub(a);ac.fromArray(poly[k]).sub(a);
      if(ab.cross(ac).lengthSq()<1e-12)continue;
      for(const p of [poly[0],poly[k-1],poly[k]]) {
        positions.push(p[0],p[1],p[2]);normals.push(p[3],p[4],p[5]);
      }
    }
  }
  for(let i=0;i<pos.count;i+=3){
    let rest=[i,i+1,i+2].map(j=>[pos.getX(j),pos.getY(j),pos.getZ(j),
      norm.getX(j),norm.getY(j),norm.getZ(j)]);
    const lo=Math.min(...rest.map(p=>p[2])),hi=Math.max(...rest.map(p=>p[2]));
    for(const station of cuts)if(station>lo&&station<hi) {
      emit(clip(rest,station,false));rest=clip(rest,station,true);
    }
    emit(rest);
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  g.setAttribute('normal',new T.Float32BufferAttribute(normals,3));
  return g;
}

export function formFrontClevis(T,mesh,sign,split=false) {
  mesh.userData.formedCheek=true;
  mesh.updateMatrix();
  let geometry=mesh.geometry.applyMatrix4(mesh.matrix);
  if(split){
    mesh.geometry=splitAcrossNose(T,geometry);
    geometry.dispose();geometry=mesh.geometry;
  }
  mesh.position.set(0,0,0);mesh.quaternion.identity();mesh.scale.setScalar(1);
  mesh.updateMatrix();
  const p=geometry.attributes.position,n=geometry.attributes.normal;
  const shape=split?plan:fastener;
  const normal=new T.Vector3();
  for(let i=0;i<p.count;i++) {
    const z=p.getZ(i);
    const x=sign*p.getX(i),epsilon=.002;
    const [xx,zz]=shape(T,x,z),dx=shape(T,x+epsilon,z),dz=shape(T,x,z+epsilon);
    const a=(dx[0]-xx)/epsilon,b=(dz[0]-xx)/epsilon;
    const c=(dx[1]-zz)/epsilon,d=(dz[1]-zz)/epsilon,det=a*d-b*c;
    p.setX(i,sign*xx);p.setZ(i,zz);
    const nx=n.getX(i)*sign,nz=n.getZ(i);
    normal.set(sign*(d*nx-c*nz)/det,n.getY(i),(a*nz-b*nx)/det).normalize();
    n.setXYZ(i,normal.x,normal.y,normal.z);
  }
  geometry.computeBoundingBox();geometry.computeBoundingSphere();
  return mesh;
}
