// Extract the visible envelope at the right front joint, in board coordinates.
// Usage: node corner-check.cjs inspection.html [report.json] [left|right]
// The named landmarks are reported separately from the area scans so a seam
// cannot pass merely by moving sideways. Distances are in mm, not tolerances.
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {createHash} = require('node:crypto');
const {chromium} = require('playwright-core');

function inspect(sideName) {
  const {board, THREE:T} = window.qkDetail;
  board.updateWorldMatrix(true, true);
  const inv = board.matrixWorld.clone().invert();
  // Use the same sampling lattice, mirrored about the assembly datum.
  if(sideName==='left')inv.premultiply(new T.Matrix4().makeScale(-1,1,1));
  const meshNames = [], triangles = [];
  const p = new T.Vector3();
  // Do not key the scan to the old front flange. A single CAD part may take
  // over the flange, the nose, and both sides of the old joint.
  board.traverseVisible(part=>{
    if (!part.isMesh || /keycap/i.test(part.name)) return;
    const g = part.geometry, mat = inv.clone().multiply(part.matrixWorld);
    if (!g.boundingBox) g.computeBoundingBox();
    const box = g.boundingBox.clone().applyMatrix4(mat);
    if (box.max.x < 140 || box.max.z < 37 || box.max.y < -15) return;
    const pts = [], {position} = g.attributes;
    for (let i=0; i<position.count; i++) pts.push(p.fromBufferAttribute(position,i).applyMatrix4(mat).toArray());
    const id = meshNames.push(part.name || '(unnamed)')-1;
    const get = k => pts[g.index ? g.index.getX(k) : k];
    for(let i=0;i<(g.index?.count ?? position.count);i+=3) {
      const a=get(i),b=get(i+1),c=get(i+2);
      if(Math.max(a[0],b[0],c[0]) < 140 || Math.max(a[2],b[2],c[2]) < 37) continue;
      triangles.push([a,b,c,id]);
    }
  });
  const step=.005, rounded=x=>Math.round(x*1e5)/1e5;
  const axis='XYZ';
  function field(u,v,d,x0,x1,y0,y1) {
    const w=Math.round((x1-x0)/step),h=Math.round((y1-y0)/step);
    // Offset samples slightly inside each cell to avoid hitting CAD seams
    // exactly at an edge shared by several triangles.
    const X=i=>x0+(i+.3951)*step, Y=j=>y0+(j+.627)*step;
    const z=new Float64Array(w*h).fill(-Infinity), source=new Int32Array(w*h).fill(-1);
    for(const [a,b,c,id] of triangles) {
      const ax=a[u],ay=a[v],bx=b[u]-ax,by=b[v]-ay,cx=c[u]-ax,cy=c[v]-ay;
      const area=bx*cy-by*cx;
      if(Math.abs(area)<1e-12)continue;
      const low=(a,b,c,origin)=>Math.max(0, Math.floor((Math.min(a,b,c)-origin)/step));
      const high=(a,b,c,origin,n)=>Math.min(n-1, Math.ceil((Math.max(a,b,c)-origin)/step));
      const i0=low(ax,b[u],c[u],x0), i1=high(ax,b[u],c[u],x0,w);
      const j0=low(ay,b[v],c[v],y0), j1=high(ay,b[v],c[v],y0,h);
      if(i0>i1||j0>j1)continue;
      for(let j=j0;j<=j1;j++) for(let i=i0;i<=i1;i++) {
        const dx=X(i)-ax,dy=Y(j)-ay;
        const s=(dx*cy-dy*cx)/area,t=(dy*bx-dx*by)/area;
        if(s < -1e-8 || t < -1e-8 || s+t>1.00000001)continue;
        const value=a[d]+s*(b[d]-a[d])+t*(c[d]-a[d]), k=j*w+i;
        if(value>z[k]) {z[k]=value; source[k]=id;}
      }
    }
    function hit(i,j){
      const k=j*w+i, boardPoint=[];
      boardPoint[u]=rounded(X(i)); boardPoint[v]=rounded(Y(j));
      boardPoint[d]=Number.isFinite(z[k])?rounded(z[k]):null;
      return {xyz:boardPoint,part:meshNames[source[k]]??null};
    }
    function scan(di,dj) {
      let max=-1,count=0,missing=0,above025=0,at=null;
      for(let j=0;j<h-dj;j++) for(let i=0;i<w-di;i++) {
        const k=j*w+i, a=z[k], b=z[k+dj*w+di];
        if(!Number.isFinite(a+b)){missing++;continue;}
        const jump=Math.abs(a-b);
        count++;
        if(jump>.25)above025++;
        if(jump>max){max=jump;at=[i,j];}
      }
      if(!at)throw Error('No sample pairs on '+axis[d]+' envelope');
      const [i,j]=at;
      return {along:axis[di?u:v],peakMm:rounded(max),count,missing,above025,
        pair:[hit(i,j),hit(i+di,j+dj)]};
    }
    function trace(xa,xb,y) {
      const i=x=>Math.min(w-1,Math.max(0,Math.round((x-X(0))/step)));
      const j=Math.min(h-1,Math.max(0,Math.round((y-Y(0))/step)));
      const begin=i(xa),end=i(xb);
      const a=z[j*w+begin],b=z[j*w+end];
      return {spanMm:rounded(Math.abs(b-a)),pair:[hit(begin,j),hit(end,j)]};
    }
    return {axes:axis[u]+axis[v]+' / depth '+axis[d],bounds:[x0,x1,y0,y1],
            horizontal:scan(1,0),vertical:scan(0,1),trace};
  }
  const top=field(0,2,1,146.6,147.95,48,51.1);
  top.sections=[48,49,50,51].map(z=>top.trace(147.33,147.35,z));
  // Cover both historical contact positions (144.73 and 144.15 mm) on the
  // same lattice. Keep the outer limit and the sampling density unchanged.
  const frontLower=field(0,1,2,143.67,145.1,-14.8,-13.4);
  const side=field(2,1,0,47.9,51.9,-1.9,2.4);
  const frontUpper=field(0,1,2,143.67,145.1,1.25,1.61);
  const fn=field(0,2,1,143.89,145.25,49.94,52.1);
  const handoff=field(0,2,1,144.79,147.12,37.95,40);
  const shoulder=field(0,2,1,144.00,145.1,52.1,59.5);
  const mitre=field(0,2,1,140.1,144.58,53.32,57.9);
  const fields={top,frontLower,frontUpper,side,fn,handoff,shoulder,mitre};
  for(const f of Object.values(fields)) delete f.trace;
  return {sideName, mirroredX:sideName==='left',stepMm:step,triangles:triangles.length,...fields};
}

async function run(file,output,sideName='right') {
  if (!file) throw Error('Usage: node corner-check.cjs inspection.html [report.json]');
  if(!['left','right'].includes(sideName))throw Error('Expected left or right');
  const hash=()=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  const sha256=hash();
  const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,
    args:['--disable-background-networking','--no-first-run']});
  try {
    const page=await browser.newPage({offline:true});
    await page.goto(pathToFileURL(path.resolve(file)).href);
    await page.waitForFunction(()=>!!window.qkDetail?.board,null,{timeout:60000});
    const report={sha256,...await page.evaluate(inspect,sideName)};
    if(hash()!==sha256)throw Error('Input changed during scan');
    const failures=Object.entries(report).filter(([,f])=>f?.horizontal&&
      [f.horizontal,f.vertical].some(s=>s.missing || s.above025)).map(([k])=>k);
    const json=JSON.stringify({...report,failures,pass:failures.length===0},null,2);
    if(output)fs.writeFileSync(output,json+'\n');
    console.log(json);
    if(failures.length)throw Error('Missing or >0.25 mm step in: '+failures.join(', '));
  } finally {await browser.close();}
}
run(...process.argv.slice(2)).catch(error=>{console.error(error);process.exitCode=1});
