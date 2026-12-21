import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

// Coordinates are board-local millimetres. The plate's upper surface is Y=-3.
// Keep these parts separate from the keycap asset. Lifting a cap for inspection
// leaves the real upper housing, return spring and plunger at the switch centre.
function roundedPath(T, width, depth, radius, x = 0, z = 0) {
  const p = new T.Shape();
  const l = x - width / 2, r = x + width / 2;
  const b = z - depth / 2, t = z + depth / 2;
  p.moveTo(l + radius, b);
  p.lineTo(r - radius, b); p.quadraticCurveTo(r, b, r, b + radius);
  p.lineTo(r, t - radius); p.quadraticCurveTo(r, t, r - radius, t);
  p.lineTo(l + radius, t); p.quadraticCurveTo(l, t, l, t - radius);
  p.lineTo(l, b + radius); p.quadraticCurveTo(l, b, l + radius, b);
  return p;
}

function prism(T, shape, height, y, bevel = .07, curves = 3) {
  const geometry = new T.ExtrudeGeometry(shape, {depth:height, steps:1,
    curveSegments:curves, bevelEnabled:bevel>0, bevelSegments:1, bevelSize:bevel, bevelThickness:bevel});
  geometry.rotateX(-Math.PI / 2);
  return geometry.translate(0, y, 0);
}

function tube(T, width, depth, openingW, openingD, y, height, radius, bevel = .07) {
  const outer = roundedPath(T, width, depth, radius);
  outer.holes.push(roundedPath(T, openingW, openingD, Math.min(radius, .8)));
  return prism(T, outer, height, y, bevel);
}

function block(T, w, h, d, x, y, z) {
  return new T.BoxGeometry(w, h, d).translate(x, y, z);
}

function cylinder(T, top, bottom, height, x, y, z, sides = 20) {
  return new T.CylinderGeometry(top, bottom, height, sides).translate(x, y, z);
}

function rod(T,a,b,radius,sides=8) {
  const start=new T.Vector3(...a), end=new T.Vector3(...b);
  const delta=end.clone().sub(start), midpoint=start.clone().add(end).multiplyScalar(.5);
  const g=new T.CylinderGeometry(radius,radius,delta.length(),sides);
  g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),delta.normalize()));
  return g.translate(midpoint.x,midpoint.y,midpoint.z);
}

// Four sloping shoulder faces around the central slider bore. Real openings
// and differently oriented facets retain their silhouettes under the PC cap.
function mantle(T, bottom, top, bottomY, topY, opening) {
  const rings = [
    [bottom, bottomY, 1.03], [bottom, bottomY + .43, 1.03],
    [top, topY, .91], [opening, topY, .75], [opening, bottomY, .75],
  ].map(([width,y,r]) => {
    const path = roundedPath(T, width, width, r);
    return path.getPoints(3).slice(0,-1).map(p => [p.x, y, -p.y]);
  });
  const vertices = [];
  for (let layer = 0; layer < rings.length; layer++) {
    const a = rings[layer], b = rings[(layer+1) % rings.length];
    for (let i = 0; i < a.length; i++) {
      const j = (i+1) % a.length;
      vertices.push(...a[i], ...a[j], ...b[j], ...a[i], ...b[j], ...b[i]);
    }
  }
  const geometry = new T.BufferGeometry();
  geometry.setAttribute('position', new T.Float32BufferAttribute(vertices, 3));
  geometry.computeVertexNormals();
  return geometry;
}

function finish(T, name, color, roughness, metalness = 0, opacity = 1) {
  return new T.MeshStandardMaterial({name, color, roughness, metalness,
    transparent:opacity < 1, opacity, depthWrite:opacity === 1});
}

function addPart(T, group, name, material, geometries) {
  // Static parts share one draw per material; the spring and the POM
  // components still have named meshes for isolated macro inspection.
  for (const geometry of geometries) {
    for (const attr of Object.keys(geometry.attributes)) {
      if (attr !== 'position' && attr !== 'normal') geometry.deleteAttribute(attr);
    }
  }
  const parts = geometries.map(geometry => geometry.index ? geometry.toNonIndexed() : geometry);
  const mesh = new T.Mesh(mergeGeometries(parts), material);
  mesh.name = name;
  mesh.castShadow = !material.transparent;
  mesh.receiveShadow = true;
  group.add(mesh);
  return mesh;
}

function cross(T, size, blade, y, h) {
  const k = size / 2, t = blade / 2;
  const points = [[-t,-k],[t,-k],[t,-t],[k,-t],[k,t],[t,t],[t,k],[-t,k],
                  [-t,t],[-k,t],[-k,-t],[-t,-t]];
  const path = new T.Shape(points.map(([x,z]) => new T.Vector2(x,z)));
  path.closePath();
  return prism(T,path,h,y,.10);
}

function returnSpring(T) {
  const points = [];
  const turns = 4.5;
  for (let i = 0; i <= 72; i++) {
    const t = i/72, a = t * 2*Math.PI*turns;
    points.push(new T.Vector3(2.25*Math.cos(a), -6.66 + t*4.05, 2.25*Math.sin(a)));
  }
  return new T.TubeGeometry(new T.CatmullRomCurve3(points), 80, .15, 5, false);
}

export function switchParts(T) {
  const fixed = new T.Group(), moving = new T.Group();
  const pcBase = finish(T,'PC · lower housing','#969b98',.17,.09,.15);
  const pcEdge = finish(T,'PC · polished thick section','#9fa6a4',.13,.10,.18);
  const pcWindow = new T.MeshPhysicalMaterial({name:'PC · clear moulded shoulder',
    color:'#f5f7f5',roughness:.095,clearcoat:1,clearcoatRoughness:.06,
    transparent:true,opacity:.07,depthWrite:false,side:T.DoubleSide});
  const catchEdge = finish(T,'PC · retaining lips and mould seams','#bcc2c1',.17,.15,.35);
  const diffuser = finish(T,'PC · refractive south light pipe','#a6b1b0',.12,.17,.11);
  const windowShade = finish(T,'Dark return below the arched lens','#1c2321',.40,.045);
  const pom = finish(T,'POM · pale dustproof stem','#858d81',.38);
  const pomShade = finish(T,'POM · recessed carriage','#686e62',.46);
  const steel = finish(T,'Spring steel','#9fa2a2',.37,.80);
  const magnet = finish(T,'Axial magnet','#939491',.28,.82);

  const bottom = [
    prism(T,roundedPath(T,13.62,13.64,.75),.80,-7.36),
    tube(T,13.62,13.64,11.76,11.77,-6.56,3.53,.74),
    cylinder(T,2.40,2.06,2.00,0,-8.24,0),
  ];
  // Eight guide ribs in the lower shell, split either side of each guide face.
  for (let side = 0; side < 4; side++) {
    for (const offset of [-1.76,1.76]) {
      bottom.push(block(T,.45,2.5,1.68,offset,-5.24,4.95).rotateY(side*Math.PI/2));
    }
  }
  addPart(T,fixed,'Moulded bottom, magnet well and eight lower guides',pcBase,bottom);
  const flange = tube(T,15.25,15.30,11.4,11.35,-2.99,.56,.83,.11);
  const retainers = [flange, tube(T,13.65,13.65,11.5,11.5,-3.23,.23,.70,.03)];
  for (const side of [-1,1]) {
    for (const z of [-3.78,3.78]) {
      retainers.push(block(T,.56,2.45,2.05,side*6.76,-3.75,z));
      retainers.push(block(T,.75,.40,2.18,side*6.90,-4.83,z));
    }
  }
  addPart(T,fixed,'Plate flange and four snap catches',pcEdge,retainers);

  addPart(T,fixed,'Four sloped transparent shoulders and skirt',pcWindow,
    [mantle(T,13.64,10.32,-2.40,.65,9.23)]);
  const rim = [tube(T,10.32,10.32,9.23,9.23,.56,.22,.8,.065)];
  for (let side = 0; side < 4; side++) {
    // Three ribs on each face of the stationary sleeve.
    for (const offset of [-2.05,0,2.05])
      rim.push(block(T,.32,2.24,.35,offset,-.58,4.65).rotateY(side*Math.PI/2));
  }
  addPart(T,fixed,'Clear slide aperture and twelve top guides',pcEdge,rim);
  const mouldDetails = [];
  for (const s of [-1,1]) {
    for (const z of [-3.78,3.78])
      mouldDetails.push(block(T,.40,.38,1.74,s*6.59,-1.81,z));
    mouldDetails.push(block(T,.40,.31,4.8,s*5.32,-.37,0));
    for (const z of [-5.47,5.47])
      mouldDetails.push(block(T,.66,.42,1.64,s*6.34,-1.70,z));
    mouldDetails.push(block(T,.60,1.80,1.20,s*4.79,-1.51,6.45));
  }
  addPart(T,fixed,'Retainer crests and shoulder edges',catchEdge,mouldDetails);
  // The far corners of the clear housing show narrow, mirror-like bands in
  // both H photographs. These solid optical edges also enter Three's opaque
  // transmission backdrop, so they stay visible through the frosted cap.
  // Two short chamfers on the thick perimeter flange catch the light just
  // outside the plate cut-out. The bare H macro also shows the thinner
  // rectangular return at the shoulder, immediately outside the POM guard.
  const glints=[
    tube(T,14.94,14.99,14.59,14.64,-2.81,.26,.85,.063),
    tube(T,13.93,13.96,13.64,13.67,-2.52,.23,.84,.046),
    tube(T,10.30,10.30,9.91,9.91,.31,.24,.85,.048),
  ];
  for(const xSign of [-1,1]) for(const zSign of [-1,1]){
    const point=(x,y,z)=>[xSign*x,y,zSign*z];
    glints.push(rod(T,point(6.37,-1.84,5.43),point(5.09,.33,4.64),.14,5));
    glints.push(rod(T,point(6.88,-2.40,5.35),point(6.88,-2.40,2.88),.15,6));
    glints.push(rod(T,point(6.06,-2.42,6.36),point(4.89,-2.42,6.36),.13,5));
  }
  const reflection=finish(T,'PC · internal reflection at sharp edges','#929d98',.13,.78);
  const facets=addPart(T,fixed,'Refracting corner ridges of upper housing',reflection,glints);
  facets.castShadow=false;
  // Looking through either shoulder into the snap-pocket reveals two narrow
  // dark returns. Their stepped cross-sections leave a clear strip between
  // the returns and the outer wall at both sides of the switch.
  const returns=[];
  const lensEdges=[];
  const lensSupports=[];
  for(const side of [-1,1]){
    const polygon=points=>{
      const shape=new T.Shape(points.map(([x,z])=>new T.Vector2(x*side,-z)));
      shape.closePath(); return shape;
    };
    returns.push(prism(T,polygon([
      [5.30,-5.06],[5.79,-5.38],[6.07,-4.88],[6.07,1.27],[5.78,3.67],
      [5.33,4.37],[5.46,1.14],[5.40,-1.76]]),.68,-2.12,.045));
    returns.push(prism(T,polygon([
      [6.25,-5.83],[6.65,-5.71],[6.75,-4.76],[6.72,-1.58],
      [6.49,-1.06],[6.43,-4.40]]),.38,-2.31,.035));
    returns.push(prism(T,polygon([
      [5.63,3.94],[5.99,3.21],[6.30,3.55],[6.42,6.18],
      [5.63,6.41],[5.48,5.95]]),.92,-2.54,.04));
    // The low shoulders of the south lens leave dark cavities either side
    // of the light guide. These ends and the arc are distinct in the H photo.
    returns.push(block(T,.64,.82,1.95,side*4.71,-1.95,5.91));
    // The inclined inner face of each snap-pocket produces a streak parallel
    // to its darker outer edge. Leave the air gap separating the two visible.
    lensEdges.push(rod(T,[side*5.37,-1.33,-4.62],[side*5.13,-1.21,3.40],.17,5));
    lensEdges.push(rod(T,[side*6.73,-2.09,2.12],[side*6.66,-1.97,5.58],.13,6));
    lensSupports.push(block(T,.30,.39,.76,side*2.46,-1.68,4.98));
    lensSupports.push(block(T,.42,.47,1.52,side*4.37,-1.76,5.58));
  }
  const wells=addPart(T,fixed,'Deep return facets inside retaining pockets',windowShade,returns);
  wells.castShadow=false;
  addPart(T,fixed,'Narrow shelf supports behind the clear light guide',
    finish(T,'PC · thick light guide cross section','#68716a',.29,.16),lensSupports);
  // A dark arcuate return is visible below the colourless lens on the
  // south side of the owner's exposed H switch. This profile opens towards +Z.
  const arch=new T.Shape();
  arch.moveTo(-4.55,-4.62); arch.lineTo(4.55,-4.62); arch.lineTo(4.55,-7.12);
  arch.quadraticCurveTo(0,-4.65,-4.55,-7.12); arch.closePath();
  addPart(T,fixed,'Recess behind the arched south-facing window',windowShade,
    [prism(T,arch,.94,-2.48,.035,10)]);
  const archLip=new T.Shape();
  archLip.moveTo(-4.55,-7.12);archLip.quadraticCurveTo(0,-4.65,4.55,-7.12);
  archLip.lineTo(4.55,-7.29);archLip.quadraticCurveTo(0,-4.82,-4.55,-7.29);archLip.closePath();
  lensEdges.push(prism(T,archLip,.43,-1.93,.035,14));
  lensEdges.push(rod(T,[-3.96,-1.68,4.70],[3.96,-1.68,4.70],.115,6));
  lensEdges.push(rod(T,[-3.14,-2.52,7.24],[3.14,-2.52,7.24],.12,6));
  addPart(T,fixed,'Inclined pocket faces and arched light-guide lip',reflection,lensEdges).castShadow=false;
  const lens=prism(T,roundedPath(T,9.73,2.29,.21),1.17,-2.40,.12);
  lens.translate(0,0,6.20);
  const lightPipe = addPart(T,fixed,'Clear south-facing light guide',diffuser,[lens]);
  lightPipe.userData.lightTransfer=.85;
  addPart(T,fixed,'Return spring seated in the lower well',steel,[returnSpring(T)]);

  // Four round relief pockets are visible between the cruciform and guard
  // in the owner's H photographs. Their bottoms sit below the saddle.
  const saddle=roundedPath(T,8.53,8.52,.67);
  for (const x of [-2.26,2.26]) for (const z of [-2.26,2.26]) {
    const pocket=new T.Path(); pocket.absarc(x,z,.57,0,Math.PI*2);
    saddle.holes.push(pocket);
  }
  const guideShoe = [prism(T,roundedPath(T,6.68,6.56,.68),1.98,-1.92,.09),
    prism(T,saddle,.67,.06,.055,8),
    cylinder(T,1.79,1.62,3.75,0,-3.25,0)];
  for (const s of [-1,1])
    guideShoe.push(block(T,.60,2.88,3.12,s*2.92,-.78,0));
  addPart(T,moving,'POM carriage, lateral runners and spring guide',pomShade,guideShoe);
  addPart(T,moving,'Axial magnet at foot of plunger',magnet,
    [cylinder(T,1.51,1.49,1.72,0,-5.52,0)]);
  const pomKey = [tube(T,8.73,8.73,7.32,7.32,.54,3.80,.82,.14),
    cross(T,4.14,1.20,.68,3.62)];
  const polishedPom=pom.clone();
  polishedPom.color.set('#aab0a3');
  polishedPom.roughness = .29;
  const guard=addPart(T,moving,'POM dustproof square guard and bevelled cruciform',polishedPom,pomKey);
  // Ambient occlusion at the bottom of the narrow guard cavity. The crown
  // and exterior keep the undimmed POM finish. The axial fade is baked as
  // vertex colour so it travels with the plunger under all camera angles.
  const position=guard.geometry.attributes.position, normal=guard.geometry.attributes.normal;
  const occlusion=new Float32Array(position.count*3);
  for(let i=0;i<position.count;i++){
    const x=position.getX(i), z=position.getZ(i);
    const central=Math.max(Math.abs(x),Math.abs(z))<2.2;
    const inside=(x*normal.getX(i)+z*normal.getZ(i)<-2.9) || central;
    const depth=T.MathUtils.clamp((4.27-position.getY(i))/3.73,0,1);
    const cavity=inside && Math.abs(normal.getY(i))<.55 ? 1-.48*depth : 1;
    const factor=cavity*(central?1.10:.84);
    occlusion.fill(factor,i*3,i*3+3);
  }
  guard.geometry.setAttribute('color',new T.BufferAttribute(occlusion,3));
  guard.material.vertexColors=true;
  moving.userData.switchMoving=true;
  return {fixed,moving,pcBase,pcEdge,pom,steel};
}

function stabiliser(T, offset, parts) {
  const fixed = new T.Group(), moving = new T.Group();
  const shells = [], slides = [], clips = [];
  for (const x of [-offset,offset]) {
    shells.push(tube(T,6.44,11.86,4.52,6.12,-5.6,4.48,.68,.12).translate(x,0,0));
    shells.push(tube(T,7.45,13.15,4.54,6.15,-2.88,.55,.68,.1).translate(x,0,0));
    clips.push(block(T,4.82,.79,1.25,x,-3.80,5.97));
    slides.push(prism(T,roundedPath(T,3.95,5.25,.43),3.23,-2.32).translate(x,0,0));
    slides.push(cross(T,3.97,1.13,.84,3.59).translate(x,0,0));
  }
  addPart(T,fixed,'Plate-mount stabiliser pockets',parts.pcBase,shells);
  addPart(T,fixed,'Stabiliser plate clips',parts.pcEdge,clips);
  addPart(T,moving,'Companion stabiliser sliders',parts.pom,slides);
  // The bar's throw is hidden under the plate. The exposed transverse
  // segment and its two right-angle returns sit in the housing pockets.
  addPart(T,fixed,'Bent return wire',parts.steel,[
    rod(T,[-offset,-5.14,5.03],[offset,-5.14,5.03],.48),
    rod(T,[-offset,-5.14,5.03],[-offset,-5.14,.23],.48),
    rod(T,[offset,-5.14,5.03],[offset,-5.14,.23],.48)]);
  return {fixed,moving};
}

export function fitSwitches(T, assembly, keys, layout) {
  const parts = switchParts(T);
  const stabilisers = new Map();
  const fixed = new T.Group();
  fixed.name = 'Fixed switch mechanisms';
  assembly.add(fixed);
  const sliderFor = new Map(keys.map(k=>[k.code,k.obj]));
  for (const {x,z,u,code} of layout) {
    const housing = parts.fixed.clone();
    housing.position.set(x,0,z); housing.name = 'Housing · ' + code;
    const slider = parts.moving.clone(), cap = sliderFor.get(code);
    slider.position.y = -cap.position.y;
    slider.name = 'Switch slider · ' + code;
    if (u >= 2) {
      const offset = u === 6.25 ? 50 : 11.90;
      if (!stabilisers.has(offset)) stabilisers.set(offset,stabiliser(T,offset,parts));
      const pair = stabilisers.get(offset);
      housing.add(pair.fixed.clone()); slider.add(pair.moving.clone());
    }
    fixed.add(housing); cap.add(slider);
  }
  // The PCB sits below the switches and cuts off reflections of the painted
  // inner chassis through the plate apertures. It belongs to the keyboard.
  addPart(T,assembly,'Sensor PCB beneath the switch field',
    finish(T,'PCB · neutral soldermask','#626862',.56),
    [prism(T,roundedPath(T,285.3,94.4,9.2),1.12,-10.49).translate(0,0,2)]);
  return fixed;
}
