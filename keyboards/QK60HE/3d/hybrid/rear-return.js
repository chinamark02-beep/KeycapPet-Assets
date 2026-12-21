import {smoothFillets} from '../model/surface.js';

// Recover the measured section at each X station, including the existing
// rolled outer arris. Only the inside of the right return changes.
function sections(position) {
  const rows=new Map();
  for(let i=0;i<position.count;i++){
    const x=position.getX(i), y=position.getY(i), z=position.getZ(i);
    if(x<136.79)continue;
    if(!rows.has(x))rows.set(x,new Map());
    rows.get(x).set(z+','+y,[x,y,z]);
  }
  return [...rows].sort(([a],[b])=>a-b).map(([,row])=>
    [...row.values()].sort((a,b)=>a[2]-b[2]||a[1]-b[1]));
}

function returnSurface(T,geometry){
  const p=geometry.attributes.position, rings=sections(p);
  if(rings.length<3||rings.some(row=>row.length!==28))
    throw Error('Rear return section changed');
  const vertices=[],end=rings.at(-1)[0][0];
  for(let i=0;i<p.count;i+=3){
    const xs=[0,1,2].map(k=>p.getX(i+k));
    if(Math.max(...xs)>136.81&&Math.min(...xs)<end)continue;
    for(let j=i;j<i+3;j++)vertices.push(p.getX(j),p.getY(j),p.getZ(j));
  }
  const mix=(a,b,t)=>a+(b-a)*t;
  const smooth=T.MathUtils.smoothstep;
  function patch(a,b,t){
    const row=a.map((v,k)=>v.map((s,i)=>mix(s,b[k][i],t)));
    const x=row[0][0];
    if(x<=136.81||x>=end-.00001)return row;
    // Roll the lower shelf around the keycap before its front edge meets
    // the side wall. Preserve the machined narrow bevel on the open end.
    const lip=-46.02+1.37*(1+Math.tanh(2.35*(x-143.01)))+.58*smooth(x,143.75,144.90);
    const fade=smooth(x,136.81,139)*(1-smooth(x,144.76,end));
    const top=row[20][1], z0=row[20][2];
    for(let i=21;i<=27;i++){
      const z=i<24 ? z0+[.33,2.02,2.33][i-21] : lip-[1.28,.36,.04,0][i-24];
      const rise=smooth(x,141.68+.95*smooth(z,-48,-45.4),144.85);
      const roll=smooth(x,142.7,143.45)*(1-smooth(x,144.4,144.84));
      const h=i===21?top-.07*(1-rise):
        i===27?-1.15:mix([1.26,1.1,1.1,1.02,.7][i-22],top,rise)
          -roll*rise*(i===26?.57:i===25?.12:0);
      row[i][1]=mix(row[i][1],h,fade);
      row[i][2]=mix(row[i][2],z,fade);
    }
    return row;
  }
  // Divide the sloping bands in both directions. Long thin triangles
  // across a twist otherwise expose their diagonals in grazing light.
  function band(row,k,interior) {
    const a=row[k],b=row[(k+1)%row.length];
    const count=interior?({21:16,23:22,24:7,25:5}[k]??1):1;
    const result=[a];
    for(let i=1;i<count;i++){
      const t=i/count,u=k===25?smooth(a[0],142.65,143.42)*(1-smooth(a[0],144.39,144.77)):0;
      result.push(a.map((v,j)=>mix(v,b[j],j===0?t:mix(t,j===1?1-Math.cos(t*Math.PI/2):Math.sin(t*Math.PI/2),u))));
    }
    result.push(b);
    return result;
  }
  let prev=rings[0];
  for(let i=1;i<rings.length;i++){
    const left=rings[i-1],right=rings[i];
    const steps=Math.ceil((right[0][0]-left[0][0])/.09);
    for(let j=1;j<=steps;j++){
      const row=patch(left,right,j/steps);
      for(let k=0;k<row.length;k++){
        const a=band(prev,k,prev!==rings[0]);
        const b=band(row,k,i!==rings.length-1||j!==steps);
        let u=0,v=0;
        while(u<a.length-1||v<b.length-1){
          const p=a[u],q=b[v];
          if((u+1)*b.length<=(v+1)*a.length&&u<a.length-1||v===b.length-1){
            vertices.push(...p,...a[++u],...q);
          }else{
            vertices.push(...q,...p,...b[++v]);
          }
        }
      }
      prev=row;
    }
  }
  const out=new T.BufferGeometry();
  out.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  out.computeVertexNormals();
  smoothFillets(out);
  out.computeBoundingBox();
  out.computeBoundingSphere();
  return out;
}

export function meetRearReturn(T,board,old,fresh){
  const crown=board.children.find(m=>m.name.startsWith('Rear crown, radiused right-hand'));
  if(!crown)throw Error('Missing Rear crown');
  const replacement=crown.clone();
  replacement.geometry=returnSurface(T,crown.geometry);
  old.push(crown);
  fresh.push(replacement);
}
