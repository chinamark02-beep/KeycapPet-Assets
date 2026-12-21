// The underside datum follows the rectified owner's photograph. Viewed from below,
// a point (u,v) measures millimetres right and down from its upper-left corner.
import lettering from './weight-stencil.json';
import {buildPanReturn} from './pan-return.js';

export function buildUnderside(T, base, tools, materials) {
  const {solid,rounded}=tools;
  const {shell,lip,lining,rose}=materials;
  buildPanReturn(T,base,shell);
  const face=new T.Group();
  face.name='Underside survey datum';
  face.position.set(148.95,0,-60.45);
  face.rotation.y=Math.PI;
  base.add(face);
  const makeMaterial=(color,roughness,metalness)=>new T.MeshStandardMaterial({color,roughness,metalness});
  const reveal=makeMaterial('#957e7e',.61,.36);
  const alloy=makeMaterial('#ead7d0',.48,.46);
  const polish=makeMaterial('#bab9b8',.082,.98);
  const elastomer=makeMaterial('#dae7e0',.84,.025);
  const medallion=makeMaterial('#c8c9ca',.50,.61);
  const ringFinish=makeMaterial('#e3bbb6',.35,.54);
  for(const sprayed of [alloy,medallion]){
    sprayed.onBeforeCompile=rose.onBeforeCompile;
    sprayed.customProgramCacheKey=rose.customProgramCacheKey;
  }
  const fastener=makeMaterial('#acaeae',.30,.88);
  const socketFloor=makeMaterial('#3a3435',.69,.22);
  function part(name,outline,y,height,bevel,mat=shell) {
    return solid(name,outline,height,mat,'horizontal',[0,y,0],bevel,face);
  }
  function rect(x,y,w,h,r) {return rounded(T,x,y,w,h,r);}
  function turnedDisk(x,y,r) {
    const path=new T.Shape();
    for(let i=0;i<128;i++){
      const a=i*Math.PI/64;
      path[i?'lineTo':'moveTo'](x+r*Math.cos(a),y+r*Math.sin(a));
    }
    path.closePath();
    return path;
  }
  function insetHole(shape,x,y,r) {
    shape.holes.push(turnedDisk(x,y,r));
  }
  // A small SVG path vocabulary preserves the centreline curves of the punch
  // and the sloping blade ends. The outline is converted into real cut walls.
  function drawing(path, sx=1, sy=sx, tx=0, ty=0) {
    const words=path.match(/[MLQCZ]|-?(?:\d+(?:\.\d*)?|\.\d+)/g);
    const shape=new T.Shape();
    let i=0;
    const point=()=>[tx+Number(words[i++])*sx,ty+Number(words[i++])*sy];
    while(i<words.length) {
      switch(words[i++]) {
        case 'M':shape.moveTo(...point());break;
        case 'L':shape.lineTo(...point());break;
        case 'Q':shape.quadraticCurveTo(...point(),...point());break;
        case 'C':shape.bezierCurveTo(...point(),...point(),...point());break;
        case 'Z':shape.closePath();break;
      }
    }
    return shape;
  }
  const footX=[28.7,268.1],footV=[5.45,112.55];
  const button=[273.5,26.8];
  const recesses=[[113.48,7.48,70.43,6.80,3.36],
    [10.95,47.0,3.55,12.7,.58],[282.65,47.0,3.55,12.7,.58]];
  function openSlots(shape,pad) {
    for(const [x,y,w,h,r] of recesses)
      shape.holes.push(rect(x-pad,y-pad,w+2*pad,h+2*pad,r+pad));
  }
  // The cast tray fits between the side shoes. Only the thin sole reaches
  // under their outer edges; a full-width casting would cover the lateral screws.
  const tray=drawing(`
    M8 2.30 L289.90 2.30 Q290.64 2.30 291.13 2.80 L293.34 5.06 Q293.90 5.65 293.90 6.6
    L293.90 114.12 Q293.90 115.07 293.32 115.93 L292.04 117.78 Q291.50 118.50 290.56 118.50
    L7.34 118.50 Q6.40 118.50 5.86 117.78 L4.58 115.93 Q4 115.07 4 114.12
    L4 6.6 Q4 5.65 4.56 5.06 L6.77 2.80 Q7.26 2.30 8 2.30 Z`);
  tray.holes.push(rect(45.1,33.75,207.6,33.4,4.45));
  insetHole(tray,...button,9.65);
  openSlots(tray,.49);
  part('Lower pan with routed weight and control wells',tray,.55,2.85,.5);
  const sill=drawing(`
    M6.75 1.55 L291.15 1.55 Q292.20 1.55 292.92 2.25 L294.92 4.22 Q295.65 5.00 295.65 6.10
    L295.65 114.73 Q295.65 115.85 295.0 116.65 L293.50 118.50 Q292.92 119.20 291.98 119.20
    L5.92 119.20 Q4.98 119.20 4.40 118.50 L2.90 116.65 Q2.25 115.85 2.25 114.73
    L2.25 6.10 Q2.25 5.00 2.98 4.22 L4.98 2.25 Q5.70 1.55 6.75 1.55 Z`);
  sill.holes.push(rect(45.2,33.7,207.45,33.6,4.45));
  for(const x of footX) for(const y of footV) sill.holes.push(rect(x-16.55,y-2.7,33.1,5.4,1.45));
  insetHole(sill,...button,9.68);
  openSlots(sill,.28);
  part('Underside recess floor and continuous outer sill',sill,.11,.52,.17,lining);
  for(const [x,y,w,h,r] of recesses)
    part('Floor of blind machined slot',rect(x-.25,y-.25,w+.5,h+.5,r+.25),.26,.67,.12,lining);

  // Each end field wraps around the weight shoulder. A split runs horizontally
  // from the outer jamb to the plinth, not behind the removable weight.
  function wing(path,flip=false) {return drawing(path,flip?-1:1,1,flip?297.9:0,0);}
  const rearShoulder='M1.48 40.81 L1.48 5.35 Q1.48 4.56 1.96 3.96 L4.29 1.29 Q4.78 .74 5.50 .74 L55.8 .74 L55.8 9.55 L10.7 9.55 Q3.7 9.55 3.7 16.3 L3.7 40.81 Z';
  const upperBay='M6.9 42.20 L6.9 16.8 Q6.9 12.4 11.40 12.40 L55.8 12.4 L55.8 32.7 L49.6 32.7 Q42.7 32.7 42.7 39.4 L42.7 42.2 Z';
  const lowerBay='M6.95 43.9 L42.7 43.9 L42.7 62.6 Q42.7 68.65 48.5 68.65 L49.4 68.65 L49.4 86.95 L10.8 86.95 Q6.95 86.95 6.95 82.7 Z';
  const wingMargin='M4.68 90.35 L4.68 41.12 L4.68 16.7 Q4.68 10.48 10.75 10.48 L55.98 10.48 L55.98 .92 L59.55 .92 L59.55 32.64 L56.39 32.64 L56.39 11.88 L11.37 11.88 Q6.55 11.88 6.55 16.7 L6.55 42.42 L42.7 42.42 L42.7 43.67 L6.55 43.67 L6.55 82.9 Q6.55 87.48 10.74 87.48 L59.8 87.48 L59.8 90.35 Z';
  for(const flip of [false,true]){
    const outside=wing(rearShoulder,flip);
    const u=footX[flip?1:0];
    outside.holes.push(rect(u-16.55,2.72,33.10,5.48,1.40));
    part('Rear corner with inset foot seat',outside,-.34,.54,.18);
    // The side castings provide the exposed sole, including the sloping heel
    // underneath both clevis screws. This land only joins their inboard edge.
    part('Lower sole land between two side shoe joints',
      wing('M3.45 41.35 L4.28 41.35 L4.28 94.36 L3.45 94.36 Z',flip),-.07,.42,.10);
    part('Wraparound raised rim at ends of underside',wing(wingMargin,flip),-.62,.74,.21,lip);
    const upper=wing(upperBay,flip);
    if(flip) insetHole(upper,...button,9.44);
    part('Rear end panel with radiused corner at weight',upper,-.25,.55,.17);
    const lower=wing(lowerBay,flip);
    lower.holes.push(rect(...recesses[flip?2:1]));
    part('Front end panel with recessed inspection slot',lower,-.25,.55,.17);
  }
  // The cover's four open screw seats end against this narrow turned edge.
  // The corner seams continue to the face of the front wall at either end.
  const tip=drawing('M4.68 118.10 L293.22 118.10 L293.22 119.36 Q293.22 119.74 292.76 119.74 L5.14 119.74 Q4.68 119.74 4.68 119.36 Z');
  part('Narrow underside return of the transverse front apron',tip,-.15,.46,.12);
  const centerRibs=rect(60.22,.93,177.43,31.69,.36);
  centerRibs.holes.push(rect(60.52,19.15,176.66,8.62,.16));
  centerRibs.holes.push(rect(...recesses[0]));
  part('Rear central field with five parallel milled grooves',centerRibs,-.39,.62,.16);
  // Five ball-end passes make a continuous scalloped surface, with rounded
  // troughs and smooth runout against the narrow end lands.
  const fluteVertices=[],fluteIndices=[];
  const crossSamples=80;
  const ends=[60.51,60.68,60.93,61.22,236.48,236.77,237.02,237.19];
  ends.forEach((u,i)=>{
    const runout=[0,.23,.74,1,1,.74,.23,0][i];
    for(let j=0;j<=crossSamples;j++){
      const v=19.13+8.66*j/crossSamples;
      const phase=(j/crossSamples)*Math.PI*10;
      const flute=.24*(1-Math.cos(phase));
      fluteVertices.push(u,-.54+flute*runout,-v);
    }
  });
  for(let i=1;i<ends.length;i++)for(let j=0;j<crossSamples;j++){
    const a=(i-1)*(crossSamples+1)+j,b=a+crossSamples+1;
    fluteIndices.push(a,a+1,b,b,a+1,b+1);
  }
  const fluteGeometry=new T.BufferGeometry();
  fluteGeometry.setAttribute('position',new T.Float32BufferAttribute(fluteVertices,3));
  fluteGeometry.setIndex(fluteIndices);fluteGeometry.computeVertexNormals();
  const flutedSurface=new T.Mesh(fluteGeometry,shell);
  flutedSurface.name='Rounded walls and runout of five longitudinal flutes';
  flutedSurface.receiveShadow=true;flutedSurface.castShadow=true;face.add(flutedSurface);
  const centerFront=drawing('M60.25 68.57 L237.60 68.57 L237.60 87.03 L222.60 87.03 L222.60 84.56 Q222.60 79.22 217.1 79.22 L80.86 79.22 Q74.84 79.22 74.84 84.80 L74.84 87.03 L60.25 87.03 Z');
  part('Central step with open-ended radiused recess',centerFront,-.42,.57,.20);
  const tongue=drawing('M76.40 87.01 L76.40 84.7 Q76.40 80.80 80.67 80.80 L217.12 80.80 Q221.19 80.80 221.19 84.66 L221.19 87.01 Z');
  part('Tongue inside open-ended recess',tongue,-.24,.52,.31,lip);
  part('Shelf across front end of central recess',rect(59.70,87.59,178.52,2.76,.22),-.58,.66,.17,lip);
  for(const x of [50.54,241.07]){
    // Eight pockets are cut into a continuous rail, with half-height
    // runouts at the ends and no exposed seam beneath the last cut.
    const grip=rect(x-.32,68.55,6.24,18.44,.42);
    for(let k=0;k<8;k++){
      const y=69.42+k*2.25;
      grip.holes.push(rect(x,y,5.60,1.36,.25));
      part('Rounded floor within grip cut',rect(x-.05,y-.05,5.7,1.46,.30),-.20,.36,.065,lining);
    }
    part('Service grip with eight shallow transverse cuts',grip,-.68,.90,.135);
  }

  // Real recessed annulus with a chamfered lip and the characteristic key/notch.
  const bezelSection=[[9.43,.98],[9.43,-.24],[9.33,-.39],[9.16,-.39],[8.04,.31],[7.91,.52],[7.91,1.05]];
  const bezelProfile=bezelSection.map(([r,y])=>new T.Vector2(r,y));
  const bezel=new T.Mesh(new T.LatheGeometry(bezelProfile,128),ringFinish);
  bezel.name='Turned and bevelled inner wall of round control pocket';
  bezel.material.side=T.DoubleSide;
  bezel.position.set(button[0],0,-button[1]);face.add(bezel);
  const cover=turnedDisk(...button,7.94);
  part('Fine matte face of recessed circular control',cover,.68,.51,.21,medallion);
  part('Control tab tongue at three oclock',rect(button[0]+4.65,button[1]-1.19,4.20,2.38,.59),.13,.72,.18,medallion);

  const weightRim=rect(43.15,32.80,211.55,35.70,5.80);
  weightRim.holes.push(rect(45.94,34.61,206.04,31.64,4.02));
  part('Stepped rim around underside weight pocket',weightRim,-.72,1.04,.46,lip);
  const seal=rect(45.63,34.28,206.75,32.42,4.16);
  seal.holes.push(rect(46.42,35.00,205.11,30.94,3.64));
  part('Setback reveal between weight and carrier',seal,-.64,.86,.11,reveal);
  const plate=rect(46.21,34.85,205.43,31.13,3.65);
  // The left and right end slots have the same downward slant. The large
  // trapezoid is inboard on both sides; the small triangular port is outboard.
  const windows=[
    'M50.32 45.19 Q50.32 44.60 50.99 44.95 L64.92 58.43 Q65.87 59.65 64.23 59.65 L51.37 59.65 Q50.32 59.65 50.32 58.54 Z',
    'M56.44 42.09 Q55.34 41.00 57.39 41.00 L83.68 41.00 Q84.80 41.00 84.80 42.22 L84.80 58.47 Q84.80 59.67 83.66 59.67 L73.82 59.67 Q73.01 59.67 72.30 59.03 Z',
    'M213.43 42.16 Q213.43 41.00 214.68 41.00 L224.02 41.00 Q224.91 41.00 225.58 41.68 L241.54 58.06 Q242.80 59.67 240.77 59.67 L214.62 59.67 Q213.43 59.67 213.43 58.44 Z',
    'M233.33 42.61 Q232.03 41.00 234.12 41.00 L246.88 41.00 Q248.00 41.00 248.00 42.16 L248.00 55.30 Q248.00 57.20 246.58 55.84 Z'
  ];
  for(const path of windows)plate.holes.push(drawing(path));
  for(const path of lettering)plate.holes.push(drawing(path,.1,.1,82,33));
  const mirror=part('Mirror-polished weight behind stencil and four piercing windows',
    rect(46.4,35.0,205.1,30.9,3.4),1.00,.30,.16,polish);
  mirror.userData.lightTransfer=.22;
  part('Rose weight cover with pierced windows and stencil lettering',plate,-1.60,2.12,.09,alloy);

  // The front service strip has U-shaped scallops open towards the front edge.
  function screwSeat(x) {
    const s=new T.Shape();
    s.moveTo(x-2.10,117.72);s.lineTo(x-2.10,115.62);
    s.absarc(x,115.62,2.10,Math.PI,2*Math.PI,false);
    s.lineTo(x+2.1,117.72);s.closePath();return s;
  }
  // Each seat opens into the lower edge; build them into the outer profile
  // directly to avoid shared edges in the face triangulation.
  const screws=[11.0,106.57,191.35,287.3];
  const frontFace=new T.Shape();
  frontFace.moveTo(4.68,90.99);frontFace.lineTo(293.0,90.99);frontFace.lineTo(293.0,117.68);
  for(const x of screws.slice().reverse()){
    frontFace.lineTo(x+2.10,117.68);frontFace.lineTo(x+2.10,115.62);
    frontFace.absarc(x,115.62,2.10,0,-Math.PI,true);frontFace.lineTo(x-2.10,117.68);
  }
  frontFace.lineTo(4.68,117.68);frontFace.closePath();
  for(const x of footX) frontFace.holes.push(rect(x-16.65,109.85,33.3,5.45,1.37));
  part('Front service panel with four open fastener scallops',frontFace,-.65,.88,.20);
  for(const x of screws){
    part('Back wall of front service fastener seat',screwSeat(x),-.10,.46,.12,lining);
    const head=new T.Shape();head.absarc(x,115.62,1.52,0,Math.PI*2,false);
    const hex=new T.Path();
    for(let n=0;n<6;n++){
      const a=n*Math.PI/3;hex[n?'lineTo':'moveTo'](x+.65*Math.cos(a),115.62+.65*Math.sin(a));
    }
    hex.closePath();head.holes.push(hex);
    part('Recessed service screw with machined socket',head,-.52,.45,.10,fastener);
    const bore=new T.Shape();bore.absarc(x,115.62,.73,0,2*Math.PI,false);
    part('Blind floor of service screw socket',bore,-.18,.16,.02,socketFloor);
  }
  // Smooth ridges belong to a single moulding. The waved top flows into its
  // rolled sidewall and is tangent to the soft end caps.
  const vertices=[],indices=[];
  const sections=120,half=16.05,side=2.12,r=1.21;
  const across=[[-1,.75],[-1,.35],[-.94,.11],[-.76,.02],[-.42,0],[0,0],
                [.42,0],[.76,.02],[.94,.11],[1,.35],[1,.75]];
  for(let i=0;i<=sections;i++){
    const u=(i/sections*2-1)*half;
    const cap=Math.max(0,Math.abs(u)-half+r);
    const width=side-r+Math.sqrt(Math.max(0,r*r-cap*cap));
    const crest=(1+Math.cos(u*2*Math.PI/2.64))*.5;
    const fade=Math.min(1,(half-Math.abs(u))/.76);
    for(const [t,roll] of across) {
      const raised=crest*fade*(1-.63*t*t);
      vertices.push(u,-1.55-.29*raised+roll+.20*(1-fade),-width*t);
    }
  }
  const cols=across.length;
  for(let i=0;i<sections;i++)for(let j=0;j<cols-1;j++){
    const a=i*cols+j,b=a+cols;indices.push(a,a+1,b,b,a+1,b+1);
  }
  for(const i of [0,sections]){
    const first=i*cols, centre=vertices.length/3;
    vertices.push(i===0?-half:half,-.78,0);
    for(let j=0;j<cols-1;j++){
      if(i===0)indices.push(first+j+1,first+j,centre);
      else indices.push(first+j,first+j+1,centre);
    }
  }
  const padGeometry=new T.BufferGeometry();
  padGeometry.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  padGeometry.setIndex(indices);
  padGeometry.computeVertexNormals();
  for(const x of footX)for(const v of footV) {
    const pad=new T.Mesh(padGeometry,elastomer);
    pad.name='Ribbed elastomer foot with continuous moulded crown';
    pad.position.set(x,0,-v);
    pad.castShadow=true;pad.receiveShadow=true;face.add(pad);
  }
}
