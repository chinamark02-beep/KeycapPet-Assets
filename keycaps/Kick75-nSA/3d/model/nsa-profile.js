// Dimensions are in mm. X runs right, Y up, Z toward the typist.
export const NSA_PITCH = 19.05;
const PX = NSA_PITCH / 72;

export const NSA_FIT = Object.freeze({
  // NuPhy's nSA profile plate marks both HI and LO 5.5 mm.
  height: 5.5,
  dish: 0.38,
  spaceRise: 0.48,
  baseCorner: 1.35,
  rearOffset: 0,
  crownAngle: 0,
  shellThickness: 1.05,
});

/** External envelope fitted to KeycapPet's desk-plane-corrected Kick75 photo.
 *  Total height comes from NuPhy's WOB/BOW nSA profile comparison.
 *  Undimensioned section variables are fits; overrides also apply to section inspection.
 *  The common section is deliberately independent of a key's row on the board.
 */
export function nsaProfile(widthU = 1, options = {}) {
  if (!Number.isFinite(widthU) || widthU < 1) throw new RangeError("widthU must be >= 1");
  const {surface = "dished", homing = false, ...override} = options;
  if (!["dished", "convex"].includes(surface)) throw new RangeError("Unknown nSA surface");
  const bar = surface === "convex";
  const p = {
    ...NSA_FIT,
    widthU, surface, homing,
    width: (widthU * 72 - (bar ? 16 : 14)) * PX,
    depth: 58 * PX,
    baseWidth: (widthU * 72 - 3) * PX,
    baseDepth: 69 * PX,
    corner: (bar ? 18 : widthU > 1.4 ? 16.2 : 15.5) * PX,
    ...override,
  };
  for (const val of [p.height,p.width,p.depth,p.baseWidth,p.baseDepth,p.corner,p.baseCorner]) {
    if (!Number.isFinite(val) || val <= 0) throw new RangeError("Invalid nSA cap dimensions");
  }
  return p;
}

/** Height of the strike surface above the cap foot at the given local (x,z). */
export function nsaTopY(p, x, z) {
  const rx = Math.max(0, Math.abs(x) - Math.max(0, (p.width - p.depth)/2)) / (p.depth/2);
  const rz = (z - p.rearOffset) / (p.depth/2);
  const lateral = Math.max(0, 1 - rx*rx);
  const foreAft = Math.max(0, 1 - rz*rz);
  const tilt = (z - p.rearOffset) * Math.tan(p.crownAngle * Math.PI/180);
  if (p.surface === "convex") return p.height - p.spaceRise * (1 - foreAft) + tilt;
  return p.height - p.dish * lateral * foreAft + tilt;
}

// Each section has exactly matching front/back, straight and corner samples.
// Long moulds grow a straight midsection with fixed-radius round ends.
function crossSection(w, d, r, columns) {
  const rows = [];
  const cornerSamples = 6;
  const middleSamples = 10;
  for (let i=0; i<=cornerSamples; i++) {
    const a = Math.PI/2 * i/cornerSamples;
    rows.push({z:-d/2+r*(1-Math.cos(a)), half:w/2-r+r*Math.sin(a)});
  }
  for (let i=1; i<=middleSamples; i++) {
    rows.push({z:-d/2+r+(d-2*r)*i/middleSamples, half:w/2});
  }
  for (let i=cornerSamples-1; i>=0; i--) {
    const a = Math.PI/2 * i/cornerSamples;
    rows.push({z:d/2-r*(1-Math.cos(a)), half:w/2-r+r*Math.sin(a)});
  }
  // Clockwise in the x/z plan: rear left -> rear right -> front right.
  const perimeter = [];
  const last = rows.length - 1;
  for (let col=0; col<=columns; col++) perimeter.push([0,col]);
  for (let i=1; i<=last; i++) perimeter.push([i,columns]);
  for (let col=columns-1; col>=0; col--) perimeter.push([last,col]);
  for (let i=last-1; i>0; i--) perimeter.push([i,0]);
  return {rows, perimeter};
}

/** Exterior, rim and simplified hollow underside built as one indexed mesh.
 *  UV 0..1 is reserved for the face artwork; (-1,-1) means unprinted resin.
 */
export function createNsaGeometry(THREE, p) {
  const pos = [], uv = [], indices = [];
  const cols = Math.max(16, 2*Math.ceil(p.width/3.0));
  const vertex = (x,y,z,u=-1,v=-1) => {
    const i = pos.length/3;
    pos.push(x,y,z);
    uv.push(u,v);
    return i;
  };
  const stitch = (lower, upper) => {
    for (let i=0; i<lower.length; i++) {
      const j = (i+1)%lower.length;
      indices.push(lower[i],upper[i],lower[j], lower[j],upper[i],upper[j]);
    }
  };
  const loop = (w,d,r,offset,fn) => {
    const {rows,perimeter} = crossSection(w,d,r,cols);
    return perimeter.map(([i,j]) => {
      const x = rows[i].half*(2*j/cols-1), z = rows[i].z + offset;
      return vertex(x,fn(x,z),z);
    });
  };
  const face = (w,d,r,offset,fn,up) => {
    const {rows,perimeter} = crossSection(w,d,r,cols);
    const grid = rows.map(({z,half}) => {
      const ids = [];
      for (let j=0; j<=cols; j++) {
        const x = half*(2*j/cols-1), localZ = z+offset;
        ids.push(vertex(x,fn(x,localZ),localZ, up ? x/w+.5 : -1, up ? .5-z/d : -1));
      }
      return ids;
    });
    for (let i=1; i<grid.length; i++) {
      for (let j=1; j<=cols; j++) {
        const a=grid[i-1][j-1], b=grid[i][j-1], c=grid[i-1][j], d=grid[i][j];
        if (up) indices.push(a,b,c, c,b,d);
        else indices.push(a,c,b, c,d,b);
      }
    }
    return perimeter.map(([i,j]) => grid[i][j]);
  };
  // Each pair is (fraction of width reduction, fraction of local rim height).
  // The small undercut rounds the skirt edge; the upper stations round the shoulder.
  // The NuPhy comparison render also shows a short low lip and a long,
  // nearly straight taper, meeting the broad face through a narrow highlight.
  const stations = [[0.10,0], [0.026,0.013], [0,0.032], [0,0.091],
    [0.024,0.122], [0.438,0.52], [0.79,0.882], [0.866,0.951],
    [0.926,0.985], [0.966,0.996], [1,1]];
  let first, prev;
  for (const [t,h] of stations) {
    const w = p.baseWidth+(p.width-p.baseWidth)*t;
    const d = p.baseDepth+(p.depth-p.baseDepth)*t;
    const radius = p.baseCorner+(p.corner-p.baseCorner)*t;
    const offset = p.rearOffset*t;
    const current = loop(w,d,radius,offset,(x,z) => {
      // Match the local rim height even where the centre dish reaches a corner.
      const rimX = x*p.width/w, rimZ = (z-offset)*p.depth/d + p.rearOffset;
      return nsaTopY(p,rimX,rimZ)*h;
    });
    if (prev) stitch(prev,current);
    else first = current;
    prev = current;
  }
  const top = face(p.width,p.depth,p.corner,p.rearOffset,(x,z)=>nsaTopY(p,x,z),true);
  // Duplicate this seam only for its distinct UVs; restore matching smooth normals below.
  const thickness = p.shellThickness;
  const inner = loop(p.baseWidth-2*thickness,p.baseDepth-2*thickness,
    Math.max(0.55,p.baseCorner-thickness*0.65),0,()=>0);
  stitch(inner,first);
  const innerTop = face(p.width-1.3,p.depth-1.3,Math.max(.55,p.corner-.65),
    p.rearOffset,(x,z)=>nsaTopY(p,x,z)-thickness,false);
  stitch(innerTop,inner);

  const g = new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute("uv",new THREE.Float32BufferAttribute(uv,2));
  g.setIndex(indices);
  g.computeVertexNormals();
  const normals = g.attributes.normal;
  const v = new THREE.Vector3(), w = new THREE.Vector3();
  top.forEach((id,i) => {
    const wallId = prev[i];
    v.fromBufferAttribute(normals,id).add(w.fromBufferAttribute(normals,wallId)).normalize();
    normals.setXYZ(id,v.x,v.y,v.z);
    normals.setXYZ(wallId,v.x,v.y,v.z);
  });
  g.computeBoundingBox();
  g.name = "NuPhy nSA exterior and hollow underside";
  return g;
}
