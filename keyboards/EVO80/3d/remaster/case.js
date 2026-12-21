import { finishes } from './anodized.js';

// EVO80 Anodized Scarlet exterior. All dimensions are in millimetres.
// Published dimensions are 357 x 136.4, 18 mm front height, 7 degree rake.
// Apertures use the owner's ANSI F13 VIA layout. Small radii, seam heights and
// underside relief are estimates fitted to the official Scarlet product image.
export function buildCase(THREE, scene) {
  const body = new THREE.Group();
  body.name = "EVO80 · Anodized Scarlet";
  scene.add(body);
  const width = 357, depth = 136.4;
  const angle = THREE.MathUtils.degToRad(7);
  const deck = z => 18 + (depth / 2 - z) * Math.tan(angle);
  const px = x => (x - 679) * 19.05 / 72;
  const pz = y => (y - 239.5) * 19.05 / 70 * Math.cos(angle);
  const v = (x, z) => new THREE.Vector2(x, z);
  const at = (xy, y) => new THREE.Vector3(xy.x, y, xy.y);
  const xyz = (vertices, y) => vertices.map(p => at(p, typeof y === "function" ? y(p) : y));

  const { red,redCut,shadowRed,shadow,plate,brass,champagne,weight,rubber,nickel,black,lens,tinyLens,
          deckFinish,recessFinish,insert,recess } = finishes(THREE);

  function surface(name, vertices, indices, mat) {
    const positions = [], uv = [];
    for (const p of vertices) {
      positions.push(p.x, p.y, p.z);
      if(mat===insert)uv.push(p.x/16,p.z/16);
      else uv.push((p.x + .54 * p.z) / 18, (p.z + p.y * .79) / 18);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geometry.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    geometry.setIndex(indices);
    geometry.computeVertexNormals();
    const mesh = new THREE.Mesh(geometry, mat);
    mesh.name = name;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    body.add(mesh);
    return mesh;
  }
  function face(name, outer, holes, y, mat, up = true) {
    const all = outer.concat(...holes);
    const triangles = THREE.ShapeUtils.triangulateShape(outer, holes);
    const indices = [];
    for (const [a, b, c] of triangles) {
      const positive = (all[b].x - all[a].x) * (all[c].y - all[a].y)
                     - (all[b].y - all[a].y) * (all[c].x - all[a].x) > 0;
      indices.push(a, ...(positive === up ? [c, b] : [b, c]));
    }
    return surface(name, xyz(all, y), indices, mat);
  }
  // Lower and upper loops run clockwise as seen from above. Inward walls use flip.
  function bridge(name, lower, upper, mat, flip = false, skip = null) {
    const points = lower.concat(upper), indices = [], n = lower.length;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      if (skip && skip(i, j)) continue;
      const pair = [i, i + n, j, j, i + n, j + n];
      if (flip) pair.reverse();
      indices.push(...pair);
    }
    if(skip){
      const used=[...new Set(indices)];
      const remap=new Map(used.map((id,i)=>[id,i]));
      return surface(name,used.map(i=>points[i]),indices.map(i=>remap.get(i)),mat);
    }
    return surface(name, points, indices, mat);
  }

  // A rounded polygon with matching vertex counts at each bevel ring.
  function roundPolygon(corners, radius, steps = 6) {
    const outline = [];
    for (let i = 0; i < corners.length; i++) {
      const p = corners[i], prev = corners[(i + corners.length - 1) % corners.length];
      const next = corners[(i + 1) % corners.length];
      const a = prev.clone().sub(p), b = next.clone().sub(p);
      const r = Math.min(Array.isArray(radius) ? radius[i] : radius, a.length() * .46, b.length() * .46);
      const start = p.clone().add(a.normalize().multiplyScalar(r));
      const end = p.clone().add(b.normalize().multiplyScalar(r));
      for (let s = 0; s <= steps; s++) {
        const t = s / steps;
        outline.push(start.clone().multiplyScalar((1-t)**2)
          .addScaledVector(p, 2*t*(1-t)).addScaledVector(end, t*t));
      }
    }
    return outline;
  }
  function rect(x0, z0, x1, z1, radius) {
    return roundPolygon([v(x0,z0), v(x1,z0), v(x1,z1), v(x0,z1)], radius);
  }

  const outer = inset => {
    const x = width / 2 - inset, z = depth / 2 - inset;
    const corners = rect(-x, -z, x, z, 3.55 - Math.min(inset, 2));
    const loop = [];
    for (let i=0; i<corners.length; i++) {
      const a = corners[i], b = corners[(i+1) % corners.length];
      loop.push(a);
      if (a.distanceTo(b) < 15) continue;
      // Sampling fixed fractions keeps top and bottom rings aligned. The exact
      // USB cutout boundaries only occur on the central span of the rear wall.
      const alongWidth=Math.abs(a.x-b.x)>100;
      const segments=alongWidth?80:140;
      const fractions=Array.from({length:segments-1},(_,s)=>(s+1)/segments);
      if(alongWidth){
        // The matching flange and casting rings gain local resolution at
        // the USB arch. Avoid tessellating the entire long face at this size.
        for(let s=-22;s<=22;s++)if(s)fractions.push(.5+s/840);
      }
      for(const t of [...new Set(fractions)].sort((a,b)=>a-b))loop.push(a.clone().lerp(b,t));
    }
    return loop;
  };
  const dY = delta => p => deck(p.y) + delta;
  const perimeter=outer(0);
  const cs=Math.cos(angle), sn=Math.sin(angle);
  const flange=19.0, bottomY=1.62, frontOfWeight=13.3, wedgeSlope=.0985;
  // A section normal to the tilted deck can be directly compared to EVOWORKS'
  // aligned side view. The back edge of the vertical upper band is the rearmost
  // point. Deck-edge projection stays inside the 136.4 mm external envelope.
  const deckZ = z => z+(depth/2-z)/depth*flange*sn;

  const baseY = p => bottomY + Math.max(0,frontOfWeight-p.y)*wedgeSlope;
  const ease = THREE.MathUtils.smoothstep;
  const flare = x => 1-ease(Math.abs(x),5.1,8.05);
  const notch = p => 2.55*flare(p.x)*(1-ease(p.y,-60,-54));
  const undersideY = p => baseY(p)+notch(p);
  const station = perimeter.map(p=>{
    // The deeply relieved side finishes in a short, curved return beside the
    // front corner of the weight. The forward half only has a narrow edge roll.
    const tail=THREE.MathUtils.clamp((p.y-9.8)/(20.35-9.8),0,1);
    const backCut=Math.sqrt(1-tail*tail);
    const dx=-p.x/(width/2)*(1.36+8.51*backCut);
    const dz=(p.y<0 ? 7.9*ease(-p.y,56,depth/2) : -1.36*ease(p.y,56,depth/2));
    const z0=deckZ(p.y)+dz*cs;
    const h=deck(z0);
    const qFlat=(h-bottomY)/cs;
    const qBottom=z0-qFlat*sn<frontOfWeight
      ? (h-bottomY-(frontOfWeight-z0)*wedgeSlope)/(cs+sn*wedgeSlope) : qFlat;
    // Side photographs show the top lip sweeping *down* into the lower
    // margin at the toe. In plan the same blend ends about 65% from the rear.
    const qLip=THREE.MathUtils.lerp(qBottom-.47,Math.min(flange,qBottom-.47),backCut);
    return {p,dx,dz,qBottom,qLip};
  });
  function shoulderPoint(st,inset,drop){
    const {p,dx,dz}=st, x=p.x+inset*dx, u=deckZ(p.y)+inset*dz*cs;
    const z=u-drop*sn;
    return new THREE.Vector3(x,deck(u)-drop*cs+notch(v(x,z))*Math.max(0,(drop-st.qLip)/(st.qBottom-st.qLip)),z);
  }
  // Digitized side outline. Coordinates are normalized offset and descent.
  // A smooth length-parameterized spline preserves the flat lip, tight inside
  // curve and near-vertical tangent without introducing shading seams per strip.
  const profile=new THREE.CatmullRomCurve3([[0,0],[.105,.012],[.14,.052],
    [.63,.158],[.815,.316],[.925,.526],[.979,.737],[1,1]].map(([x,y])=>new THREE.Vector3(x,y,0)));
  // Bound the interpolated limits at both seating tangencies.
  // An offset is taken perpendicular to each local tangent. Scaling would make
  // a 300 mm edge lose several times as much metal as the edge alongside it.
  function inset(loop, amount) {
    return loop.map((p,i)=>{
      const prev=loop[(i+loop.length-1)%loop.length],next=loop[(i+1)%loop.length];
      const a=p.clone().sub(prev).normalize(),b=next.clone().sub(p).normalize();
      const t=a.clone().add(b).normalize();
      return p.clone().addScaledVector(v(-t.y,t.x),amount/Math.max(.42,t.dot(a)));
    });
  }
  function ringNormals(mesh,rings,invert=false){
    const n=rings[0].length, normal=mesh.geometry.attributes.normal;
    for(let j=0;j<rings.length;j++)for(let i=0;i<n;i++){
      const here=rings[j][i],row=rings[j];
      const bisect=(a,b)=>here.clone().sub(a).normalize().add(b.clone().sub(here).normalize()).normalize();
      const t=bisect(row[(i+n-1)%n],row[(i+1)%n]);
      const a=bisect(rings[Math.max(j-1,0)][i],rings[Math.min(j+1,rings.length-1)][i]);
      const q=a.cross(t).normalize().multiplyScalar(invert?-1:1);
      normal.setXYZ(j*n+i,q.x,q.y,q.z);
    }
  }
  const section=profile.getSpacedPoints(42);
  for(const pt of section){pt.x=THREE.MathUtils.clamp(pt.x,0,1);pt.y=THREE.MathUtils.clamp(pt.y,0,1);}
  function loft(name,rings,mat,flip=false){
    const n=rings[0].length, triangles=[];
    for(let r=0;r+1<rings.length;r++)for(let i=0;i<n;i++){
      const a=r*n+i,b=r*n+(i+1)%n;
      triangles.push(a,a+n,b,b,a+n,b+n);
    }
    if(flip)triangles.reverse();
    const mesh=surface(name,rings.flat(),triangles,mat);
    ringNormals(mesh,rings,flip);
    return mesh;
  }
  // A narrow return turns back beneath the flank. The rear scallop and
  // forward underside use the same gasket edge all the way around.
  const seam=station.map(st=>shoulderPoint(st,0,st.qLip));
  function rim(insetMM,drop){
    return outer(insetMM).map((p,i)=>{
      const u=deckZ(p.y),d=station[i].qLip+drop;
      return new THREE.Vector3(p.x,deck(u)-d*cs,u-d*sn);
    });
  }
  const upperRim=rim(.75,.14), gasket=rim(.85,-.05), lowerRim=rim(1.03,.17);
  loft("Case | turned under lip",[upperRim,rim(.23,.145),rim(.09,.114),rim(.02,.055),seam],red);
  loft("Case | perimeter joint",[lowerRim,gasket,upperRim],shadowRed);
  const shoulderRings=section.slice().reverse().map(t=>station.map((st,i)=>{
    const b=shoulderPoint(st,t.x,THREE.MathUtils.lerp(st.qLip+.17,st.qBottom,t.y));
    const a=shoulderPoint(st,0,st.qLip+.17);
    const point=b.addScaledVector(lowerRim[i].clone().sub(a),1-t.x);
    if(t.y===1)point.y=undersideY(v(point.x,point.z));
    return point;
  }));
  loft("Case | scooped shoulder",shoulderRings,red);
  const lower=shoulderRings[0].map(q=>v(q.x,q.z));
  const radius=.64;
  const roll=Array.from({length:9},(_,i)=>{
    const t=i*Math.PI/16,drop=radius*(1-Math.sin(t));
    return outer(radius*(1-Math.cos(t))).map(p=>{
      const u=deckZ(p.y);
      return new THREE.Vector3(p.x,deck(u)-drop*cs,u-drop*sn);
    });
  });
  const top=roll.at(-1).map(p=>v(p.x,p.z));
  loft("Upper case | raked rear wall and flanks",[seam,roll[0]],red);
  loft("Upper case | continuous polished roll",roll,redCut);
  const ap=(x0,y0,x1,y1,r=.84)=>rect(px(x0)-.16,pz(y0)-.16,px(x1)+.16,pz(y1)+.16,r);
  const holes = [[22,21,94,91],[112,21,400,91],[418,21,706,91],[724,21,1012,91],
    [1030,21,1102,91],[1120,21,1336,91],[22,108,1102,458],[1120,108,1336,270,[.84,.84,2.6,2.6]]].map(b=>ap(...b));
  const arrows = [[1120,388],[1192,388],[1192,318],[1264,318],
                  [1264,388],[1336,388],[1336,458],[1120,458]];
  holes.push(inset(roundPolygon(arrows.map(([x,y])=>v(px(x),pz(y))),.76),-.16));
  const rims=holes.map(h=>inset(h,-.18));
  face("Scarlet top case | sculpted deck",top,rims,dY(0),deckFinish);
  function depthRing(loop,d){
    return loop.map(p=>new THREE.Vector3(p.x,deck(p.y)-cs*d,p.y-sn*d));
  }
  for(const [i,h] of holes.entries()){
    const mouth=depthRing(h,.19),floor=depthRing(h,7);
    loft("Aperture "+i+" | polished break",[mouth,depthRing(inset(h,-.045),.07),depthRing(rims[i],0)],redCut,true);
    loft("Aperture "+i+" | wall on switch axis",[floor,mouth],recessFinish,true);
    face("Plate "+i,floor.map(t=>v(t.x,t.z)),[],dY(-7/cs),plate);
  }

  // Two separately faceted inserts are seated in a low pocket. The curved
  // diagonal divider is the exposed carrier, as seen between the two islands.
  const bx=px(1120), bz=pz(248), badgeW=px(1336)-bx, badgeD=pz(270)-bz;
  const local=(x,z)=>v(bx+x,bz+z);
  const badgeLoop=(start,segments)=>shapeLoop(start,segments).map(p=>local(p.x,p.y));
  const carrier=rect(bx+.08,bz+.10,bx+badgeW-.08,bz+badgeD-.08,[.44,.44,2.5,2.5]);
  const carrierBed=inset(carrier,.16);
  loft("Indicator | support",[depthRing(carrier,7),depthRing(carrier,.43)],shadow);
  loft("Indicator | carrier rim",[depthRing(carrier,.43),depthRing(carrierBed,.265)],champagne);
  face("Indicator | recessed carrier",carrierBed,[],dY(-.265/cs),recess);
  const left=badgeLoop([.64,.77],[
    [.64,.58,.74,.53,.89,.53],[28.1,.53],
    [32.55,.53,33.65,.9,36.73,2.36],[42.09,4.84],
    [42.53,5.02,42.48,5.43,42.09,5.43],[2.71,5.43],
    [1.44,5.43,.64,4.63,.64,3.54],[.64,.77]]);
  const right=badgeLoop([37.07,.53],[
    [55.95,.53],[56.43,.53,56.52,.60,56.52,1.00],[56.52,3.32],
    [56.52,4.77,55.55,5.43,54.17,5.43],[49.78,5.43],
    [47.17,5.43,45.78,5.08,43.95,4.17],[36.86,1.04],
    [36.41,.88,36.48,.53,37.07,.53]]);
  function capsule(x1,x2,z,r) {
    return Array.from({length:50},(_,i)=>{
      const a=(-.5+i%25/24+(i>=25?1:0))*Math.PI;
      return local((i>=25?x1:x2)+Math.cos(a)*r,z+Math.sin(a)*r);
    });
  }
  const bar=capsule(4.68,13.78,3.00,.765);
  // Four round locating scallops belong to the metal bore. The separate
  // diffuser remains circular, as seen in the Scarlet navigation close-up.
  const statusRing=(radius,earRadius=0)=>Array.from({length:256},(_,i)=>{
    const a=i*Math.PI/128;
    const delta=a%(Math.PI/2)-Math.PI/4;
    const across=1.59*Math.sin(delta);
    const lobe=1.59*Math.cos(delta)+Math.sqrt(Math.max(0,earRadius**2-across**2));
    const r=Math.abs(across)<earRadius ? Math.max(radius,lobe) : radius;
    return local(51.22+r*Math.cos(a),3.055+r*Math.sin(a));
  });
  const light=statusRing(1.66,.36);
  for(const [name,outline,window,diffuser] of [['bar',left,bar,lens],['icon',right,light,tinyLens]]){
    const upper=inset(outline,.089);
    const hole=name==='icon'?statusRing(1.753,.453):inset(window,-.093);
    const core=name==='icon'?statusRing(1.585):inset(window,.098);
    loft("Indicator | "+name+" edge",[depthRing(outline,.265),depthRing(outline,.02)],brass);
    loft("Indicator | "+name+" bevel",[depthRing(outline,.02),depthRing(upper,-.071)],champagne);
    face("Indicator | "+name+" field",upper,[hole],dY(.071/cs),insert);
    loft("Indicator | "+name+" bore",[depthRing(window,.18),depthRing(window,.019)],shadow,true);
    loft("Indicator | "+name+" aperture",[depthRing(window,.019),depthRing(hole,-.071)],brass,true);
    face("Indicator | "+name+" perimeter",window,[core],dY(-.18/cs),shadow);
    face("Indicator | "+name+" recessed lens",core,[],dY(-.18/cs),diffuser);
  }

  // Clip the skin at changes of section. The red casting clears the upper
  // half of the USB surround; the weight mates with the same shallow arch.
  function clipped(loop,axis,limit,sign) {
    const result=[];
    for(let i=0;i<loop.length;i++){
      const a=loop[i],b=loop[(i+1)%loop.length];
      const da=(a[axis]-limit)*sign, db=(b[axis]-limit)*sign;
      if(da>=0)result.push(a);
      if(da*db<0)result.push(a.clone().lerp(b,da/(da-db)));
    }
    return result;
  }
  const slices=[[-70,-60],[-60,-54],[-54,frontOfWeight],[frontOfWeight,70]];
  for(const [start,end] of slices){
    const band=clipped(clipped(lower,'y',start,1),'y',end,-1);
    const stops=end<=-54?[-180,-8.05,-7,-6,-5.1,5.1,6,7,8.05,180]:[-180,180];
    for(let i=1;i<stops.length;i++){
      const patch=clipped(clipped(band,'x',stops[i-1],1),'x',stops[i],-1);
      if(patch.length>=3)face("Underside · anodized casting",patch,[],undersideY,red,false);
    }
  }
  const rearZ=-60.85;
  const rearWeight=[];
  // The straight back shares the socket datum. At the front the return is
  // tangent to both the long edge and the short sides of the carrier.
  const outline=roundPolygon([v(-166.7,rearZ),v(166.7,rearZ),v(166.7,16.8),v(-166.7,16.8)],[2.95,2.95,31.6,31.6],28);
  for(let i=0;i<outline.length;i++){
    const a=outline[i],b=outline[(i+1)%outline.length];rearWeight.push(a);
    if(b.x-a.x>200 && Math.abs(a.y-rearZ)<.001){
      // Sampling density follows the USB relief and the end fade of its fine line.
      const ticks=[-5.6,5.6];
      for(let x=-162;x<=162;x+=2)if(Math.abs(x)>9)ticks.push(x);
      for(let x=-9;x<=9;x+=.25)if(x)ticks.push(x);
      ticks.push(0);
      for(const x of ticks.sort((i,j)=>i-j))rearWeight.push(v(x,rearZ));
    }
  }
  const innerWeight=inset(rearWeight,.47);
  bridge("Weight · rolled lower chamfer",xyz(innerWeight,.94),xyz(rearWeight,1.36),champagne);
  const lowerLip=1.36;
  const yPort=baseY(v(0,rearZ))-.64;
  const bandHalf=x=>.64+2.62*flare(x);
  const portLow=yPort-bandHalf(0), portHigh=yPort+bandHalf(0);
  const grooveDepth=x=>.80*(1-ease(Math.abs(x),10,161));
  const padWidth=5.6, padZ=rearZ+.80;
  const portStop=(i,j)=>Math.abs(rearWeight[i].y-rearZ)<.001 && Math.abs(rearWeight[j].y-rearZ)<.001
    && Math.abs((rearWeight[i].x+rearWeight[j].x)*.5)<padWidth;
  // On the center patch the bronze roof sits just above the expanded groove.
  // At both ends the tooling disappears into the rounded metal back edge.
  const pointsAt=(layer)=>rearWeight.map(p=>{
    const intensity=1-ease(p.y,rearZ,rearZ+2.7);
    const high=undersideY(p)-.075;
    const half=bandHalf(p.x);
    const span=high-lowerLip;
    const lo=THREE.MathUtils.lerp(lowerLip+span*.25,Math.min(yPort-half,high-.54),intensity);
    const hi=THREE.MathUtils.lerp(lowerLip+span*.76,Math.min(yPort+half,high-.19),intensity);
    const depth=grooveDepth(p.x)*intensity;
    let y,z;
    switch(layer){
      case 0: y=lowerLip; z=p.y;break;
      case 1: y=lo; z=p.y;break;
      case 2: y=lo+.16*intensity+span*.05*(1-intensity); z=p.y+depth;break;
      case 3: y=hi-.10*intensity-span*.05*(1-intensity); z=p.y+depth;break;
      case 4: y=hi; z=p.y;break;
      default:y=high; z=p.y;
    }
    return new THREE.Vector3(p.x,y,z);
  });
  let prior=pointsAt(0);
  for(let layer=1;layer<=5;layer++){
    const next=pointsAt(layer);
    const bandMaterial=layer===3?brass.clone():brass;
    const band=bridge("Weight · tapering USB channel "+layer,prior,next,bandMaterial,false,layer===3?portStop:null);
    // This channel is milled only into the back face. Let its shadow expire
    // with the physical cutter depth before the two outer corner radii.
    if(layer===3){
      bandMaterial.name='Champagne | channel return';
      bandMaterial.vertexColors=true;
      const positions=band.geometry.attributes.position,colors=[];
      for(let i=0;i<positions.count;i++){
        const k=grooveDepth(positions.getX(i))/.80*(1-ease(positions.getZ(i),rearZ+.81,rearZ+2.7));
        const value=brass.color.clone().lerp(recess.color,k);
        colors.push(value.r/brass.color.r,value.g/brass.color.g,value.b/brass.color.b);
      }
      band.geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    }
    prior=next;
  }
  function rearPatch(name, outline2d, holes2d, zLow, zHigh, mat) {
    const all = outline2d.concat(...holes2d);
    const vertices = all.map(p => new THREE.Vector3(p.x,p.y,THREE.MathUtils.lerp(zLow,zHigh,
      THREE.MathUtils.clamp((p.y-portLow)/(portHigh-portLow),0,1))));
    const indices = THREE.ShapeUtils.triangulateShape(outline2d,holes2d).flatMap(([a,b,c])=>[a,c,b]);
    return surface(name,vertices,indices,mat);
  }
  const socketOutline=rect(-4.82,yPort-1.83,4.82,yPort+1.83,1.56);
  const socketHole=rect(-4.15,yPort-1.28,4.15,yPort+1.28,1.10);
  // Use the actual border positions of the milled surface, including the
  // slight arc already present at the two ends of this patch.
  const centrePoint=i=>Math.abs(rearWeight[i].y-rearZ)<.001 && Math.abs(rearWeight[i].x)<=padWidth;
  const lowerEdge=pointsAt(2).filter((_,i)=>centrePoint(i)).map(p=>v(p.x,p.y));
  const upperEdge=pointsAt(3).filter((_,i)=>centrePoint(i)).map(p=>v(p.x,p.y)).reverse();
  rearPatch("USB groove · capsule surround",lowerEdge.concat(upperEdge),[socketOutline],padZ,padZ,recess);
  const port=(loop,d)=>loop.map(p=>new THREE.Vector3(p.x,p.y,padZ+d));
  loft("USB-C | rolled mouth",[port(socketOutline,0),port(inset(socketOutline,.086),-.057),port(inset(socketHole,-.09),-.057),port(socketHole,.064)],nickel);
  loft("USB-C | cavity wall",[port(socketHole,2.10),port(socketHole,.064)],black,true);
  rearPatch("USB-C | cavity",socketHole,[],padZ+2.10,padZ+2.10,black);
  const tongue=rect(-2.91,yPort-.289,2.91,yPort+.289,.18);
  loft("USB-C | support",[port(tongue,2.10),port(tongue,.86),port(inset(tongue,.065),.79)],shadow);
  rearPatch("USB-C | tongue",inset(tongue,.065),[],padZ+.79,padZ+.79,shadow);
  for(let i=0;i<12;i++)for(const sign of [-1,1]){
    const leaf=new THREE.Mesh(new THREE.BoxGeometry(.184,.036,.85),brass);
    leaf.position.set((i-5.5)*.46,yPort+sign*.293,padZ+1.42);
    leaf.name='USB-C | contact';body.add(leaf);
  }

  function shapeLoop(start, segments) {
    const path = new THREE.Path();
    path.moveTo(...start);
    for (const seg of segments) {
      if (seg.length === 2) path.lineTo(...seg);
      else path.bezierCurveTo(...seg);
    }
    const points = path.getPoints(28);
    if (points[0].distanceToSquared(points.at(-1)) < 1e-7) points.pop();
    // Extruded side orientation assumes positive area in the x/z plane.
    if (THREE.ShapeUtils.area(points)<0) points.reverse();
    return points;
  }
  // The two straight sides of the diagonal web run parallel, then blend
  // into different radii. Both tips and both rear corners have tool radii.
  const smallWeight = shapeLoop([-154.65,-52.3],[
    [-156.78,-52.3,-158.5,-50.58,-158.5,-48.45],
    [-158.5,-10.35],[-158.5,.14,-150,8.65,-139.5,8.65],[-123.4,8.65],
    [-113.6,8.65,-106.25,6.72,-97.8,1.84],[-18.12,-44.17],
    [-14.24,-46.42,-15.83,-52.3,-20.3,-52.3],[-154.65,-52.3]]);
  const bigWeight = shapeLoop([-76.85,8.65],[
    [139.5,8.65],[150,8.65,158.5,.14,158.5,-10.35],[158.5,-48.45],
    [158.5,-50.58,156.78,-52.3,154.65,-52.3],[55.3,-52.3],
    [29.05,-52.3,2.8,-45.89,-20.2,-32.61],[-79.03,1.36],
    [-82.56,3.4,-81.09,8.65,-76.85,8.65]]);
  face("Weight · polished frame and sweeping central web",innerWeight,[smallWeight,bigWeight],.94,champagne,false);
  for (const [loop,finish,id] of [[smallWeight,weight,1],[bigWeight,weight,2]]) {
    // Cut a constant-width toolpath around the pocket. Scaling the outline in
    // plan would make this especially uneven around the wide panel's radii.
    const tangents=[];
    const inlay=loop.map((p,i)=>{
      const prev=loop[(i+loop.length-1)%loop.length],next=loop[(i+1)%loop.length];
      const a=p.clone().sub(prev).normalize(), b=next.clone().sub(p).normalize();
      const tangent=a.clone().add(b).normalize(); tangents.push(tangent);
      const inward=v(-tangent.y,tangent.x);
      return p.clone().addScaledVector(inward,.44/Math.max(.24,tangent.dot(a)));
    });
    const lowerEdge=xyz(loop,.94),upperEdge=xyz(inlay,1.30);
    const edge=bridge("Weight "+id+" · pocket bevel",lowerEdge,upperEdge,finish,true);
    // Angle-weighted contour tangents avoid a discontinuous reflection where
    // a long straight triangle meets the much shorter segments of the corner.
    const normals=edge.geometry.attributes.normal;
    for(let i=0;i<loop.length;i++){
      const t=tangents[i],across=upperEdge[i].clone().sub(lowerEdge[i]);
      const n=new THREE.Vector3(t.x,0,t.y).cross(across).normalize();
      normals.setXYZ(i,n.x,n.y,n.z);normals.setXYZ(loop.length+i,n.x,n.y,n.z);
    }
    face("Weight "+id+" · spray-coated inlay",inlay,[],1.30,finish,false);
  }
  // Viewed with the short inlay on the left, the O is on the left and
  // the tip of the V points toward the spacebar edge of the case.
  const badgeZ=39.25;
  const mark=rect(-15,badgeZ-4.95,15,badgeZ+4.95,2.8), tablet=inset(mark,.19);
  loft("Underside | plaque reveal",[xyz(mark,1.48),xyz(mark,1.62)],shadowRed);
  face("Underside | satin recess",mark,[tablet],1.48,shadowRed,false);
  const badgeTop=inset(tablet,.126);
  loft("Underside | maker bevel",[xyz(badgeTop,1.32),xyz(tablet,1.48)],brass);
  face("Underside | maker face",badgeTop,[],1.32,weight,false);
  function stamp(name,p){
    const shape=new THREE.Shape(p);
    const geo=new THREE.ExtrudeGeometry(shape,{depth:.138,bevelThickness:.056,bevelSize:.055,bevelSegments:4,curveSegments:20});
    geo.rotateX(Math.PI/2);
    geo.rotateY(Math.PI);
    geo.scale(1.09,1,1.16);
    geo.translate(0,1.318,badgeZ);
    const mesh=new THREE.Mesh(geo,brass);mesh.name="EVO | "+name;
    mesh.castShadow=mesh.receiveShadow=true;body.add(mesh);
  }
  function glyphArc(id,x,start,end,rc,half) {
    const pts=[];
    function segment(cx,cz,r,aa,ab,count) {
      for(let i=0;i<count;i++){
        const a=(aa+(ab-aa)*i/count)*Math.PI/180;
        pts.push(v(cx+Math.cos(a)*r,cz+Math.sin(a)*r));
      }
    }
    function cap(a,b){const t=a*Math.PI/180;segment(x+rc*Math.cos(t),rc*Math.sin(t),half,b,b+180,15);}
    segment(x,0,rc+half,start,end,48);cap(end,end);
    segment(x,0,rc-half,end,start,48);cap(start,start+180);
    stamp(id,pts);
  }
  glyphArc("E outer",-8.62,42,318,2.39,.453);
  stamp("E core",shapeLoop([-9.33,.01],[[-9.33,.61,-8.71,.89,-8.3,.6],[-7.66,.12,-7.25,.12,-6.93,.31],[-6.24,.69,-6.13,-.46,-6.91,-.31],[-7.31,-.22,-7.67,-.14,-8.25,-.56],[-8.83,-.92,-9.33,-.56,-9.33,.01]]));
  stamp("V",shapeLoop([-2.76,2.16],[[-2.91,2.72,-2.07,2.98,-1.84,2.44],[0,-1.65],[1.89,2.48],[2.14,3.01,2.94,2.67,2.70,2.1],[.65,-2.37],[.39,-2.97,-.41,-2.97,-.67,-2.37],[-2.76,2.16]]));
  glyphArc("O left",8.64,124,236,2.4,.455);
  glyphArc("O right",8.64,-83,83,2.4,.455);
  stamp("O dot",Array.from({length:42},(_,i)=>v(8.64+.6*Math.cos(i*Math.PI/21),.6*Math.sin(i*Math.PI/21))));
  for(const sx of [-1,1])for(const sz of [-1,1]){
    // The inboard side is a shallow concave sweep between two round ends.
    // The outer two flats register to the corresponding case or pocket edge.
    const xTip=sz>0?165.0:154.75,zTip=sz>0?58.35:48.4;
    const pad=shapeLoop([0,-3.85],[
      [0,-11.95], [0,-14.32,-2.68,-15.19,-4.04,-13.14],
      [-6.32,-9.70,-9.53,-6.54,-13.41,-3.98],
      [-15.46,-2.63,-14.49,0,-12.29,0],[-3.85,0],
      [-1.54,0,0,-1.54,0,-3.85]
    ]).map(p=>v(sx*(xTip+p.x),sz*(zTip+p.y)));
    if(THREE.ShapeUtils.area(pad)<0)pad.reverse();
    const bottom=sz>0?bottomY:1.30;
    const cap=inset(pad,.38),bezel=inset(pad,-.22);
    loft("Feet | pressed socket",[xyz(bezel,bottom-.051),xyz(bezel,bottom)],shadow);
    face("Feet | gasket",bezel,[pad],bottom-.051,shadow,false);
    loft("Feet | molded fillet",[xyz(cap,0),xyz(inset(pad,.115),.122),xyz(pad,.383),xyz(pad,bottom-.051)],rubber);
    face("Feet | soft contact",cap,[],0,rubber,false);
  }
  return body;
}
