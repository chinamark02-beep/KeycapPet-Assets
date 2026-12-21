import { makeFaceFinish, applyFrontReturn } from './anodized.js';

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

  const material = (color, metalness, roughness, options = {}) =>
    new THREE.MeshStandardMaterial({color, metalness, roughness, ...options});
  // The color is a material input. A photo contains the lighting as well.
  const red = material(0x843029, .80, .36);
  const redCut = material(0x892e27, .82, .31);
  const shadowRed = material(0x512924, .50, .47);
  const shadow = material(0x322927, .28, .53);
  const plate = material(0x353034, .46, .46);
  const brass = material(0xc9a37b, .79, .30);
  const champagne = material(0xd4b38b, .80, .33);
  const weight = material(0xc59a69, .68, .47);
  const weight2 = material(0xc9a275, .67, .46);
  const rubber = material(0x24211e, .04, .83);
  const nickel = material(0x99908b, .85, .3);
  const black = material(0x19181a, .15, .65);
  const lens = material(0x9edbd0, .14, .26, {emissive: 0x58a79a, emissiveIntensity: .24});
  const tinyLens = material(0xa99cc9, .18, .28);

  // Fine non-directional bead-blast grain affects highlights, not the dye.
  const noise = new Uint8Array(64 * 64 * 4);
  let seed = 80;
  for (let i = 0; i < noise.length; i += 4) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const value = 213 + Math.round((seed / 4294967296) * 42);
    noise.set([value, value, value, 255], i);
  }
  let grain;
  if (typeof document !== "undefined") {
    // GLTFExporter reads canvas-backed material maps through drawImage().
    const tile = document.createElement("canvas");
    tile.width = tile.height = 64;
    const ctx = tile.getContext("2d");
    const pixels = ctx.createImageData(64, 64);
    pixels.data.set(noise);
    ctx.putImageData(pixels, 0, 0);
    grain = new THREE.CanvasTexture(tile);
  } else {
    grain = new THREE.DataTexture(noise, 64, 64, THREE.RGBAFormat);
  }
  grain.wrapS = grain.wrapT = THREE.RepeatWrapping;
  grain.magFilter = THREE.LinearFilter;
  grain.generateMipmaps = true;
  grain.minFilter = THREE.LinearMipmapLinearFilter;
  grain.needsUpdate = true;
  for (const m of [red, redCut, brass, champagne, weight, weight2]) m.roughnessMap = grain;

  const deckFinish=makeFaceFinish(red, .54);
  const recessFinish=makeFaceFinish(redCut, .49);

  function surface(name, vertices, indices, mat) {
    const positions = [], uv = [];
    for (const p of vertices) {
      positions.push(p.x, p.y, p.z);
      uv.push((p.x + .54 * p.z) / 18, (p.z + p.y * .79) / 18);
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
  function insetScale(loop, factorX, factorZ, center) {
    return loop.map(p => v(center.x + (p.x - center.x) * factorX,
                           center.y + (p.y - center.y) * factorZ));
  }
  function panel(name, loop, low, high, mat, underside = false) {
    bridge(name + " · edge", xyz(loop, low), xyz(loop, high), mat);
    face(name, loop, [], underside ? low : high, mat, !underside);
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
  const top=outer(.68).map(p=>v(p.x,deckZ(p.y)));
  const baseY = p => bottomY + Math.max(0,frontOfWeight-p.y)*wedgeSlope;
  const ease = THREE.MathUtils.smoothstep;
  const flare = x => 1-ease(Math.abs(x),4.5,8.05);
  const notch = p => 2.55*flare(p.x)*(1-ease(p.y,-60,-54));
  const undersideY = p => baseY(p)+notch(p);
  const station = perimeter.map(p=>{
    // The deeply relieved side finishes in a short, curved return beside the
    // front corner of the weight. The forward half only has a narrow edge roll.
    const tail=THREE.MathUtils.clamp((p.y-9.8)/(20.35-9.8),0,1);
    const backCut=Math.sqrt(1-tail*tail);
    const dx=-p.x/(width/2)*(.32+9.55*backCut);
    const dz=(p.y<0 ? 7.9*ease(-p.y,56,depth/2) : -.32*ease(p.y,56,depth/2));
    const z0=deckZ(p.y)+dz*cs;
    const h=deck(z0);
    const qFlat=(h-bottomY)/cs;
    const qBottom=z0-qFlat*sn<frontOfWeight
      ? (h-bottomY-(frontOfWeight-z0)*wedgeSlope)/(cs+sn*wedgeSlope) : qFlat;
    // Side photographs show the top lip sweeping *down* into the lower
    // margin at the toe. In plan the same blend ends about 65% from the rear.
    const qLip=THREE.MathUtils.lerp(qBottom-.22,Math.min(flange,qBottom-.22),backCut);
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
  const section=profile.getSpacedPoints(42);
  for(const pt of section){pt.x=THREE.MathUtils.clamp(pt.x,0,1);pt.y=THREE.MathUtils.clamp(pt.y,0,1);}
  function loft(name,rings,mat){
    const n=rings[0].length, triangles=[];
    for(let r=0;r+1<rings.length;r++)for(let i=0;i<n;i++){
      const a=r*n+i,b=r*n+(i+1)%n;
      triangles.push(a,a+n,b,b,a+n,b+n);
    }
    return surface(name,rings.flat(),triangles,mat);
  }
  const shoulderRings=section.slice().reverse().map(t=>station.map(st=>
    shoulderPoint(st,t.x,THREE.MathUtils.lerp(st.qLip,st.qBottom,t.y))));
  loft("Case · continuous scooped rear and side returns",shoulderRings,red);
  const lower=shoulderRings[0].map(q=>v(q.x,q.z));
  const seam=shoulderRings.at(-1);
  // Keep the underside of the overhang visually distinct from the flank.
  const wall=station.map(st=>shoulderPoint(st,0,.71));
  applyFrontReturn(THREE,bridge("Upper case · raked rear wall and flanks",seam,wall,red),perimeter,.52);
  applyFrontReturn(THREE,bridge("Upper case · outer bevel",wall,xyz(top,dY(0)),redCut),perimeter,.47);
  const ap = (x0,y0,x1,y1) => rect(px(x0)-.12,pz(y0)-.12,px(x1)+.12,pz(y1)+.12,.85);
  const holes = [[22,21,94,91],[112,21,400,91],[418,21,706,91],[724,21,1012,91],
    [1030,21,1102,91],[1120,21,1336,91],[22,108,1102,458],[1120,108,1336,270]].map(b=>ap(...b));
  const arrows = [[1120,388],[1192,388],[1192,318],[1264,318],
                  [1264,388],[1336,388],[1336,458],[1120,458]];
  holes.push(roundPolygon(arrows.map(([x,y])=>v(px(x),pz(y))),.76));
  face("Scarlet top case · switch openings",top,holes,dY(0),deckFinish);
  for (const [i, h] of holes.entries()) {
    bridge("Aperture "+i,xyz(h,dY(-7)),xyz(h,dY(0)),recessFinish,true);
    face("Plate "+i,h,[],dY(-7),plate);
  }
  function badgePart(name, coords, y, mat) {
    panel(name,coords,dY(y-.32),dY(y),mat);
  }
  const bx = px(1120), bz = pz(248), badgeW = 216*19.05/72, badgeD = pz(270)-bz;
  badgePart("Indicator · inlet",rect(bx+.15,bz+.08,bx+badgeW-.15,bz+badgeD-.15,.85),-.07,shadow);
  badgePart("Indicator · pale gold alloy",rect(bx+.40,bz+.3,bx+badgeW-.40,bz+badgeD-.35,.65),.04,brass);
  badgePart("Indicator · slot",rect(bx+3.2,bz+2.1,bx+14.1,bz+4.05,.90),.12,black);
  badgePart("Indicator · light guide",rect(bx+3.8,bz+2.5,bx+13.6,bz+3.65,.55),.17,lens);
  badgePart("Indicator · right slot",rect(bx+badgeW-6.8,bz+1.3,bx+badgeW-3.25,bz+4.55,.69),.12,black);
  badgePart("Indicator · right lens",rect(bx+badgeW-6.3,bz+1.68,bx+badgeW-3.78,bz+4.20,.42),.17,tinyLens);
  const stripe=[v(bx+33.2,bz+.50),v(bx+37.3,bz+.50),v(bx+badgeW-8.9,bz+badgeD-.55),
                v(bx+badgeW-10.0,bz+badgeD-.55)];
  face("Indicator · diagonal cut",stripe,[],dY(.16),shadow);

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
    const stops=end<=-54?[-180,-8.05,-7,-6,-5,-4.5,4.5,5,6,7,8.05,180]:[-180,180];
    for(let i=1;i<stops.length;i++){
      const patch=clipped(clipped(band,'x',stops[i-1],1),'x',stops[i],-1);
      if(patch.length>=3)face("Underside · anodized casting",patch,[],undersideY,red,false);
    }
  }
  const rearZ=-60.85;
  const rearWeight=[];
  const outline=roundPolygon([v(-166.7,rearZ),v(166.7,rearZ),v(166.7,14.5),v(-166.7,14.5)],[2.4,2.4,25.2,25.2],16);
  for(let i=0;i<outline.length;i++){
    const a=outline[i],b=outline[(i+1)%outline.length];rearWeight.push(a);
    if(b.x-a.x>200 && Math.abs(a.y-rearZ)<.001){
      // Sampling density follows the USB relief and the end fade of its fine line.
      const ticks=[-5.6,5.6];
      for(let x=-162;x<=162;x+=2)if(Math.abs(x)>9)ticks.push(x);
      for(let x=-9;x<=9;x+=.25)if(Math.abs(x)>5.6)ticks.push(x);
      ticks.push(0);
      for(const x of ticks.sort((i,j)=>i-j))rearWeight.push(v(x,rearZ));
    }
  }
  const center=v(0,-22.9);
  const innerWeight=insetScale(rearWeight,.994,.976,center);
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
    bridge("Weight · tapering USB channel "+layer,prior,next,brass,false,layer===3?portStop:null);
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
  rearPatch("USB groove · capsule surround",lowerEdge.concat(upperEdge),[socketOutline],padZ,padZ,brass);
  rearPatch("USB-C · rolled nickel mouth",socketOutline,[socketHole],padZ+.015,padZ+.015,nickel);
  const innerPort=socketHole.map(p=>new THREE.Vector3(p.x,p.y,padZ+2.10));
  const outerPort=socketHole.map(p=>new THREE.Vector3(p.x,p.y,padZ+.015));
  bridge("USB-C · cavity wall",innerPort,outerPort,black);
  rearPatch("USB-C · cavity",socketHole,[],padZ+2.10,padZ+2.10,black);
  rearPatch("USB-C · tongue",rect(-2.91,yPort-.24,2.91,yPort+.24,.22),[],padZ+1.15,padZ+1.15,shadow);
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
  const smallWeight = shapeLoop([-160,-53],[
    [-160,-25],[-160,-1,-157,7.6,-145,7.6],[-136,7.6],
    [-122,7.6,-114,3.7,-102,-1.3],[-32,-34,-14,-43,-5,-47],
    [-1,-49,-3,-53,-8,-53],[-160,-53]]);
  const bigWeight = shapeLoop([-92,7.6],[
    [136,7.6],[154,7.6,160,3.8,160,-10],[160,-53],[54,-53],
    [24,-53,8,-49,-22,-36],[-87,-6,-91,-2,-95,1],[-100,4,-98,7.6,-92,7.6]]);
  face("Weight · polished frame and sweeping central web",innerWeight,[smallWeight,bigWeight],.94,champagne,false);
  for (const [loop,finish,id] of [[smallWeight,weight,1],[bigWeight,weight2,2]]) {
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
    face("Weight "+id+" · bead-blasted inlay",inlay,[],1.30,finish,false);
  }
  const mark = rect(-15,32,15,39.0,2.1);
  face("Underside · plaque recess",mark,[],1.50,shadow,false);
  face("Underside · brass plaque",insetScale(mark,.97,.89,v(0,35.5)),[],1.40,brass,false);
  // Three open, rounded glyphs trace the small maker emblem on the gold plaque.
  function glyphLine(points) {
    const line=new THREE.CatmullRomCurve3(points.map(([x,z])=>new THREE.Vector3(x,1.34,z)));
    const tube=new THREE.Mesh(new THREE.TubeGeometry(line,14,.13,5,false),shadowRed);
    tube.name="Underside · engraved emblem";
    body.add(tube);
  }
  glyphLine([[-7.7,34.4],[-10,34.1],[-11.6,35.4],[-10,36.9],[-6.3,36.7]]);
  glyphLine([[-10.4,35.4],[-8.9,35.5],[-7.3,35.5]]);
  glyphLine([[-4.4,34.3],[-1.1,36.9],[1.4,34.3]]);
  glyphLine([[3.7,34.2],[6.1,36.7],[8.5,36.7],[10.6,35.4],[9,34.3],[6.5,34.1],[5.5,34.4]]);
  for (const sx of [-1,1]) for (const sz of [-1,1]) {
    const cx = sx*(sz>0?159.6:154.1), cz = sz*(sz>0?53.3:47.5);
    // The feet in the red area and the gold inlay are rounded triangular pads.
    const corners = [[6.1,4.9],[-6.4,3.6],[4.8,-5.3]].map(([x,z])=>v(cx+sx*x,cz+sz*z));
    if (THREE.ShapeUtils.area(corners)<0) corners.reverse();
    const pad = roundPolygon(corners,2.15);
    const cap = insetScale(pad,.92,.92,v(cx,cz));
    bridge("Foot · molded edge",xyz(cap,0),xyz(pad,sz>0?1.66:1.31),rubber);
    face("Foot · silicone contact",cap,[],0,rubber,false);
  }
  return body;
}
