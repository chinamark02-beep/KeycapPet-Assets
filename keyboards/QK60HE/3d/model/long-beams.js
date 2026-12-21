// Cross sections are measured in the switch-plate frame, +Z towards the space bar.
// The front photograph fixes the three-piece crown and the rear photograph fixes
// the relative depths of the routed channel, escutcheon and connector throat.
import badgeStamp from './top-badge.json';
import {smoothFillets} from './surface.js';
import {badgeEndX,badgeRun,badgeTurn,shoulderStations,rearHeight} from './rear-corners.js';

export function buildLongBeams(T,group,tools,paths,materials) {
  const {solid,box,rounded,disc,polygon}=tools;
  const {contour,circle}=paths;
  const {shell,lip,lining,pocket,shoe,metal}=materials;
  const finish=(color,roughness,metalness=0)=>new T.MeshStandardMaterial({
    color,roughness,metalness,side:T.DoubleSide
  });
  const interior=finish('#6b4650',.79,.10);
  const recess=finish('#3d252a',.86,.05);
  const dullRose=finish('#b39b95',.57,.36);
  const nickel=finish('#d6cfbb',.29,.66);
  const foam=finish('#dedfd5',.81);

  function mesh(name,geometry,m) {
    const part=new T.Mesh(geometry,m);
    part.name=name; part.castShadow=true;part.receiveShadow=true;group.add(part);
    return part;
  }
  // Sweep a machining section through the stations along X. Separate faces at
  // the changes of cutter angle preserve straight, narrow travelling highlights.
  function rail(name,stations,material) {
    const vertices=[];
    const put=(a,b,c)=>vertices.push(...a,...b,...c);
    for(let i=1;i<stations.length;i++) {
      const [x,shape]=stations[i-1], [x2,shape2]=stations[i];
      for(let k=0;k<shape.length;k++) {
        const l=(k+1)%shape.length;
        const a=[x,...shape[k]],b=[x,...shape[l]],c=[x2,...shape2[k]],d=[x2,...shape2[l]];
        put(a,b,c);put(c,b,d);
      }
    }
    for(const j of [0,stations.length-1]) {
      const [x,section]=stations[j];
      const triangles=T.ShapeUtils.triangulateShape(section.map(([y,z])=>new T.Vector2(y,z)),[]);
      for(const ids of triangles) {
        const [a,b,c]=ids.map(k=>section[k]);
        if(Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-7)continue;
        if(j===0)ids.reverse();
        put(...ids.map(k=>[x,...section[k]]));
      }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));g.computeVertexNormals();
    return mesh(name,g,material);
  }
  // Build a watertight skin between a mouth and an internal contour. The rings
  // share normals around a rounded opening, including the semicircular ends.
  function tunnel(name,rings,material,flip=false) {
    const p=[],ix=[],n=rings[0].length;
    rings.forEach(r=>r.forEach(v=>p.push(...v)));
    for(let row=1;row<rings.length;row++) for(let i=0;i<n;i++) {
      const a=(row-1)*n+i,b=(row-1)*n+(i+1)%n,c=row*n+i,d=row*n+(i+1)%n;
      if(flip)ix.push(a,c,b,c,d,b);else ix.push(a,b,c,c,b,d);
    }
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));
    g.setIndex(ix);g.computeVertexNormals();return mesh(name,g,material);
  }
  // Index triangles by finish so the complete aperture uses a few draw calls
  // even though its rounded mouth has many cutter stations.
  function assignWalls(geom,rows,columns,finishFor) {
    const original=geom.index.array,buckets=[];
    for(let row=0;row<rows;row++)for(let i=0;i<columns;i++){
      const material=finishFor(row,i);
      if(material<0)continue;
      if(!buckets[material])buckets[material]=[];
      const start=(row*columns+i)*6;
      for(let j=start;j<start+6;j++)buckets[material].push(original[j]);
    }
    const all=[];
    geom.clearGroups();
    buckets.forEach((indices,m)=>{geom.addGroup(all.length,indices.length,m);all.push(...indices);});
    geom.setIndex(all);
  }
  function yzRail(name,lo,hi,zy,mat) {
    return solid(name,contour(T,zy,.095),hi-lo,mat,'side',[hi,0,0],.11);
  }
  // Positive signed winding in the Y/Z plane makes the top faces point up.
  function outward(section) {
    let area=0;
    for(let i=0;i<section.length;i++){
      const a=section[i],b=section[(i+1)%section.length];area+=a[0]*b[1]-b[0]*a[1];
    }
    return area<0?section.slice().reverse():section;
  }
  function capsule(left,right,y,r,segments=16) {
    // left/right are the centers of the ball mill at each end of the cut.
    const points=[];
    for(let i=0;i<=segments;i++) {
      const a=-Math.PI/2+Math.PI*i/segments;
      points.push([right+Math.cos(a)*r,y+Math.sin(a)*r]);
    }
    for(let i=0;i<=segments;i++) {
      const a=Math.PI/2+Math.PI*i/segments;
      points.push([left+Math.cos(a)*r,y+Math.sin(a)*r]);
    }
    return points;
  }
  function cleanOutline(shape) {
    const pts=[];
    for(const p of shape.getPoints(8)) {
      if(!pts.length||Math.hypot(pts.at(-1)[0]-p.x,pts.at(-1)[1]-p.y)>1e-5)pts.push([p.x,p.y]);
    }
    if(Math.hypot(pts[0][0]-pts.at(-1)[0],pts[0][1]-pts.at(-1)[1])<1e-5)pts.pop();
    return pts;
  }
  function flushFloor(name,shape,z,material) {
    return solid(name,shape,.32,material,'vertical',[0,0,z],0);
  }

  // Front crown. A channel spans below both 3 mm interruptions. The wings
  // retreat towards the key well at the extreme ends, while the outer wall
  // rises in front of them. These are independently staggered boundaries.
  function crownSection(edge,top) {
    return outward([[-.24,49.89],[top-.67,49.89],[top-.30,50.12],[top-.10,50.48],
      [top,50.48+(edge-50.48)*.44],[top-.07,edge-.95],[top-.17,edge-.42],
      [top-.43,edge],[.30,edge],[.02,edge-.20],[-.24,edge-.70]]);
  }
  const seatZy=[[50.78,-1.0],[50.78,.98],[51.36,1.24],[57.25,.24],
    [58.62,.14],[59.34,-.06],[59.56,-.49],[59.42,-1.35]];
  yzRail('Continuous recessed seat beneath the three front crowns',-144.55,144.55,seatZy,lining);
  rail('Central front crest with wide top facet and drafted outer arris',
    [-92.65,-92.36,92.36,92.65].map((x,i)=>[x,crownSection(58.59,i===0||i===3?2.32:2.62)]),lip);
  for(const sign of [-1,1]) {
    const stations=[
      [95.40,58.51,2.37],[95.72,58.53,2.62],[116.25,58.53,2.62],
      [117.15,58.32,2.62],[118.23,57.37,2.62],[119.16,57.08,2.62],
      [140.72,57.08,2.62],[141.22,56.91,2.62],[143.78,54.36,2.62],
      [144.48,53.66,2.61],[144.62,53.52,2.53]
    ].map(([x,z,y])=>[sign*x,crownSection(z,y)]).sort((a,b)=>a[0]-b[0]);
    rail('Stepped end wing with eased dogleg and corner mitre',stations,shell);
  }

  // The outside wall rolls back into a wide landing below the clipped end of
  // the crown. Its metal and the side clevis meet at the same vertical joint
  // from the front duct to the top surface.
  const deckStations=[
    [0,-.09,.73,56.85],[121.63,-.09,.73,56.85],[122.85,.17,.93,56.83],
    [124.65,1.41,1.40,56.77],[125.65,1.62,1.57,56.72],
    [139.65,1.62,1.57,56.72],[140.86,1.62,1.57,56.56],[141.53,1.62,1.57,56.17],
    [142.05,1.62,1.57,55.65],[142.58,1.62,1.57,55.12],[143.11,1.62,1.57,54.59],
    [143.64,1.62,1.57,54.06],[144.26,1.62,1.57,53.44],[144.65,1.62,1.57,53.05]
  ];
  const deck=[...deckStations.slice(1).reverse().map(([x,...s])=>[-x,...s]),...deckStations];
  const faceProfile=contour(T,[
    ...deck.filter(s=>Math.abs(s[0])<=144.26).map(([x,h,r])=>[x,h-r-.04]),
    [144.26,-13.91],[143.97,-14.47],[-143.97,-14.47],[-144.26,-13.91]],.38);
  function apronRoll(h,r,back,blend=0,front=60.111) {
    const section=[[h-r-.10,front-.42],[h-r-.045,front],[h-r,front]];
    for(let i=1;i<=10;i++) {
      const angle=i*Math.PI/20;
      const y=h-r+r*Math.sin(angle),z=front-r+r*Math.cos(angle);
      section.push([y,z]);
    }
    const tangent=front-r;
    for(let i=1;i<=18;i++){
      const t=i/18;
      const z=tangent+(back+.12-tangent)*t;
      // At the last station the landing follows the pitched top of the ear.
      section.push([h+blend*.88*(1-T.MathUtils.smoothstep(z,53.18,55.50)),z]);
    }
    section.push([section.at(-1)[0]-.075,back],[h-r-.58,back],[h-r-.58,front-1.05]);
    return outward(section);
  }
  const apronShoulder=rail('Rounded front apron shoulder and milled land below the clipped end wings',
    deck.map(([x,h,r,back])=>[x,apronRoll(h,r,back,T.MathUtils.smoothstep(Math.abs(x),142.1,144.65))]),shell);
  smoothFillets(apronShoulder.geometry);
  for(const sign of [-1,1]) {
    // A half lap closes the split below the top arris. The visible cut is
    // shallow even where the crest has already retreated to the key aperture.
    const edge=[144.22,144.96].map(x=>x*sign).sort((a,b)=>a-b);
    const joint=[144.49,145.12].map(x=>x*sign).sort((a,b)=>a-b);
    rail('Rolled half-lap directly below the upper corner seam',
      joint.map(x=>[x,apronRoll(1.55,1.57,52.84,1,60.07)]),lining);
    yzRail('Tongue below the joint between front apron and cheek',...edge,
      [[49.84,.20],[49.84,2.01],[50.32,2.32],[52.70,2.38],[53.66,1.74],
       [54.39,1.19],[58.31,1.05],[59.02,.80],[59.49,.45],[59.72,-.12],
       [59.72,-13.85],[58.32,-13.92],[58.32,-.70],[52.06,.20]],lining);
  }
  const ends=[];
  for(const sign of [-1,1]) {
    const aperture=new T.Path();
    aperture.moveTo(sign*141.35,-3.64);
    aperture.lineTo(sign*129.37,-3.64);
    aperture.quadraticCurveTo(sign*128.46,-3.64,sign*127.90,-4.22);
    aperture.lineTo(sign*123.8,-8.49);
    aperture.quadraticCurveTo(sign*121.80,-10.58,sign*124.94,-10.58);
    aperture.lineTo(sign*141.03,-10.58);
    aperture.quadraticCurveTo(sign*142.25,-10.58,sign*142.35,-9.34);
    aperture.lineTo(sign*142.64,-5.04);
    aperture.quadraticCurveTo(sign*142.73,-3.64,sign*141.35,-3.64);
    ends.push(aperture);faceProfile.holes.push(aperture);
  }
  const fullSlot=polygon(T,capsule(-111.72,111.72,-7.70,1.42));
  faceProfile.holes.push(fullSlot);
  const frontSkin=shell.clone();frontSkin.vertexColors=true;
  frontSkin.onBeforeCompile=shell.onBeforeCompile;frontSkin.customProgramCacheKey=shell.customProgramCacheKey;
  const apron=solid('Front wall, two flared ducts and continuous slot',faceProfile,1.45,frontSkin,'vertical',
    [0,0,58.23],.43);
  // Keep a pink highlight at the cutter entry. At seated eye level the long
  // slot shows a shaded lower return, even when the diffuse studio panels
  // illuminate the entire front face. The falloff follows depth into the bore.
  const pos=apron.geometry.attributes.position, normals=apron.geometry.attributes.normal, tints=[];
  const white=new T.Color(0xffffff),boreColour=new T.Color('#714852');
  for(let i=0;i<pos.count;i++){
    const x=Math.abs(pos.getX(i)), y=pos.getY(i), z=pos.getZ(i);
    const within=x<144&&(x<113.65?Math.abs(y+7.70)<2.01:y>-11.29&&y<-3.0);
    const depth=1.88-z,wallAngle=1-Math.max(0,normals.getZ(i));
    let weight=within?Math.min(1,depth/1.40)*Math.min(1,wallAngle*1.7):0;
    if(x>120&&normals.getY(i)>.5)weight*=.43;
    const shade=white.clone().lerp(boreColour,Math.max(0,weight));
    tints.push(shade.r,shade.g,shade.b);
  }
  apron.geometry.setAttribute('color',new T.Float32BufferAttribute(tints,3));
  // End openings are milled back into metal, with an exposed sloped lower sill
  // and a blind screw bore in each floor visible in the owner's low frontal shot.
  const glazedLip=finish('#d4beba',.68,.21), cornerReturn=finish('#b09293',.72,.18);
  const darkReturn=finish('#55323a',.84,.12);
  for(const [i,shape] of ends.entries()) {
    const outline=cleanOutline(shape), cx=i===0?-133.0:133.0;
    const rings=[0,.84,1.93,3.35].map(d=>outline.map(([x,y])=>{
      // The outer jamb turns inward to separate this mouth from the shorter
      // silicone side window. At oblique views the two ducts cannot intersect.
      const jamb=T.MathUtils.smoothstep(Math.abs(x),137.75,142.40)*Math.min(2.44,d*.75);
      return [cx+(x-cx)*(1-d*.012)-Math.sign(x)*jamb,
        y+(Math.min(0,y+6.0)*.018+.105)*d,58.20-d];
    }));
    // Distinct upper and lower walls pick up different amounts of reflected light.
    const skin=tunnel('Cast return inside trapezoidal front duct',rings,[interior,glazedLip,cornerReturn]);
    const geom=skin.geometry;
    const floorEdge=outline.findIndex((a,k)=>{
      const b=outline[(k+1)%outline.length];
      return Math.abs(a[1]+10.58)<.003&&Math.abs(b[1]+10.58)<.003&&Math.abs(a[0]-b[0])>7;
    });
    assignWalls(geom,rings.length-1,outline.length,(row,k)=>{
      if(k===floorEdge)return -1;
      const next=(k+1)%outline.length;
      return (outline[k][1]+outline[next][1])*.5 < -9.25 ? (row===0?1:2):0;
    });
    const x=i===0?-139.00:139.00;
    if(floorEdge>=0) {
      // A tiny dark bore is visible in the actual photographed floor. Mesh the
      // inclined floor around it so the entrance stays flush at grazing angles.
      const next=(floorEdge+1)%outline.length,points=[rings[0][floorEdge],rings[0][next],
        rings.at(-1)[next],rings.at(-1)[floorEdge]];
      const sill=polygon(T,points.map(([xx,,zz])=>[xx,-zz]));
      sill.holes.push(circle(T,x,-56.05,.53));
      const sillGeo=new T.ShapeGeometry(sill);
      sillGeo.rotateX(-Math.PI/2);
      const p=sillGeo.attributes.position;
      for(let k=0;k<p.count;k++)p.setY(k,-10.58+.024*(58.20-p.getZ(k)));
      sillGeo.computeVertexNormals();
      mesh('Slope of front pocket floor with drilled bore',sillGeo,cornerReturn);
      disc('Blind bore bottom in front duct',.52,.08,recess,[x,-11.13,56.05],[0,1,0],undefined,24);
      const bore=new T.CylinderGeometry(.53,.51,.61,24,1,true);
      mesh('Counterbore inside corner pocket floor',bore,interior).position.set(x,-10.83,56.05);
    }
    // Leave metal behind the full sight cone. The opening itself is in the
    // apron; cropping its blind stop to the same outline leaks the side gasket.
    flushFloor('Blind wall beyond the front duct sill',rounded(T,cx-12.22,-12.09,24.44,10.15,1.1),54.50,recess);
  }
  const slotRings=[[58.22,1.39],[57.70,1.32],[56.75,1.22],[54.38,1.14]];
  const slot=tunnel('Routed inner wall of the long front slot',slotRings.map(([z,r])=>
    capsule(-111.72,111.72,-7.70,r).map(([x,y])=>[x,y,z])),[interior,darkReturn]);
  const n=slotRings.length, ringSize=slot.geometry.attributes.position.count/n;
  assignWalls(slot.geometry,n-1,ringSize,(_,i)=>slot.geometry.attributes.position.getY(i)<-8.0?1:0);
  flushFloor('Dark blind end seen through the long front opening',fullSlot,54.20,recess);
  const lowerLip=(rise,retreat)=>outward([
    [-14.04,58.45],[-14.03,59.74-retreat],[-14.49+rise*.5,59.52-retreat],
    [-14.98+rise,58.90-retreat],[-14.98+rise,57.90]]);
  rail('Rolled lower apron fading into both bottom corner fillets',
    [[-144.31,.7,.46],[-144.0,.30,.18],[-143.45,0,0],[143.45,0,0],[144.0,.30,.18],[144.31,.7,.46]]
      .map(([x,r,s])=>[x,lowerLip(r,s)]),shell);

  // Rear key-well lip. The narrow middle land and return are visible behind the
  // number row. Three separate milled pads follow that crown on the right.
  const rearZy=[[-60.11,-1.03],[-60.11,1.32],[-59.74,2.0],[-58.48,2.96],
    [-58.12,3.04],[-52.11,3.04],[-51.78,2.97],[-50.09,1.26],[-49.78,1.10],
    [-47.30,1.10],[-46.38,1.02],[-46.06,.70],[-46.02,-1.15]];
  // At Backspace the two shelves bend into the cheek with different tool
  // radii. The outer rear arris recedes under the clipped corner of the wall.
  // Each station measures the retreat at the back and the two forward radii.
  const rearShoulder=[
    [-76.50,0,0,0],...shoulderStations.slice(0,6).map(x=>[x,0,0,0]),[141.55,.02,0,0],
    [142.09,.13,.02,.07],[142.72,.31,.09,.27],
    [143.33,.59,.25,.60],[143.82,.93,.55,1.09],
    [144.23,1.28,1.02,1.90],[144.52,1.55,1.72,2.55],
    [144.73,1.85,2.73,3.06],[145.16,2.28,3.30,3.35],
    [145.52,2.66,3.30,3.35]
  ];
  const backCrown=rail('Rear crown, radiused right-hand pocket and return to Backspace tower',
    rearShoulder.map(([x,back,inner,front])=>[x,outward(rearZy.flatMap(([z,y],k)=>{
      const inset=inner+.36*T.MathUtils.smoothstep(x,136.8,144.7);
      const dz=k<=4?back:k<=8?inset:front;
      // The cheek is level with the high outside of the machined ledge. Its
      // dipped key-well surface rises only in the last 3 mm across the lip.
      // Let the terminal wall die inside the tower. Both top faces are
      // coincident at the join, where the derivative of this inset is zero.
      const bury=.060*T.MathUtils.smoothstep(x,144.71,145.52);
      const seat=rearHeight(x,z+dz)-bury;
      const blend=T.MathUtils.smoothstep(x,141.62,144.71);
      const flat=k===0||k===12;
      const h=flat ? y : k>6 ? y+(seat-y)*blend : seat+(y-3.04)*(1-blend);
      if(k!==4)return [[h,z+dz]];
      // Sample the curved land in both directions. A single diagonal from
      // back to front cuts across the fillet, making a step at the tower.
      return Array.from({length:16},(_,i)=>{
        const station=z+back+(rearZy[5][0]+inset-z-back)*i/16;
        return [rearHeight(x,station)-bury,station];
      });
    }))]),shell);
  smoothFillets(backCrown.geometry);
  const rightPad=[[-58.73,2.93],[-58.38,3.26],[-51.75,3.26],[-51.48,3.01],
    [-51.83,2.93],[-58.15,2.88]];
  for(const x of [110.33,116.13,121.93])
    yzRail('One of three square-cut registration lands',x-1.43,x+1.43,rightPad,lip);

  const bedSection=[[-60.0,-1.2],[-60.0,1.35],[-59.0,2.18],[-57.92,2.18],
    [-57.92,.48],[-49.67,.48],[-49.67,.96],[-46.58,.96],[-46.02,.48],[-46.02,-1.20]];
  rail('Escape badge saddle with a clipped and radiused outer pocket',[
    [-145.47,2.55,2.6,.35],[-144.72,1.85,1.89,.22],[-143.70,1.02,.93,.08],
    [-142.55,.28,.21,.01],[-141.28,0,0,0],[-76.47,0,0,0]
  ].map(([x,back,turn,lift])=>[x,outward(bedSection.map(([z,y],k)=>
    [y+(k===0||k===9?0:lift),z+(k<5?back:k>=7?turn:0)]))]),shell);
  const badgeFoot=2.34,markTop=7.24;
  const saddle=contour(T,[[-144.86,47.84],[-143.18,47.84],[-141.06,49.83],
    [-79.18,49.83],[-77.90,47.84],[-76.79,47.84],[-76.79,54.01],
    [-78.44,56.32],[-80.25,56.91],[-142.64,56.91],[-144.86,55.20]],.34);
  solid('Clipped support inside the Escape badge pocket',saddle,badgeFoot-.49,lining,
    'horizontal',[0,.49,0],.03);

  const xl=badgeEndX,xr=-79.65,zNear=-47.72,zFar=-56.99;
  // Leave a raised shoulder following the end of the insert next to 3.
  // Use the same end curve at the foot and at the edge of the seat.
  const relief=t=>3.27*t**1.91;
  // Continue the rear crown section into the milled pocket. Run the rise
  // out inside the bridge so no vertical end plate protrudes at the 3 key.
  const capStations=[-83,-82.5,-82,-81.5,-81,-80.5,-80,
    ...Array.from({length:17},(_,i)=>xr+.10+3.36*.89*i/16),-76.50];
  const endLand=rail('Radiused continuation of rear shelf into badge pocket',
    capStations.map(x=>{
      const t=T.MathUtils.clamp((x-xr-.10)/3.36,0,.89);
      const edge=zFar-.13+relief(t);
      const fade=1-T.MathUtils.smoothstep(x,-83,-76.50);
      const surface=3.04-.50*fade;
      return [x,outward([[-.73,-59.98],[1.30,-59.98],[1.92,-59.68],
        [surface-.08,-58.48],[surface,-58.12],[surface,edge-.23],
        [surface-.05,edge-.09],[surface-.22,edge],[.38,edge],[-.73,edge-.3]])];
    }),shell);
  smoothFillets(endLand.geometry);
  // The rear edge meets the sloping end along a curve. Reserve a short run
  // of stations on the back so each horizontal section can follow that turn.
  const radiusEnd=.10,land=.86;
  const field=new T.Shape();
  field.moveTo(xl+radiusEnd,-zNear);
  field.lineTo(xr-radiusEnd,-zNear);
  field.quadraticCurveTo(xr,-zNear,xr,-zNear+radiusEnd);
  field.lineTo(xr,-zFar-radiusEnd);
  field.quadraticCurveTo(xr,-zFar,xr-radiusEnd,-zFar);
  for(let k=12;k>=0;k--)
    field.lineTo(xl+radiusEnd+(land-radiusEnd)*k/12,-zFar);
  field.quadraticCurveTo(xl,-zFar,xl,-zFar-radiusEnd);
  field.lineTo(xl,-zNear+radiusEnd);
  field.quadraticCurveTo(xl,-zNear,xl+radiusEnd,-zNear);
  // These orthogonal cuts follow the rectified macro of the silver unit and
  // the pink close-up. Optical bevels in the photographs are outside the loop.
  const glyph=ring=>contour(T,ring.map(([u,v])=>[-129.18+(u/badgeStamp.size[0]-.5)*18.42,
    52.38+(.5-v/badgeStamp.size[1])*3.96]),.045);
  for(const cut of badgeStamp.outlines)field.holes.push(glyph(cut));
  const grooveRight=xr-.085,grooveLeft=grooveRight-35.04;
  const grooveStart=50.06;
  for(let i=0;i<4;i++)field.holes.push(rounded(T,grooveLeft,grooveStart+i*1.05,grooveRight-grooveLeft,.67,.085));

  // One extrusion continues from the engraved land across both sloping ends.
  // Only the outer ring flares downwards. The cutter walls stay vertical.
  const thickness=markTop-badgeFoot;
  const badge=new T.ExtrudeGeometry(field,{depth:thickness,steps:12,curveSegments:12,
    bevelEnabled:true,bevelThickness:.032,bevelSize:.032,bevelSegments:3});
  const vertices=badge.attributes.position;
  // One oblique end plane intersects the curved rear wall. Both use the
  // same X coordinate, so there is no diagonal ridge across the end face.
  for(let index=0;index<vertices.count;index++){
    const along=vertices.getX(index),depth=vertices.getY(index);
    const drop=Math.max(0,thickness-vertices.getZ(index));
    if(along<xl+land){
      const weight=T.MathUtils.clamp((xl+land-along)/(land-radiusEnd),0,1);
      // Round into the vertical foot without a line across the exposed face.
      const t=drop/2.79;
      const flare=t<.82?t:1-Math.max(0,1.18-t)**2/.72;
      const x=along-weight*badgeRun*flare;
      vertices.setX(index,x);
      if(depth>-zFar-.20)vertices.setY(index,depth-badgeTurn(x));
    }else if(along>xr-((depth>55||depth<49)?.19:.045)){
      // At the 3 key the rear arris rounds into the end slope. The
      // grooved land remains straight over the full length of each cut.
      const t=Math.min(1,drop/(thickness*.80));
      const extension=t<.78?t:.89-(1-t)**2/.44;
      vertices.setX(index,along+3.36*extension);
      if(depth>-zFar-.20)vertices.setY(index,depth-relief(extension));
    }
  }
  badge.computeVertexNormals();
  smoothFillets(badge);
  badge.rotateX(-Math.PI/2).translate(0,badgeFoot,0);
  const alloy=finish('#d6bbb0',.50,.83);
  alloy.name='Bead-blasted badge';
  mesh('Machined top badge with four flutes and recessed model mark',badge,alloy);
  // Keep the bottom of each blind cut inside the metal even where the
  // end face rolls away from the rear edge of the plate.
  for(const hole of field.holes)
    solid('Backing of blind cut in badge',hole,.49,alloy,'horizontal',[0,markTop-1.02,0],0);
  const shadowOfStamp=finish('#827273',.70,.31);
  for(const ring of badgeStamp.outlines)
    solid('Satin cut floor of the recessed alloy mark',glyph(ring),.045,shadowOfStamp,
      'horizontal',[0,markTop-.395,0],0);
  for(const counter of badgeStamp.counters)
    solid('Raised island inside engraved badge glyph',glyph(counter),.53,alloy,
      'horizontal',[0,markTop-.54,0],.012);
  for(let i=0;i<4;i++) {
    const y=markTop-.45,z0=-grooveStart-.335-i*1.05;
    // V-shaped valley adjoining two metallic cutter marks inside the real slot.
    const yz=outward([[y+.22,z0-.35],[y+.06,z0],[y+.22,z0+.35],[y-.11,z0+.35],[y-.11,z0-.35]]);
    rail('Angled bottom of badge flute',[[grooveLeft,yz],[grooveRight,yz]],dullRose);
  }
  // Rear face. The end of the four flutes, vertical panel joint, broad socket
  // counterbore, inner rounded tunnel and ivory gasket are all visible together.

  // The insert reaches the lower ledge. A short unfluted land meets its left end
  // across a fine manufacturing seam. The pink unit uses shell-matched finishes.
  const rearPlate=new T.Shape();
  rearPlate.moveTo(-82,-19.72);
  rearPlate.lineTo(140.90,-19.72);
  rearPlate.quadraticCurveTo(142.98,-19.72,142.98,-17.68);
  rearPlate.lineTo(142.98,-6.75);
  rearPlate.quadraticCurveTo(142.98,-4.70,140.90,-4.70);
  rearPlate.lineTo(-82,-4.70);
  rearPlate.closePath();
  const left=-70.14,right=129.92, radius=1.035,plateZ=-58.60;
  const heights=[-17.02,-13.85,-10.68,-7.51];
  for(const h of heights)rearPlate.holes.push(polygon(T,capsule(left,right,h,radius)));
  const screws=[[-76.32,-16.86],[-76.32,-7.53],[136.68,-16.86],[136.68,-7.53]];
  for(const [x,y] of screws)rearPlate.holes.push(circle(T,x,y,2.08));
  solid('Shell-matched rear insert with four ball-milled seat apertures',rearPlate,.12,shell,
    'vertical',[0,0,plateZ],0);
  const rearCarve=shell.clone();rearCarve.side=T.DoubleSide;
  rearCarve.onBeforeCompile=shell.onBeforeCompile;rearCarve.customProgramCacheKey=shell.customProgramCacheKey;
  for(const h of heights){
    // A ball end mill leaves both a cylindrical concavity along the run and a
    // spherical return at either tip. The bottom terminates on a narrow flat.
    const rings=Array.from({length:13},(_,i)=>{
      const a=i/12*(Math.PI/2-.019);
      return capsule(left,right,h,radius*Math.cos(a)).map(([x,y])=>[x,y,plateZ+.12+Math.sin(a)*1.03]);
    });
    tunnel('Concave flute with hemispherical ends',rings,rearCarve);
    flushFloor('Bottom tangent of the milled flute',polygon(T,capsule(left,right,h,.024)),plateZ+1.145,shell);
  }
  function rearScrew(x,y) {
    const loop=(r,z,n=40)=>Array.from({length:n},(_,i)=>[x+r*Math.cos(i*2*Math.PI/n),
                                                       y+r*Math.sin(i*2*Math.PI/n),z]);
    tunnel('Flared counterbore around rear plate fixing',
      [loop(2.08,plateZ+.12),loop(1.86,plateZ+.38),loop(1.78,plateZ+.79)],dullRose);
    const disk=new T.Shape();disk.absarc(x,y,1.71,0,Math.PI*2);
    const lobes=Array.from({length:60},(_,i)=>{
      const a=Math.PI*2*i/60, r=.63+.125*Math.cos(6*a);
      return [x+r*Math.cos(a),y+r*Math.sin(a)];
    });
    disk.holes.push(polygon(T,lobes));
    solid('Slightly sunk nickel screw with six-lobe drive',disk,.18,nickel,'vertical',
      [0,0,plateZ+.39],.036);
    flushFloor('Dark socket drive floor',polygon(T,lobes),plateZ+.81,recess);
    tunnel('Bright turning on the fastener head',[loop(1.71,plateZ+.41),
      loop(1.64,plateZ+.32),loop(1.48,plateZ+.32)],nickel);
  }
  for(const [x,y] of screws)rearScrew(x,y);

  const bed=rounded(T,-143.45,-20.02,286.9,15.80,2.0);
  bed.holes.push(rounded(T,-141.96,-19.32,31.92,14.29,1.82));
  solid('Floor of rear pocket, USB opening',bed,.76,lining,'vertical',[0,0,-56.80],.10);
  const landing=contour(T,[[-109.66,-19.30],[-82.26,-19.30],[-82.26,-5.08],[-109.66,-5.08]],.23);
  solid('Unfluted rear panel land beside the USB counterbore',landing,.87,shell,'vertical',
    [0,0,plateZ+.03],.085);
  const collar=rounded(T,-143.35,-19.88,33.62,15.40,1.89);
  const outerPocket=rounded(T,-141.65,-19.25,31.69,14.17,1.50);collar.holes.push(outerPocket);
  solid('Shallow rim of the outer USB counterbore',collar,.37,lining,'vertical',[0,0,-58.53],.095);

  function pocketWall(shape,center,start,end,shrink,material,name) {
    const outline=cleanOutline(shape);
    const ring=(z,sx,sy)=>outline.map(([x,y])=>[center[0]+(x-center[0])*sx,
                                               center[1]+(y-center[1])*sy,z]);
    tunnel(name,[ring(start,1,1),ring(start+.44,.99,.98),ring(end-.35,shrink[0],shrink[1]),
      ring(end,shrink[0]-.012,shrink[1]-.021)],material);
  }
  const innerWell=rounded(T,-133.20,-18.43,16.83,10.76,2.95);
  const step=rounded(T,-142.18,-19.55,32.39,14.77,1.55);
  step.holes.push(innerWell);
  solid('Set-back shoulder surrounding USB access tunnel',step,.51,shell,'vertical',
    [0,0,-54.98],.14);
  const innerFinish=lining.clone();innerFinish.side=T.DoubleSide;
  pocketWall(outerPocket,[-125.8,-12.16],-58.09,-55.09,[.979,.94],innerFinish,
             'Coved returns of wide connector recess');
  pocketWall(innerWell,[-124.78,-13.05],-54.49,-50.47,[.94,.88],innerFinish,
             'Rounded deeper throat leading to silicone socket');
  const silicone=rounded(T,-134.29,-19.25,18.88,12.17,3.12);
  const portCenter=[-124.89,-14.38], [px,py]=portCenter;
  silicone.holes.push(rounded(T,px-4.77,py-1.82,9.54,3.64,1.63));
  solid('Ivory isolation gasket at back of USB tunnel',silicone,.72,foam,'vertical',
    [0,0,-50.28],.09);
  const port=rounded(T,px-4.70,py-1.76,9.40,3.52,1.55);
  port.holes.push(rounded(T,px-4.32,py-1.43,8.64,2.86,1.25));
  solid('USB-C metal shell',port,1.17,metal,'vertical',[0,0,-50.01],.054);
  flushFloor('USB-C dark internal chamber',rounded(T,px-4.42,py-1.62,8.84,3.24,1.30),-48.48,recess);
  const tongue=rounded(T,px-3.21,py-.29,6.42,.58,.20);
  solid('USB-C centre tongue',tongue,1.10,shoe,'vertical',[0,0,-49.26],.042);
}
