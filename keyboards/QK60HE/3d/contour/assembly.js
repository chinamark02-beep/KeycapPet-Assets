import {buildQK60HE as buildPrevious} from '../hybrid/assembly.js';
import {shadeFront} from './contact.js';
import {rearDatum} from './rear-datum.js';
import solids from './solids.json';
import {meetFront} from './front-joint.js';
import {meetRearReturn} from './rear-return.js';

function array(src,Type) {
  const bytes=Uint8Array.from(atob(src),c=>c.charCodeAt(0));
  return new Type(bytes.buffer);
}


// SS-AO sees only the visible triangle. Account for the restricted sky
// within each deep milled cut at fragment resolution, including long spans.
function pocketFinish(prior) {
  const mat=prior.clone();
  mat.vertexColors=false;
  mat.customProgramCacheKey=()=>prior.customProgramCacheKey()+'-apron-depth-v2';
  mat.onBeforeCompile=function(shader,r) {
    prior.onBeforeCompile.call(this,shader,r);
    shader.vertexShader='varying vec3 localPoint;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>', '#include <begin_vertex>\nlocalPoint = position;');
    shader.fragmentShader='varying vec3 localPoint;\n'+shader.fragmentShader.replace(
      '#include <opaque_fragment>', `float x=abs(localPoint.x), d=max(0.,60.11-localPoint.z);
       bool slot=x<112.45 && abs(localPoint.y+7.33)<1.62;
       bool endPocket=x>120. && x<142. && localPoint.y<-3.4 && localPoint.y>-11.49;
       if(slot || endPocket) {
         float falloff=slot ? .13+1.3*smoothstep(.12,.52,d) : .19+.46*smoothstep(2.4,5.4,d);
         float access=exp(-falloff*d);
         outgoingLight*=mix(vec3(.068,.027,.036),vec3(1.),access);
       }
       #include <opaque_fragment>`);
  };
  return mat;
}

function hardware(T,board,old) {
  const list=[];
  for(const part of board.children) {
    if(!/turned dome|polished broach|tapered seat|shadow within recessed drive|shadow around shank/.test(part.name)) continue;
    part.geometry.computeBoundingBox();part.updateMatrix();
    const box=part.geometry.boundingBox.clone().applyMatrix4(part.matrix);
    if(box.min.z<50) continue;
    old.push(part);
    if(part.name.includes('tapered seat')) continue;
    const upper=box.max.y>-7, sign=part.name.startsWith('Left')?-1:1;
    const z0=(upper?57.092:56.55)-57;
    const m=part.clone();
    m.position.x+=sign*(146.86-146.33+z0*.285951);
    m.position.z+=56.543-57-z0*.958244;
    m.position.y+=upper?-.245:.001;
    list.push(m);
  }
  return list;
}

// Regenerate the left shoulder on the developed blank. Complete the rise
// before turning onto the side wall, so the bevel never crosses a steep ramp.
import {buildRearCasting} from '../model/rear-corners.js';
import {seatSideWalls} from '../model/front-corners.js';
function blendOuterKnee(T,board,old) {
  const bridge=board.children.find(m=>m.name.startsWith('Rear bridge and both'));
  const group=new T.Group();
  function contour(T,points,r) {
    const s=new T.Shape();
    // Taper ends at the deck height on each side of the transverse split.
    // The bevel on the folded casting adds 0.22 above the outline.
    points=points.map(([u,y])=>Math.abs(u)>178.95 && y>2 && y<2.7?[u,2.37]:[u,y]);
    if(points.some(([u])=>u===-141.1)&&points.some(([u])=>u===-75||u===-79)){
      const start=points.findIndex(([u])=>u===-141.1);
      const span=Array.from({length:14},(_,i)=>[-133.4-i*.55,2.43]);
      points=[...points.slice(0,start),...span,...points.slice(start)];
      points=points.map(([u,h])=>u<=-133.4&&u>=-151.11&&h>2?
        [u,2.43+2.25*T.MathUtils.smoothstep(-u,133.4,142.9)]:[u,h]);
    }
    const corners=points.map(([x,y],i)=>{
      const prev=points[(i+points.length-1)%points.length],next=points[(i+1)%points.length];
      const d0=Math.hypot(prev[0]-x,prev[1]-y),d1=Math.hypot(next[0]-x,next[1]-y);
      const step=Math.min(r,d0*.42,d1*.42);
      return [[x+(prev[0]-x)*step/d0,y+(prev[1]-y)*step/d0],x,y,
              [x+(next[0]-x)*step/d1,y+(next[1]-y)*step/d1]];
    });
    for(const [[x0,y0],x,y,end] of corners) {
      if(s.curves.length)s.lineTo(x0,y0);else s.moveTo(x0,y0);
      s.quadraticCurveTo(x,y,...end);
    }
    s.closePath();
    return s;
  }
  const rounded=(T,x,y,w,h,r)=>contour(T,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]],r);
  buildRearCasting(T,group,{rounded},contour,bridge.material);
  seatSideWalls(T,group);
  old.push(bridge);
  return group.children[0];
}

export async function buildQK60HE(T,board){
  const model=await buildPrevious(T,board);
  const previous=model.setVersion;
  previous('A');
  const added=name=>/crown end wing|rolled apron shoulder|sculpted upper flange extension/.test(name);
  const replaced=new Set([...solids.parts.map(p=>p.name).filter(n=>!added(n)),...solids.drop]);
  const old=[];
  board.traverse(m=>{if(m.isMesh&&replaced.has(m.name))old.push(m);});
  for(const name of replaced) if(!old.some(m=>m.name===name)) throw Error('Missing source part '+name);
  const fresh=solids.parts.map(({name,source,xyz,normal,index})=>{
    const prior=added(name)?board.children.find(m=>m.name.startsWith('Stepped end wing')):old.find(m=>m.name===name);
    let material=prior.material;
    if(name.startsWith('Front wall,'))material=pocketFinish(material);
    if(name.includes('inset behind triangular port')) {
      material=new T.MeshStandardMaterial({color:'#d6e1d5',roughness:.78});
    }
    if(name.startsWith('Rounded deeper throat')) {
      material=material.clone();
      material.color.multiplyScalar(.69);
      material.onBeforeCompile=prior.material.onBeforeCompile;
      material.customProgramCacheKey=prior.material.customProgramCacheKey;
    }
    if(Array.isArray(material))throw Error('Expected single finish for '+name);
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.BufferAttribute(array(xyz,Float32Array),3));
    g.setAttribute('normal',new T.BufferAttribute(array(normal,Float32Array),3));
    g.setIndex(new T.BufferAttribute(array(index,Uint32Array),1));
    if(material.vertexColors && !g.hasAttribute('color'))throw Error('Missing color for '+name);
    const obj=new T.Mesh(g,material);
    obj.name=name;
    obj.userData={...prior.userData};
    obj.userData.cad=source;
    obj.castShadow=prior.castShadow;
    obj.receiveShadow=prior.receiveShadow;
    g.computeBoundingSphere();
    return obj;
  });
  if(solids.parts.some(p=>p.source==='cheeks'))fresh.push(...hardware(T,board,old));
  meetFront(T,board,old,fresh);
  meetRearReturn(T,board,old,fresh);
  fresh.push(blendOuterKnee(T,board,old));
  shadeFront(fresh);
  const seat=rearDatum(T,board,old,fresh);
  const parents=new Map(old.map(p=>[p,p.parent]));
  const order=new Map([...new Set(parents.values())].map(parent=>[parent,new Map(parent.children.map((c,i)=>[c,i]))]));
  model.setVersion=v=>{
    if(!['A','B','C'].includes(v))throw Error('Invalid version');
    if(v===model.version)return;
    if(model.version==='B')previous('A');
    seat(v==='C');
    if(v==='C') {
      for(const part of old)part.removeFromParent();
      board.add(...fresh);
    }else{
      board.remove(...fresh);
      for(const part of old)parents.get(part).add(part);
      for(const [parent,original] of order)parent.children.sort((a,b)=>original.get(a)-original.get(b));
    }

    if(v==='B') {model.version='A';previous('B');}
    board.updateMatrixWorld(true);
    model.version=v;
  };
  model.setVersion('C');
  return model;
}
