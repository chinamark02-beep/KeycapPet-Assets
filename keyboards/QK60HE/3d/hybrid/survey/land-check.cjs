// Extract the visible envelope at the right front joint, in board coordinates.
// Usage: node land-check.cjs inspection.html [report.json]
// The named landmarks are reported separately from the area scans so a seam
// cannot pass merely by moving sideways. Distances are in mm, not tolerances.
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {createHash} = require('node:crypto');
const {chromium} = require('playwright-core');

function inspect() {
  const {board, THREE:T} = window.qkDetail;
  board.updateWorldMatrix(true, true);
  const inv = board.matrixWorld.clone().invert();
  const meshNames = [], triangles = [];
  const p = new T.Vector3();
  // Do not key the scan to the old front flange. A single CAD part may take
  // over the flange, the nose, and both sides of the old joint.
  board.traverseVisible(part=>{
    if (!part.isMesh || /keycap/i.test(part.name)) return;
    const g = part.geometry, mat = inv.clone().multiply(part.matrixWorld);
    if (!g.boundingBox) g.computeBoundingBox();
    const box = g.boundingBox.clone().applyMatrix4(mat);
    if (box.max.x < 140 || box.max.z < 52 || box.max.y < -4) return;
    const pts = [], {position} = g.attributes;
    for (let i=0; i<position.count; i++) pts.push(p.fromBufferAttribute(position,i).applyMatrix4(mat).toArray());
    const id = meshNames.push(part.name || '(unnamed)')-1;
    const get = k => pts[g.index ? g.index.getX(k) : k];
    for(let i=0;i<(g.index?.count ?? position.count);i+=3) {
      const a=get(i),b=get(i+1),c=get(i+2);
      if(Math.max(a[0],b[0],c[0]) < 140 || Math.max(a[2],b[2],c[2]) < 52) continue;
      triangles.push([a,b,c,id]);
    }
  });
  const step=.01, rounded=x=>Math.round(x*1e5)/1e5;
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
    // Triangulated heights on top of the complete visible shell. Sag is a
    // two-sided minimum. A monotone design ramp has zero sag even where
    // the difference from a straight chord would be large.
    function interval(di,dj,n,chooseY=null){
      let sag=-1,drop=-1,stepChange=-1,lowAt,dropAt,abruptAt,count=0;
      const stride=di+dj*w;
      const j0=chooseY===null?n*Math.abs(dj):Math.round((chooseY-Y(0))/step);
      const j1=chooseY===null?h-n*Math.abs(dj):j0+1;
      for(let j=j0;j<j1;j++)for(let i=n*Math.abs(di);i<w-n*Math.abs(di);i++) {
        const k=j*w+i,l=z[k-n*stride],r=z[k+n*stride],m=z[k];
        if(!Number.isFinite(l+r+m))continue;
        const dip=Math.max(0,Math.min(l,r)-m);
        const diff=Math.abs(r-l);
        const jump=Math.abs(m-z[k-stride]);
        if(dip>sag){sag=dip;lowAt=[i,j];}
        if(diff>drop){drop=diff;dropAt=[i,j];}
        if(jump>stepChange){stepChange=jump;abruptAt=[i,j];}
        count++;
      }
      if(!count)throw Error('No profile');
      function info([i,j]){
        const ends=[hit(i-n*di,j-n*dj),hit(i,j),hit(i+n*di,j+n*dj)];
        const [a,b,c]=ends.map(e=>e.xyz[1]);
        return {points:ends,chordDeficitMm:rounded((a+c)*.5-b),
          changeMm:[rounded(b-a),rounded(c-b)]};
      }
      return {spanMm:rounded(2*n*step*Math.hypot(di,dj)),sampleCount:count,
        sagMm:rounded(sag),valley:sag>0?info(lowAt):null,
        maxDeltaMm:rounded(drop),steepest:info(dropAt),maxAdjacentMm:rounded(stepChange),
        adjacentAt:hit(...abruptAt)};
    }
    // A true surface depression survives a small sliding maximum. Retain
    // raw metrics alongside this test. Each of the three stations uses the
    // same ±0.10 mm envelope, so a monotone slope remains monotone.
    function broadSag(){
      const radius=10,halfSpan=150;
      let best=0,location=null,count=0;
      const ix=new Int32Array(w);
      for(let j=0;j<h;j++) {
        for(let i=radius;i<w-radius;i++) {
          let k=j*w+i-radius;
          for(let t=k+1;t<=j*w+i+radius;t++)if(z[t]>z[k])k=t;
          ix[i]=k;
        }
        for(let i=radius+halfSpan;i<w-radius-halfSpan;i++){
          const a=ix[i-halfSpan],b=ix[i],c=ix[i+halfSpan];
          if(!Number.isFinite(z[a]+z[b]+z[c]))continue;
          count++;
          const sag=Math.min(z[a],z[c])-z[b];
          if(sag>best){
            best=sag;
            location={center:hit(i,j),maxima:[a,b,c].map(k=>hit(k%w,j))};
          }
        }
      }
      return {spanMm:2*halfSpan*step,localMaxRadiusMm:radius*step,
        sampleCount:count,sagMm:rounded(best),valley:best>1e-5?location:null};
    }
    // Walk the real component IDs. A flat plate without a junction, a
    // painted seam and a deep trough must all fail for different reasons.
    function lands() {
      const faces=new Map(),joins=new Map();
      for(let j=0;j<h;j++)for(let i=0;i<w;i++){
        const k=j*w+i,id=source[k];
        if(id<0)continue;
        for(const t of [i>0?k-1:k,j>0?k-w:k]){
          const other=source[t];
          if(other===id||other<0)continue;
          const key=[meshNames[id],meshNames[other]].sort().join(' / ');
          const row=joins.get(key)||{samples:0,low:Infinity,high:-Infinity};
          const seam=Math.min(z[k],z[t]);
          row.samples++;row.low=Math.min(row.low,seam);row.high=Math.max(row.high,seam);
          joins.set(key,row);
        }
        // Keep a square of the same part around the sample. It is wider
        // than the R0.098 breaks but smaller than the former shallow dip.
        const r=12;
        if(i<r||i>=w-r||j<r||j>=h-r)continue;
        if([r,-r,w*r,-w*r,(w+1)*r,-(w+1)*r,(w-1)*r,-(w-1)*r]
                .some(d=>source[k+d]!==id))continue;
        const name=meshNames[id];
        const row=faces.get(name)||{samples:0,low:Infinity,high:-Infinity};
        row.samples++;row.low=Math.min(row.low,z[k]);row.high=Math.max(row.high,z[k]);
        faces.set(name,row);
      }
      for(const r of [...faces.values(),...joins.values()]){
        r.low=rounded(r.low);r.high=rounded(r.high);
      }
      return {edgeExclusionMm:.12,faces:Object.fromEntries(faces),joins:Object.fromEntries(joins)};
    }
    function section(zRef){
      const j=Math.round((zRef-Y(0))/step);
      const p=interval(1,0,150,zRef),q=interval(1,0,10,zRef);
      const samples=[];
      for(let i=0;i<w;i+=10)samples.push(hit(i,j));
      const join=[];
      for(let i=1;i<w;i++)if(source[j*w+i-1]!==source[j*w+i])join.push([hit(i-1,j),hit(i,j)]);
      return {z:rounded(Y(j)),sag3mm:p.sagMm,valley:p.valley,
         maxDelta02mm:q.maxDeltaMm,samples,join};
    }
    return {
      stepMm:step,rectXZ:[x0,x1,y0,y1],missing:z.reduce((n,v)=>n+Number(!Number.isFinite(v)),0),
      x3mm:interval(1,0,150),x1mm:interval(1,0,50),z3mm:interval(0,1,150),
      x02mm:interval(1,0,10),z02mm:interval(0,1,10),
      diagonal02mm:interval(1,1,7),x3mmBroad:broadSag(),
      land:lands(),sections:[53.5,54,54.31,54.5,55,55.5,56].map(section)
    };
  }
  return field(0,2,1,140.5,147.5,52,57.5);
}

async function run(file,output) {
  if (!file) throw Error('Usage: node land-check.cjs inspection.html [report.json]');
  const hash=()=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  const sha256=hash();
  const browser=await chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,
    args:['--disable-background-networking','--no-first-run']});
  try {
    const page=await browser.newPage({offline:true});
    await page.goto(pathToFileURL(path.resolve(file)).href);
    await page.waitForFunction(()=>!!window.qkDetail?.board,null,{timeout:60000});
    const report={sha256,...await page.evaluate(inspect)};
    if(hash()!==sha256)throw Error('Input changed during scan');
    const faces=Object.values(report.land.faces),joins=Object.values(report.land.joins);
    const failures=[];
    if(report.missing)failures.push('uncovered area');
    if(faces.length!==3||faces.some(f=>f.samples<100||f.low<2.58||f.high>2.60))
      failures.push('three coplanar lands');
    if(joins.length!==3||joins.some(j=>j.samples<50||j.low<2.47||j.high>2.56))
      failures.push('three distinct edge breaks');
    if(report.diagonal02mm.maxDeltaMm>.12||report.x3mmBroad.sagMm>.03)
      failures.push('local slope or broad sag');
    report.failures=failures;report.pass=!failures.length;
    const json=JSON.stringify(report,null,2);
    if(output)fs.writeFileSync(output,json+'\n');
    if(output){
      console.log(JSON.stringify({sha256,missing:report.missing,
        sagX3mm:report.x3mm.sagMm,sagX3mmBroad:report.x3mmBroad.sagMm,sagX1mm:report.x1mm.sagMm,sagZ3mm:report.z3mm.sagMm,
        stepX02mm:report.x02mm.maxDeltaMm,stepZ02mm:report.z02mm.maxDeltaMm,
        stepDiag0198mm:report.diagonal02mm.maxDeltaMm,maximum:report.x3mm.valley}));
    } else console.log(json);
    if(failures.length)throw Error(failures.join(', '));
  } finally {await browser.close();}
}
run(...process.argv.slice(2)).catch(error=>{console.error(error);process.exitCode=1});
