import {smoothFillets} from '../model/surface.js';
import frontProfile from './front-profile.json';
const [jointX]=frontProfile.junctionAndBend;

// Both upper flange ends stop at the first straight, full-width section
// of the CAD blank. Keep the earlier dogleg, morph its last section into
// the exact top and bottom rounds of the new extrusion.
function terminateFlange(T,g) {
  const p=g.attributes.position,out=[];
  const v=new T.Vector3();
  for(let i=0;i<p.count;i+=3) {
    if(Math.max(p.getZ(i),p.getZ(i+1),p.getZ(i+2))>39.101)continue;
    for(let k=i;k<i+3;k++) {
      v.fromBufferAttribute(p,k);
      if(v.z>26.79) {
        const x=Math.abs(v.x),s=Math.sign(v.x);
        const fade=T.MathUtils.smoothstep(v.z,26.8,39.1);
        const blend=(a,b)=>a+(b-a)*fade;
        if(x<=145) {
          v.x=blend(v.x,s*(v.y>2.48?jointX+.098:jointX));
          if(v.y>2.44&&v.y<2.48)v.y=blend(v.y,2.492);
          if(v.z>39.09&&v.y< -1.8)v.y=-1.89;
        }else{
          const isTop=v.y>0;
          const a=isTop? (v.y>2.55?90:v.y>2.24?60:v.y>2.1?30:0)
                    : (x<147?90:x<147.24?60:x<147.32?30:0);
          const theta=a*Math.PI/180;
          if(isTop){
            v.x=blend(v.x,s*(147.135+.205*Math.cos(theta)));
            v.y=blend(v.y,2.385+.205*Math.sin(theta));
          }else if(v.z>39.09){
            // The lower edge of the return meets the CAD part squarely.
            v.x=s*(a===90?147.135:147.34);
            v.y=a===0?-1.685:a===30?-1.815:-1.89;
          }else if(a===0)v.x=blend(v.x,s*147.34);
        }
      }
      out.push(v.x,v.y,v.z);
    }
  }
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute(out,3));
  geometry.computeVertexNormals();
  smoothFillets(geometry);
  return geometry;
}

// Join each remaining span to the actual edge chain from the CAD part.
// Starting at the inner bottom vertex, traverse the section in +YZ order.
const cutX=125.65;
function profile(position,x,wing) {
  const unique=new Map();
  for(let i=0;i<position.count;i++) {
    if(Math.abs(position.getX(i)-x)>.0002)continue;
    const y=position.getY(i),z=position.getZ(i);
    unique.set(y+','+z,[y,z]);
  }
  const p=[...unique.values()];
  if(!p.length)throw Error('No cross section at '+x);
  const angle=([y,z])=>Math.atan2(z-(wing?53.4:58.25),y-(wing?1.:Math.abs(x)<124?-.44:.7));
  p.sort((a,b)=>angle(a)-angle(b));
  const start=p.reduce((a,b)=>b[1]<a[1]||b[1]===a[1]&&b[0]<a[0]?b:a);
  const k=p.indexOf(start);
  return [...p.slice(k),...p.slice(0,k)];
}

function stations(p,cad) {
  const split=[0,1,cad?p.length-2:p.length-4,cad?p.length-1:p.length-3,p.length];
  // Normalized arclength along each edge avoids slivers where the density
  // of a CAD fillet is higher than that of the original formed section.
  const path=[...p,p[0]],t=[0];
  for(let s=0;s<split.length-1;s++){
    const from=split[s],to=split[s+1];
    let u=0;
    for(let i=from+1;i<=to;i++){
      u+=Math.hypot(path[i][0]-path[i-1][0],path[i][1]-path[i-1][1]);
      t[i]=u;
    }
    for(let i=from+1;i<=to;i++)t[i]=s+t[i]/u;
  }
  return {t,path};
}

// Fit the upper wing between the new CAD crest and the common corner
// section. Keep the station at 119.16 to join the end of the transition.
function wingProfile(T,g) {
  const [kneeX,lipY,lipZ]=frontProfile.dogleg;
  const p=g.attributes.position;
  for(let i=0;i<p.count;i++) {
    const x=Math.abs(p.getX(i)), y=p.getY(i), z=p.getZ(i);
    if (x>119.161) continue;
    const blend=T.MathUtils.smoothstep(x,116.25,119.16);
    const knee=T.MathUtils.smoothstep(x,95.72,116.25)*(1-blend);
    const zMax=x<95.65?58.51:x<117?58.53:x<118?58.32:x<119?57.37:57.08;
    const yd=x<95.65?-.25:0;
    const yz=[[-.24,49.89],[1.95+yd,49.89],[2.32+yd,50.12],[2.52+yd,50.48],
      [2.62+yd,50.48+(zMax-50.48)*.44],[2.55+yd,zMax-.95],
      [2.45+yd,zMax-.42],[2.19+yd,zMax],[.30,zMax],[.02,zMax-.20],[-.24,zMax-.70]];
    const j=yz.findIndex(([u,v])=>Math.abs(u-y)<.0001&&Math.abs(v-z)<.0001);
    if (j<0) throw Error('Incompatible front wing profile');
    const edge=lipZ+zMax-58.53;
    const fitted=[...yz.slice(0,4),[2.62+yd,53.86],[lipY+.34+yd,edge-.34],
      [lipY+.21+yd,edge-.16],[lipY+yd,edge],[.30,edge],[.02,edge-.20],[-.24,edge-.70]];
    const [u,v]=fitted[j];
    p.setXYZ(i,Math.sign(p.getX(i))*(x+knee*(kneeX-116.25)),u+(y-u)*blend,v+(z-v)*blend);
  }
  return g;
}

function transition(T,g,wing,ends) {
  if (wing)g=wingProfile(T,g.clone());
  const p=g.attributes.position,out=[],limit=wing?119.16:122.85;
  for(let i=0;i<p.count;i+=3){
    if([i,i+1,i+2].some(k=>Math.abs(p.getX(k))>limit+.001))continue;
    for(let k=i;k<i+3;k++)out.push(p.getX(k),p.getY(k),p.getZ(k));
  }
  for(const s of [1,-1]){
    if(wing&&s*p.getX(0)<0)continue;
    const name=(s>0?'Right ':'Left ')+(wing?'crown end wing':'rolled apron shoulder');
    const cad=ends.find(o=>o.name===name).geometry.attributes.position;
    const a=stations(profile(p,s*limit,wing),false),b=stations(profile(cad,s*cutX,wing),true);
    const mix=(p,q,t)=>p+(q-p)*t;
    const sample=(ring,u)=>{
      const k=ring.t.findIndex(t=>t>=u);
      if(k===0)return ring.path[0];
      const v=(u-ring.t[k-1])/(ring.t[k]-ring.t[k-1]);
      return ring.path[k-1].map((x,i)=>mix(x,ring.path[k][i],v));
    };
    const knots=[...new Set([...a.t,...b.t])].sort((m,n)=>m-n);
    const triangle=(a,b,c)=>s>0?out.push(...a,...b,...c):out.push(...c,...b,...a);
    let prev;
    for(const k of [0,.12,.28,.50,.72,.88,1]){
      const f=k*k*(3-2*k);
      const next=knots.map(u=>{
        const [ya,za]=sample(a,u),[yb,zb]=sample(b,u);
        return [s*mix(limit,cutX,k),mix(ya,yb,f),mix(za,zb,f)];
      });
      if(prev)for(let j=1;j<next.length;j++){
        triangle(prev[j-1],prev[j],next[j-1]);
        triangle(next[j-1],prev[j],next[j]);
      }
      prev=next;
    }
  }
  const shape=new T.BufferGeometry();
  shape.setAttribute('position',new T.Float32BufferAttribute(out,3));
  shape.computeVertexNormals();smoothFillets(shape);
  return shape;
}

export function meetFront(T,board,old,fresh) {
  if(!fresh.some(m=>m.name==='Right rolled apron shoulder'))return;
  for(const part of board.children){
    const name=part.name;
    if(!/sculpted upper flange|end wing|apron shoulder|Tongue below the joint|Rolled half-lap|Continuous recessed seat beneath/.test(name))continue;
    old.push(part);
    if(/Tongue below|Rolled half-lap/.test(name))continue;
    const m=part.clone();
    if(name.includes('sculpted upper flange')){
      m.geometry=terminateFlange(T,part.geometry);
    }else if(name.includes('Continuous recessed seat')){
      m.geometry=part.geometry.clone().scale((cutX-.11)/144.55,1,1);
      m.position.x*=(cutX-.11)/144.55;
    }else{
      m.geometry=transition(T,part.geometry,name.startsWith('Stepped end wing'),fresh);
    }
    m.geometry.computeBoundingBox();m.geometry.computeBoundingSphere();
    fresh.push(m);
  }
}
