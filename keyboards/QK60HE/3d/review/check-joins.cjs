// QK60 HE. Check the upper skin in the plate's own millimetre coordinates.
// Detect abrupt ledges, a reversed flare and changes to the intentional gaps.
// Limits describe this assembly, not manufacturing or photographic accuracy.
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const scene = require('node:module').createRequire(path.resolve(__dirname, '../../../../../src/three/package.json'));
const {chromium} = scene('playwright-core');

function survey() {
  const {board, THREE: T} = window.qkDetail;
  const step = .05, w = 360, h = 480, x0 = 132, z0 = 38;
  const cells = new Map();
  for (const id of ['lf','rf','lr','rr']) cells.set(id, new Float32Array(w*h).fill(-Infinity));
  const grid = v => Math.round(v / step);
  const points = [new T.Vector3(), new T.Vector3(), new T.Vector3()];
  // Orthographic Y depth. Interpolate each triangle at all covered grid
  // samples instead of assuming that the closest vertex is on the joint.
  function raster(a,b,c) {
    const det = (b.x-a.x)*(c.z-a.z) - (c.x-a.x)*(b.z-a.z);
    if (Math.abs(det) < 1e-12) return;
    for (const sx of [-1,1]) for (const sz of [-1,1]) {
      const xmin = Math.max(0, Math.ceil((Math.min(a.x*sx,b.x*sx,c.x*sx)-x0)/step));
      const xmax = Math.min(w-1, Math.floor((Math.max(a.x*sx,b.x*sx,c.x*sx)-x0)/step));
      const zmin = Math.max(0, Math.ceil((Math.min(a.z*sz,b.z*sz,c.z*sz)-z0)/step));
      const zmax = Math.min(h-1, Math.floor((Math.max(a.z*sz,b.z*sz,c.z*sz)-z0)/step));
      if (xmin>xmax || zmin>zmax) continue;
      const field = cells.get((sx>0?'r':'l')+(sz>0?'f':'r'));
      for (let j=zmin; j<=zmax; j++) for (let i=xmin; i<=xmax; i++) {
        const dx = (x0+i*step)*sx-a.x, dz = (z0+j*step)*sz-a.z;
        const u = (dx*(c.z-a.z)-dz*(c.x-a.x))/det;
        const v = ((b.x-a.x)*dz-(b.z-a.z)*dx)/det;
        if (u < -1e-7 || v < -1e-7 || u+v > 1.0000001) continue;
        field[j*w+i] = Math.max(field[j*w+i], a.y+(b.y-a.y)*u+(c.y-a.y)*v);
      }
    }
  }
  // Exclude the keycaps, switch assemblies and the deliberately raised insert.
  // Select the hard surfaces explicitly to catch a renamed or absent member.
  const panels = [/front clevis/i, /sculpted upper flange/i, /apron shoulder/i,
    /end wing/i, /rear crown/i, /rear bridge/i, /half-lap/i, /tongue below/i, /upper girder/i];
  const counts = panels.map(() => 0);
  for (const part of board.children) {
    if (!part.isMesh) continue;
    const panel = panels.findIndex(pattern => pattern.test(part.name));
    if (panel < 0) continue;
    counts[panel]++;
    const {attributes:{position}, index} = part.geometry;
    part.updateMatrix();
    for (let j=0; j<(index?.count ?? position.count); j+=3) {
      for (let k=0; k<3; k++) {
        points[k].fromBufferAttribute(position,index ? index.getX(j+k) : j+k).applyMatrix4(part.matrix);
      }
      raster(...points);
    }
  }
  const results = [], fixed = n => Number(n.toFixed(4));
  function scan(id, label, xl, xr, zl, zr, axis, limit) {
    const field = cells.get(id);
    let peak = -1, at, missing = 0, samples = 0;
    const di = axis==='X' ? 1 : 0, dj = 1-di;
    for (let j=grid(zl-z0); j<=grid(zr-z0)-dj; j++) {
      for (let i=grid(xl-x0); i<=grid(xr-x0)-di; i++) {
        const a = field[j*w+i], b = field[(j+dj)*w+i+di];
        if (!Number.isFinite(a+b)) { missing++; continue; }
        const delta = Math.abs(a-b);
        samples++;
        if (delta>peak) {
          peak = delta;
          at = [fixed((id[0]==='r'?1:-1)*(x0+i*step)), fixed((id[1]==='f'?1:-1)*(z0+j*step))];
        }
      }
    }
    results.push({id,label,axis,peak:fixed(peak),at,samples,missing,limit,
      pass: !missing && samples>0 && peak<=limit});
  }
  for (const id of ['lf','rf']) {
    scan(id,'apron',144.35,145.10,54,59,'X',.15);
    scan(id,'ear',144.35,145.50,50.25,54,'X',.16);
    scan(id,'girder',144.80,147,51,55,'Z',.16);
    function edge(z) {
      const row = grid(z-z0)*w, a = cells.get(id);
      for (let i=w-1; i>=0; i--) if (a[row+i]>-5) return x0+i*step;
      throw Error('Missing edge at '+id+' z='+z);
    }
    const straight = edge(42), nose = edge(53), end = edge(57);
    results.push({id,label:'flare',straight,nose,end,
      pass:nose-straight>=1.25 && nose-straight<=2.65 && nose-end>.45 && Math.abs(nose-148.95)<.15});
  }
  scan('rr','upper return',143.40,145.25,48,56.50,'X',.14);
  scan('rr','rear ledge',137,145.20,52.20,56.8,'X',.09);
  scan('rr','back of cheek',144.8,145.20,48,57,'Z',.10);
  scan('lr','outside insert',145.3,145.8,54,57.7,'Z',.08);
  scan('lr','heel',139,145.4,57.35,58.1,'X',.08);
  // These two narrow lands should be almost level across X. At high
  // magnification a vertical terminal face and a folded triangle each
  // left a hairline even after the broader station checks had passed.
  scan('rr','terminal face',145,145.5,55.8,57.35,'X',.015);
  scan('rr','rolled surface',143.25,143.95,58.05,58.65,'X',.015);
  const required = [2,2,1,2,1,1];
  const absent = required.flatMap((n,i)=>counts[i]<n?[panels[i].source]:[]);
  // A surface can be continuous while an internal flange passes through it.
  // Probe the gap between the two actual parts instead of the visible skin.
  const bridge = board.children.filter(p=>/Rear bridge/.test(p.name));
  const pan = board.children.filter(p=>/Machined rear pan/.test(p.name));
  const badge = board.children.filter(p=>/Machined top badge/.test(p.name));
  if (!bridge.length || !pan.length || !badge.length) throw Error('Rear assembly incomplete');
  board.updateMatrixWorld(true);
  const ray = new T.Raycaster();
  function hit(parts,x,y,z,dx,dy,dz) {
    ray.set(board.localToWorld(new T.Vector3(x,y,z)),
      new T.Vector3(dx,dy,dz).transformDirection(board.matrixWorld));
    const contact = ray.intersectObjects(parts,false)[0];
    return contact && board.worldToLocal(contact.point);
  }
  const gaps = [];
  function range(label, readings, expected, min, max) {
    const low = Math.min(...readings), high = Math.max(...readings);
    gaps.push({label,samples:readings.length,expected,low:fixed(low),high:fixed(high),
      min,max,pass:readings.length===expected && low>=min && high<=max});
  }
  const materials = new Map([...bridge,...badge].map(p=>[p.material,p.material.side]));
  try {
    for (const mat of materials.keys()) mat.side = T.DoubleSide;
    for (const y of [2.4,2.5,2.61]) {
      const values = [];
      for (let degree=0; degree<=90; degree++) {
        const a = degree*Math.PI/180;
        const args = [-141.5,y,-53.5,-Math.sin(a),0,-Math.cos(a)];
        const p = hit(badge,...args), q = hit(bridge,...args);
        // Keep the sign so a crossing cannot masquerade as a clearance.
        if (p && q) values.push((p.x-q.x)*Math.sin(a)+(p.z-q.z)*Math.cos(a));
      }
      range('badge at Y='+y,values,91,.10,.36);
    }
  } finally {
    for (const [mat,side] of materials) mat.side = side;
  }
  const inner = [], outer = [];
  for (const sign of [-1,1]) for (let degree=0; degree<=90; degree++) {
    const a = degree*Math.PI/180, dx = sign*Math.sin(a), dz = -Math.cos(a);
    const side = hit(pan,141*sign+16*dx,-23,-53+16*dz,-dx,0,-dz);
    if (!side) continue;
    for (const [values,offset] of [[inner,1.45],[outer,.53]]) {
      const x=side.x-offset*dx, z=side.z-offset*dz;
      const top = hit(bridge,x,-27,z,0,1,0), bottom = hit(pan,x,-10,z,0,-1,0);
      if (top && bottom) values.push(top.y-bottom.y);
    }
  }
  range('inner lip',inner,182,.01,.10);
  range('outer seam',outer,182,.65,.87);
  return {step,absent,results,gaps,pass: !absent.length && [...results,...gaps].every(r=>r.pass)};
}

async function check(file) {
  if (!file) throw Error('Usage: node check-joins.cjs inspect-build.html');
  const browser = await chromium.launch({executablePath: process.env.KEYCAPPET_BROWSER});
  try {
    const page = await browser.newPage({offline:true});
    await page.goto(pathToFileURL(path.resolve(file)).href);
    await page.waitForFunction(()=>window.qkDetail, null, {timeout:60000});
    const report = await page.evaluate(survey);
    console.log(JSON.stringify(report,null,2));
    if (!report.pass) process.exitCode = 1;
  } finally {
    await browser.close();
  }
}
check(process.argv[2]).catch(error=>{console.error(error); process.exitCode=1;});
