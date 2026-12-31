import { KEY_SPECS } from '../../../../keycaps/Kick75-nSA/3d/model/caps-data.js';
import {lowerWall,clearRail} from './lower-wall.js';
import {addCoverPrint} from './cover-print.js';
import plateCad from './switch-plate.json';

// Dimensions in mm. Local y=0 is the underside of a resting cap skirt.
// +z points at the user. The complete assembly is pitched together in the viewer.
// NuPhy Kick75 low-profile: 333 x 143.3 mm, typing angles 6 / 12 degrees.
export const CASE_WIDTH = 333, CASE_DEPTH = 143.3, CASE_PITCH = 6;
// NuPhy V1 low-profile side drawing: feet folded, case only. Heights
// exclude caps, dial and rubber feet and refer to the rounded shoulders.
export const FRONT_CASE_HEIGHT=16.4, REAR_CASE_HEIGHT=28.9;
const pitch = 19.05 / 72;
const toX = x => (x - 630) * pitch;
const toZ = y => (y - 270) * pitch;
const landmarks = {
  knob: {cx:1181, cy:79, radius:41}, badge:{x:1210, y:354, w:37, h:78}, led:{cx:1205, cy:394}
};

export function makeCase(THREE, layout = {keys:KEY_SPECS, anchors:landmarks}) {
  const group = new THREE.Group();
  group.name = 'Kick75 · low-profile polycarbonate case';
  const tilt = THREE.MathUtils.degToRad(CASE_PITCH);
  const sin=Math.sin(tilt),cos=Math.cos(tilt);
  const shoulderInset=6.0,shoulderSpan=CASE_DEPTH-2*shoulderInset;
  const centreRoof=1.52, upperCaseHeight=9.35;
  const bodyDatum=centreRoof*cos-(FRONT_CASE_HEIGHT+REAR_CASE_HEIGHT)/2;
  const roof=z=>centreRoof+z*(sin-(REAR_CASE_HEIGHT-FRONT_CASE_HEIGHT)/shoulderSpan)/cos;
  const seamAt=z=>roof(z)-upperCaseHeight;
  // The moulded floor lies above the four resting silicone pads. Datum is
  // the floor skin, not the desk or an arbitrary origin at the switch bed.
  const bottom=z=>(bodyDatum+sin*z)/cos-1.41;
  const mat = (name, color, roughness, options={}) => new THREE.MeshStandardMaterial({name,color,roughness,...options});
  // Millimetre scene. The exposed PC is a single uncoated dielectric.
  // Refract the backing and fittings through the shell; diffuse alpha alone
  // loses parallax and turns a clear rim into a pale opaque-looking stripe.
  const clearPC = (name,rough,thickness) => new THREE.MeshPhysicalMaterial({name,
    color:0xffffff,metalness:0,roughness:rough,ior:1.585,specularIntensity:1,
    transmission:.986,thickness,attenuationDistance:85,attenuationColor:0xe6eef0,
    transparent:true,opacity:1,depthWrite:false});
  const upper=clearPC('Clear PC · upper skin',.143,1.58);
  const walls=clearPC('Clear PC · rolled outer rail',.112,2.18);
  const ribs=clearPC('Clear PC · mould ribs and bosses',.15,1.30);
  const bossWindow=clearPC('Slightly frosted skin over recessed fastener',.168,.77);
  bossWindow.transmission=.946;
  // The ends seat against milky supports; the long edge spans a cavity.
  // Approximate scattering at the inner interface while preserving the
  // common outer Fresnel response, especially around the polished corners.
  for(const [material,scatter] of [[upper,.42],[walls,.30]]) {
    material.onBeforeCompile=shader=>{
      shader.vertexShader='varying vec2 kickShellXZ;\n'+shader.vertexShader.replace(
        '#include <begin_vertex>','#include <begin_vertex>\nkickShellXZ=position.xz;');
      shader.fragmentShader='varying vec2 kickShellXZ;\n'+shader.fragmentShader;
      const opticalPath=THREE.ShaderChunk.transmission_fragment.replace('material.transmission = transmission;',
        `float backedEnd=smoothstep(151.,157.,abs(kickShellXZ.x))*(1.-smoothstep(54.,70.,abs(kickShellXZ.y)));
         material.transmission=transmission*(1.-${scatter.toFixed(3)}*backedEnd);`);
      shader.fragmentShader=shader.fragmentShader.replace('#include <transmission_fragment>',opticalPath);
    };
    material.customProgramCacheKey=()=>'kick-shell-inner-scattering-'+scatter;
  }
  const seam = mat('PC case joint',0x879092,.59);
  const stiffener = mat('Internal moulded struts',0xc5cbcd,.56);
  const carrier = mat('Pale PC perimeter carrier',0xe6eaeb,.63);
  const metal = mat('Recessed fasteners',0x50565b,.56,{metalness:.46});
  const screwSteel=mat('Nickel fastener heads',0xcacecf,.34,{metalness:.76});
  const driveShadow=mat('Recess in fastener heads',0x676d70,.56,{metalness:.34});
  const pcPlate = mat('Grey switch well',0x71777a,.70);
  const base = mat('Light grey moulded PC',0xdcdde0,.61);
  const cover = mat('Satin grey magnetic cover',0xd3d5d1,.59);
  const pocket = mat('Recesses in lower housing',0xa4aaa9,.66);
  const tread = mat('Blue silicone feet',0x2364d0,.82);
  const redStrip = mat('Rear silicone strip',0xea4033,.76);
  const cornerInsert = new THREE.MeshPhysicalMaterial({name:'Green moulded corner insert',
    color:0x29b839,metalness:0,roughness:.29,ior:1.52,clearcoat:.15,clearcoatRoughness:.23});
  const dialRed = new THREE.MeshPhysicalMaterial({name:'Translucent red moulded dial',
    color:0xf12c26,roughness:.245,metalness:0,ior:1.56,transmission:.185,thickness:5.8,
    attenuationColor:0xd31009,attenuationDistance:3.4});
  const dialSeat = mat('Garnet dial cup',0x8a202c,.50);
  const brightAlloy = mat('Control surround',0x969f9b,.38,{metalness:.5});
  const indicator = mat('Unlit opal diffuser',0xe8edf0,.39);
  const satin = mat('Indicator plaque',0xd5d9db,.51,{metalness:.28});
  const yellow=mat('Golden yellow rear slide controls',0xf4b813,.42);

  // A Shape lives in x,-z. Extrusion in +Z becomes height after rotation.
  function rounded(path, x, z, w, d, r) {
    const left=x-w/2, right=x+w/2, top=-z+d/2, low=-z-d/2;
    r = Math.min(r,w/2-.0001,d/2-.0001);
    path.moveTo(left+r,low); path.lineTo(right-r,low);
    path.absarc(right-r,low+r,r,-Math.PI/2,0,false);
    path.lineTo(right,top-r); path.absarc(right-r,top-r,r,0,Math.PI/2,false);
    path.lineTo(left+r,top); path.absarc(left+r,top-r,r,Math.PI/2,Math.PI,false);
    path.lineTo(left,low+r); path.absarc(left+r,low+r,r,Math.PI,1.5*Math.PI,false); path.closePath();
    return path;
  }
  const rectangle = (x,z,w,d,r) => rounded(new THREE.Shape(),x,z,w,d,r);
  const hole = (x,z,w,d,r) => rounded(new THREE.Path(),x,z,w,d,r);
  function solid(name, shape, lower, thickness, material, bevel=.15, topAt=null) {
    const geo = new THREE.ExtrudeGeometry(shape,{depth:thickness,curveSegments:7,bevelEnabled:bevel>0,
      bevelSegments:2,bevelSize:bevel,bevelThickness:bevel,steps:1});
    geo.rotateX(-Math.PI/2);
    const pos = geo.getAttribute('position');
    if (typeof lower === 'function') {
      for (let i=0;i<pos.count;i++) {
        const z=pos.getZ(i), baseY=lower(z), localY=pos.getY(i);
        const y=topAt === null ? baseY+localY : baseY+localY/thickness*(topAt-baseY);
        pos.setY(i,y);
      }
      geo.computeVertexNormals();
    } else geo.translate(0,lower,0);
    const item = new THREE.Mesh(geo,material);
    item.name=name; item.castShadow=!material.transparent; item.receiveShadow=true;
    group.add(item); return item;
  }
  function cylinder(name,x,z,r,lower,height,material) {
    const mesh=new THREE.Mesh(new THREE.CylinderGeometry(r,r,height,48),material);
    mesh.name=name; mesh.position.set(x,lower+height/2,z); mesh.castShadow=true; mesh.receiveShadow=true;
    group.add(mesh); return mesh;
  }
  const w=CASE_WIDTH,d=CASE_DEPTH, corner=15.6;
  // The low-profile installation guide, p.4, supplies the underside orthographic
  // plan. Width and depth are scaled to the published envelope. Relief depths
  // and the folded-foot section are estimates from NuPhy's underside photos.
  const panW=w-2.0, panD=d-2.0;
  solid('Floor of underside relief',rectangle(0,0,panW-.35,panD-.35,corner-.7),
    z=>bottom(z)+3.20,1.10,pocket,.16);
  const skin=rectangle(0,0,panW,panD,corner-.65);
  const inlays=[];
  function inlay(name,x,z,width,depth,radius,height,thickness,material) {
    inlays.push({name,shape:rectangle(x,z,width,depth,radius),height,thickness,material});
  }
  // The two full-width joint lines and the relief slots are cut into the shell.
  // A shallow continuous floor behind them keeps every groove blind.
  for (const z of [-22.6,18.8]) skin.holes.push(hole(0,z,panW-1.4,.75,.32));
  inlay('Magnetic centre cover',0,-1.9,panW-.85,40.7,.45,1.44,.46,cover);
  for (const z of [26.8,31.8,36.8,41.8,46.8]) {
    skin.holes.push(hole(0,z,panW-2.2,2.75,1.37));
  }
  for (const x of [-117.5,117.5]) {
    skin.holes.push(hole(x,-47.5,35.5,36.3,2.15));
    inlay('Folded rear foot blade',x,-46.0,31.8,22.2,2.3,1.64,.96,base);
    for (const step of [-12.8,12.8]) {
      inlay('Guide score on folding foot',x+step,-48.9,.85,12.0,.40,1.50,.16,pocket);
    }
    // Open triangle on each foot identifies the lift edge in the installation guide.
    const triangle = new THREE.Shape(), tx=x, tz=-38.3;
    triangle.moveTo(tx,-tz+1.9); triangle.lineTo(tx+2.4,-tz-1.5);
    triangle.lineTo(tx-2.4,-tz-1.5); triangle.closePath();
    const centre = new THREE.Path();
    centre.moveTo(tx,-tz+1.1); centre.lineTo(tx+1.55,-tz-.95);
    centre.lineTo(tx-1.55,-tz-.95); centre.closePath(); triangle.holes.push(centre);
    solid('Lift arrow on folded foot',triangle,z=>bottom(z)+1.48,.19,pocket,0);
    for (const z of [-60.4,55.3]) {
      if(z>0) skin.holes.push(hole(x,z,36,8.3,2.3));
      const rubber=rectangle(x,z,32.6,6.55,2.00);
      rubber.holes.push(hole(x,z,26.8,1.05,.51));
      solid('Blue silicone foot',rubber,z=>bottom(z)+.07,1.81,tread,.10);
      inlay('Recess in silicone foot',x,z,29.0,2.0,.75,.54,1.48,tread);
    }
  }
  for (const z of [51.8,57.0]) {
    skin.holes.push(hole(0,z,196.5,2.65,1.30));
    const edge=z<55?164.2:163.3;
    for (const sign of [-1,1]) {
      const inner=137.0;
      skin.holes.push(hole(sign*(inner+edge)/2,z,edge-inner,2.65,1.30));
    }
  }
  for (const x of [-101,0,101]) skin.holes.push(hole(x,62.2,92.0,2.7,1.34));
  for (const z of [-60.7,-55.8,-50.9,-46.0,-41.1,-36.2,-31.3]) {
    const edge=z<-60?161.7:164.0,inner=147.5;
    for(const sign of [-1,1]) skin.holes.push(hole(sign*(inner+edge)/2,z,edge-inner,2.75,1.35));
  }
  skin.holes.push(hole(0,-66.3,162.7,8.0,2.24));
  inlay('Rear red silicone strip',0,-66.3,161.55,7.05,2.15,1.36,1.15,redStrip);
  for (const [z,centres] of [[-65.2,[-150.5,150.5]],[62.4,[-150.5,-50.7,50.7,150.5]]]) {
    for (const x of centres) {
      skin.holes.push(hole(x,z,3.9,3.9,1.94));
      inlay('Recessed underside screw',x,z,2.15,2.15,1.07,2.91,.51,metal);
    }
  }
  solid('Moulded underside with recessed ribs and foot wells',skin,z=>bottom(z)+1.60,1.65,base,.19);
  for (const {name,shape,height,thickness,material} of inlays) {
    solid(name,shape,z=>bottom(z)+height,thickness,material,.065);
  }
  // Small moulded model designation. Readable with the rear edge up in bottom view.
  const letters=[
    [[0,0],[1.3,0],[1.3,3.1],[4.0,0],[5.7,0],[2.7,3.6],[5.7,8],[4.1,8],[1.3,4.3],[1.3,8],[0,8]],
    [[0,0],[1.3,0],[1.3,8],[0,8]],
    [[1.3,0],[5.1,0],[5.1,1.1],[1.5,1.1],[1.15,1.5],[1.15,6.55],[1.55,6.9],[5.1,6.9],[5.1,8],[1.25,8],[0,6.85],[0,1.2]],
    null,
    [[0,0],[5.6,0],[5.6,1.05],[2.05,8],[.55,8],[4.05,1.15],[0,1.15]],
    [[0,0],[5.1,0],[5.1,1.13],[1.25,1.13],[1.25,3.22],[4.05,3.22],[5.2,4.4],[5.2,6.85],[4.05,8],[.10,8],[.10,6.87],[3.65,6.87],[4.0,6.52],[4.0,4.8],[3.62,4.43],[0,4.43]]
  ];
  letters[3]=letters[0];
  const label=[];
  let letterStart=0;
  for(const points of letters){
    const shape=new THREE.Shape();
    points.forEach(([x,z],index)=>{
      const sx=-(letterStart+x+(8-z)*.19-18.3)*1.21, sz=-(-44.0+z*1.23);
      if(index===0)shape.moveTo(sx,sz); else shape.lineTo(sx,sz);
    });
    shape.closePath(); label.push(shape);
    letterStart+=Math.max(...points.map(point=>point[0]))+1.05;
  }
  const inscription=mat('Satin face of model designation',0xbfc2c1,.43);
  solid('Moulded KICK75 designation',label,z=>bottom(z)+1.28,.30,inscription,.075);
  // The flat pan stops at the inside tangent of the curved lip. Only
  // perimeter features move; the four foot wells retain their measured centres.
  for(const item of group.children) {
    const attr=item.geometry.attributes.position;
    for(let j=0;j<attr.count;j++) {
      const x=attr.getX(j),z=attr.getZ(j);
      const nx=x-Math.sign(x)*3.55*THREE.MathUtils.smoothstep(Math.abs(x),153,165);
      const nz=z-Math.sign(z)*2.85*THREE.MathUtils.smoothstep(Math.abs(z),62,70);
      attr.setXYZ(j,nx,attr.getY(j)+bottom(nz)-bottom(z),nz);
    }
    item.geometry.computeVertexNormals();
  }
  const rim=rectangle(0,0,w,d,corner);
  addCoverPrint(THREE,group,bottom);
  rim.holes.push(hole(0,0,w-5.8,d-5.8,corner-2.1));
  group.add(lowerWall(THREE,rim,bottom,seamAt,base,cover));
  group.add(clearRail(THREE,rim,roof,upperCaseHeight,walls));
  // Rear-view macro: both yellow slide heads lie on the opaque lower
  // housing at the dial end, with travel parallel to the long edge.
  const rearZ=-d/2;
  const rearControlY=bottom(rearZ)+14.05;
  function rearFace(name,x,y,width,height,r,thickness,z,material) {
    const mesh=solid(name,rectangle(0,0,width,height,r),0,thickness,material,.08);
    mesh.rotation.x=-Math.PI/2;
    mesh.position.set(x,y,z);
    return mesh;
  }
  for(const [x,span,offset,label] of [[124.5,7.5,1.0,'System'],[109,9.7,1.65,'Connection']]) {
    rearFace(label+' switch recess',x,rearControlY,span,4.55,2.25,.28,rearZ+.16,pocket);
    rearFace(label+' switch shadow',x,rearControlY,span-.66,3.95,1.96,.12,rearZ-.12,seam);
    rearFace(label+' yellow slide head',x+offset,rearControlY,4.42,4.42,2.21,1.02,rearZ-.23,yellow);
  }
  // The silicone bar wraps round the bottom radius onto the back, as one
  // curved extruded section. Its footprint refers to the 161.8 mm insert.
  const wrap=new THREE.Shape();
  wrap.moveTo(-9.45,1.42); wrap.lineTo(-3.55,1.42);
  wrap.quadraticCurveTo(-.25,1.96,.13,5.05); wrap.lineTo(.13,9.05);
  wrap.quadraticCurveTo(.13,9.52,-.38,9.53);wrap.lineTo(-1.72,9.53);
  wrap.lineTo(-1.72,5.05);wrap.lineTo(-4.18,2.70);wrap.lineTo(-9.45,2.70);wrap.closePath();
  const rubberWidth=161.8,fillet=.45;
  const wrapGeo=new THREE.ExtrudeGeometry(wrap,{depth:rubberWidth-2*fillet,curveSegments:12,
    bevelEnabled:true,bevelSize:fillet,bevelThickness:fillet,bevelSegments:4});
  wrapGeo.rotateY(Math.PI/2);wrapGeo.translate(-rubberWidth/2+fillet,bottom(rearZ),rearZ);
  const wrapPositions=wrapGeo.attributes.position;
  for(let i=0;i<wrapPositions.count;i++)
    wrapPositions.setY(i,wrapPositions.getY(i)+bottom(wrapPositions.getZ(i))-bottom(rearZ));
  wrapGeo.computeVertexNormals();
  const wrapMesh=new THREE.Mesh(wrapGeo,redStrip);
  wrapMesh.name='Rear silicone insert wrapped onto the housing';wrapMesh.castShadow=wrapMesh.receiveShadow=true;
  group.add(wrapMesh);
  const grooveRed=mat('Fine grooves in silicone',0x9f241f,.78);
  const sill=bottom(rearZ);
  // The oblique close-up shows a central recessed grip and five flutes
  // on each side. Match the 3MF lands at ±36 and ±39 mm.
  rearFace('Return in silicone grip',0,sill+8.16,72.3,3.54,.72,.08,rearZ-.59,grooveRed);
  rearFace('Silicone grip floor',0,sill+8.35,71.7,3.10,.54,.06,rearZ-.7,redStrip);
  for(const side of [-1,1]) for(let i=0;i<5;i++)
    rearFace('Silicone grip flute',side*(39.15+i*3.25),sill+8.27,.47,3.17,.21,.10,rearZ-.58,grooveRed);
  // Linear strokes below the two yellow controls. The labels face the rear.
  const legends=mat('Rear switch legends',0x777d84,.62);
  const selectorLetters={
    W:'0012253240',I:'2025',N:'05004540',M:'0500224045',A:'05103045 1434',
    C:'40000545',O:'4000054540',F:'050040 0232',R:'0500404202 2245',
    E:'40000545 0232',D:'05003041443505',L:'000545',S:'400002424505','/':'0540'
  };
  function printLine(x,value) {
    const ink=[],step=.145;
    for(const [i,ch] of [...value].entries())for(const path of (selectorLetters[ch]||'').split(' ')){
      for(let j=2;j<path.length;j+=2){
        const X=(value.length*3-i*6)*step;
        const start=X-path[j-2]*step,t=-path[j-1]*step;
        const dx=path[j-2]*step-path[j]*step,dy=path[j-1]*step-path[j+1]*step;
        const scale=.048/Math.max(.01,Math.hypot(dx,dy)),a=-dy*scale,b=dx*scale;
        const p=new THREE.Shape();p.moveTo(start+a,t+b);p.lineTo(start-a,t-b);
        p.lineTo(start+dx-a,t+dy-b);p.lineTo(start+dx+a,t+dy+b);p.closePath();ink.push(p);
      }
    }
    const chars=solid('Rear selector print '+value,ink,0,.025,legends,0);
    chars.rotation.x=-Math.PI/2;
    chars.position.set(x,rearControlY-3.12,rearZ-.03);
  }
  printLine(124.5,'WIN/MAC');printLine(107.8,'OFF/WIRED/WIRELESS');

  // The folded magnetic cover has a small satin-grey inset panel on the
  // left short edge. Its surface and fine relief are visible in the oblique photo.
  const plaque=mat('Short-side grey nameplate',0xb3b6b9,.56);
  const plateHeight=7.55,plateY=seamAt(-2)-1.67;
  const tag=solid('Short-side nameplate',rectangle(0,0,37.0,plateHeight,1.06),0,.37,plaque,.18);
  // Local x follows the depth of the keyboard; local z becomes height.
  tag.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(
    new THREE.Vector3(0,0,1),new THREE.Vector3(-1,0,0),new THREE.Vector3(0,-1,0)));
  tag.position.set(-w/2+.60,plateY,-1.9);
  const tagInk=mat('Moulded marking on cover',0x818684,.64);
  const marks=[[1,0,0,3.6],[1.62,0,1.65,.0],[1.62,0,1.65,3.55],[3.98,0,0,3.6],
    [5.08,.3,1.7,0],[4.98,.4,0,2.85],[5.08,3.28,1.7,0],
    [7.58,0,0,3.6],[8.12,0,1.55,0],[8.12,1.75,1.45,1.63],
    [10.75,0,1.8,0],[11.4,.46,.98,2.97],[13.38,.05,1.67,0],[13.38,.28,0,1.37],[13.38,1.66,1.48,0],
    [14.88,1.77,0,1.66],[13.38,3.44,1.48,0]];
  for(const [z,y,dz,dy] of marks) {
    const dx=dz,du=dy;
    const mesh=new THREE.Mesh(new THREE.BoxGeometry(.04,.19,Math.max(.18,Math.hypot(dx,du))),tagInk);
    mesh.rotation.x=Math.atan2(du,dx);
    mesh.position.set(-w/2+.02,plateY+1.7-y-du/2,z+dx/2-10.6);
    mesh.name='Nameplate moulded lettering';group.add(mesh);
  }
  // Pale inner return and the dark contact line, seen through clear PC.
  // Both are inset, leaving a band of clear material in front of them.
  function innerReturn(name,inset,width,aboveSeam,height,material,fillet) {
    const inner=inset+width;
    const section=rectangle(0,0,w-2*inset,d-2*inset,corner-inset);
    section.holes.push(hole(0,0,w-2*inner,d-2*inner,corner-inner));
    return solid(name,section,z=>seamAt(z)+aboveSeam,height,material,fillet);
  }
  // The polished rail reveals a recessed joint with a narrow light return
  // on either side. Account for the lost indirect light behind both lips.
  const innerShadow=mat('Indirectly shaded cavity behind clear rail',0x859197,.58);
  innerShadow.onBeforeCompile=shader=>{
    shader.vertexShader='varying float kickShortReturn;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>','#include <begin_vertex>\nkickShortReturn=smoothstep(146.,161.,abs(position.x));');
    shader.fragmentShader='varying float kickShortReturn;\n'+shader.fragmentShader;
    shader.fragmentShader=shader.fragmentShader.replace('#include <aomap_fragment>',
      '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= mix(.39,.86,kickShortReturn);');
  };
  innerReturn('Lower return at transparent housing joint',2.22,4.10,.28,1.04,carrier,.23);
  innerReturn('Recessed wall behind the transparent rail',4.90,2.45,1.35,4.23,innerShadow,.16);
  innerReturn('Upper return above the hollow perimeter',3.12,4.06,5.44,1.06,carrier,.22);
  // The long edge sees air rather than the close-fitting milky supports used at
  // the short ends. Four screw towers interrupt this recessed contact line.
  const cavity=mat('Shadowed PC return inside long optical slot',0x7f8c90,.63);
  const slotLip=mat('Polished return at inner channel mouth',0xf4f6f7,.32);
  function channelRail(sign,xStart,length,section,material,name){
    const outline=new THREE.Shape();
    section.forEach(([inset,drop],i)=>{
      const x=sign*inset, y=-drop;
      if(i===0)outline.moveTo(x,y);else outline.lineTo(x,y);
    });
    outline.closePath();
    const geo=new THREE.ExtrudeGeometry(outline,{depth:length,bevelEnabled:true,bevelSize:.15,bevelThickness:.15,bevelSegments:3});
    geo.rotateY(Math.PI/2);
    const obj=new THREE.Mesh(geo,material);
    obj.name=name;obj.position.set(xStart,roof(sign*d/2),sign*d/2);obj.castShadow=obj.receiveShadow=true;
    group.add(obj);
  }
  for(const sign of [-1,1]) {
    const xs=[-151.34,-51.33,49.75,148.70];
    for(let i=0;i<xs.length-1;i++) {
      const start=xs[i]+3.7,length=xs[i+1]-xs[i]-7.4;
      channelRail(sign,start,length,[[3.92,5.86],[3.92,5.45],[4.88,5.15],[5.65,4.32],[5.82,3.48],
        [5.25,2.94],[4.59,2.65],[4.59,2.36],[6.70,2.36],[6.70,5.86]],cavity,'Recessed hollow channel '+sign+' '+i);
      channelRail(sign,start-.7,length+1.4,[[3.05,6.31],[3.05,5.87],[3.51,5.47],[4.02,5.27],[4.38,5.43],
        [4.40,6.27]],slotLip,'Lower return lip of hollow channel '+sign+' '+i);
      channelRail(sign,start-.9,length+1.8,[[3.47,2.38],[3.47,2.03],[3.72,1.79],[4.16,1.60],[4.60,1.65],[4.92,1.94],[4.99,2.37]],
        slotLip,'Upper lip of hollow channel '+sign+' '+i);
    }
  }
  // The short edges have a close pale backing visible through the rolled PC.
  // Leave air at the ends and around the centre panel's fastening points.
  const paleEnd=new THREE.MeshPhysicalMaterial({name:'Lightly scattering PC at end support',color:0xf1f4f5,
    roughness:.47,metalness:0,ior:1.585,transmission:.08,thickness:.9});
  for(const sign of [-1,1]) for(const [z,len] of [[-38.6,24.8],[-.9,40.8],[38.9,23.3]]) {
    const backing=solid('Tapered internal backing at short edge',rectangle(sign*(w/2-3.44),z,1.4,len,.65),
      q=>seamAt(q)+1.43,4.73,paleEnd,.21);
    const positions=backing.geometry.attributes.position;
    for(let i=0;i<positions.count;i++) {
      const t=(positions.getY(i)-seamAt(positions.getZ(i))-1.43)/4.73;
      positions.setX(i,positions.getX(i)-sign*2.06*t);
    }
    backing.geometry.computeVertexNormals();
  }
  for (const sx of [-1,1]) for (const sz of [-1,1]) {
    const x=sx*(w/2-corner), z=sz*(d/2-corner);
    const start=sx>0?(sz<0?0:-90):(sz<0?90:180);
    const from=THREE.MathUtils.degToRad(start+4), to=THREE.MathUtils.degToRad(start+86);
    const insert=new THREE.Shape();
    insert.absarc(x,-z,corner-.56,from,to,false);
    insert.absarc(x,-z,corner-1.96,to,from,true); insert.closePath();
    // The visible green lip is narrower than the full 3.9 mm corner insert.
    const returnLip=new THREE.Shape();
    returnLip.absarc(x,-z,corner-1.65,from,to,false);
    returnLip.absarc(x,-z,corner-2.54,to,from,true);returnLip.closePath();
    solid('Green return inside clear corner',returnLip,q=>seamAt(q)+1.87,1.46,cornerInsert,.20);
    solid('Green PC corner insert',insert,q=>seamAt(q)-.16,2.42,cornerInsert,.21);
  }

  const joint=rectangle(0,0,w-.85,d-.85,corner);
  joint.holes.push(hole(0,0,w-3.8,d-3.8,corner-1.4));
  solid('Upper and lower housing seam',joint,z=>seamAt(z)-.05,.23,seam,.07);
  const plate=new THREE.BufferGeometry();
  plate.setAttribute('position',new THREE.Float32BufferAttribute(plateCad.positions,3));
  plate.setIndex(plateCad.indices);
  // Flat facet normals preserve the CAD step and chamfers at the apertures.
  const faceted=plate.toNonIndexed();faceted.computeVertexNormals();plate.dispose();
  const actualPlate=new THREE.Mesh(faceted,pcPlate);
  actualPlate.name='Registered 1.5 mm NuPhy switch plate';actualPlate.castShadow=true;actualPlate.receiveShadow=true;
  group.add(actualPlate);
  const foam=mat('Shadowed under-plate layer',0x464b51,.83);
  solid('Damped cavity below the plate',rectangle(0,-.9,310.5,118.6,7.7),-7.8,.9,foam,.21);
  // Keep the mechanism below the pressed roof. Distinct guide, slider and
  // stabilizer wells are visible on the uncapped kit, never printed on its plate.
  const sockets=[],shoulders=[],guides=[],posts=[],stabs=[],sliders=[];
  const guide=mat('Smoked switch guide',0x666f75,.47);
  const actuator=mat('Ivory switch slider',0xf1f3f4,.42);
  const post=mat('Stabilizer bearing',0x464e54,.54);
  for(const k of layout.keys) {
    const x=toX(k.x+k.w/2),z=toZ(k.y+k.h/2);
    sockets.push(rectangle(x,z,13.52,13.48,.78));
    const frame=rectangle(x,z,13.08,12.54,1.15);
    frame.holes.push(hole(x,z,7.2,5.6,1.35));
    shoulders.push(frame);guides.push(rectangle(x,z,6.80,5.25,1.15));
    // The centre cruciform head and two long-key bearings are a visual fit.
    const offset=k.w===450?50:k.w>=144?11.9:0;
    for(const xx of offset?[x-offset,x,x+offset]:[x]) {
      if(xx!==x)stabs.push(rectangle(xx,z,5.85,9.1,.59));
      posts.push(rectangle(xx,z,4.35,4.35,.8));
      const stem=new THREE.Shape();
      for(const [i,[a,b]] of [[-.55,-1.95],[.55,-1.95],[.55,-.55],[1.95,-.55],[1.95,.55],[.55,.55],
        [.55,1.95],[-.55,1.95],[-.55,.55],[-1.95,.55],[-1.95,-.55],[-.55,-.55]].entries())
        if(i===0)stem.moveTo(xx+a,-z+b);else stem.lineTo(xx+a,-z+b);
      stem.closePath();sliders.push(stem);
    }
  }
  solid('Guide inside each switch',guides,-3.08,1.68,guide,.09);
  solid('Long-key stabilizer sleeves',stabs,-5.6,4.12,post,.14);
  solid('Slider shoulders',posts,-1.58,.83,pcPlate,.10);
  solid('Low-profile cross tips',sliders,-.75,1.32,actuator,.07);
  solid('Switch bases in plate cutouts',sockets,-5.63,2.50,pcPlate,.18);
  solid('Shoulders under the low-profile key skirts',shoulders,-3.14,1.93,stiffener,.20);

  // Cut the fascia along each contiguous run of keys. The 0.38-mm dividing
  // webs lie under the gaps between rows. A 1u opening measures 18.67 mm.
  const fascia=rectangle(0,0,w-9.4,d-9.4,corner-4.7);
  const rows=[...new Set(layout.keys.map(k=>k.y))];
  for (const y of rows) {
    const row=layout.keys.filter(k=>k.y===y).sort((a,b)=>a.x-b.x), runs=[];
    for (const key of row) {
      const prior=runs[runs.length-1];
      if (prior && prior.end===key.x) prior.end=key.x+key.w;
      else runs.push({start:key.x,end:key.x+key.w,h:key.h});
    }
    for (const run of runs) fascia.holes.push(hole(toX((run.start+run.end)/2),toZ(y+run.h/2),
      (run.end-run.start)*pitch-.38,run.h*pitch-.38,.78));
  }
  const anchors={...landmarks,...layout.anchors};
  const {knob,badge,led}=anchors;
  const knobX=toX(knob.cx), knobZ=toZ(knob.cy), knobR=knob.radius*pitch;
  const dialHole=new THREE.Path(); dialHole.absarc(knobX,-knobZ,knobR+.45,0,2*Math.PI,false);
  fascia.holes.push(dialHole);
  const rimBanks=[['rear',25],['front',508]];
  const fasteningX=[58,436,818,1192];
  function roundBore(x,z,r) {
    const opening=new THREE.Path();
    opening.absarc(x,-z,r,0,Math.PI*2,false);
    return opening;
  }
  for(const [,py] of rimBanks) for(const px of fasteningX)
    fascia.holes.push(roundBore(toX(px),toZ(py),2.16));
  // A pale inner framework is visible through the outer bezel; the darker
  // plate is visible only below the switch openings. Keeping these at
  // different depths prevents one opaque grey band around all four sides.
  const recessedFrame=fascia.clone();
  for(const [,py] of rimBanks) for(const [a,b] of [[113,355],[500,748],[888,1137]]) {
    recessedFrame.holes.push(hole(toX((a+b)/2),toZ(py),(b-a)*pitch,3.0,1.48));
  }
  for(const x of [-158.35,158.35]) for(const z of [-29.5,22.5])
    recessedFrame.holes.push(hole(x,z,2.45,43,1.20));
  const perimeterFloor=fascia.clone();
  // Sight openings in the bright underframe let the recessed wall and air
  // channel show between screw wells. Retain land at each tower.
  for(const [,py] of rimBanks) for(let j=0;j<fasteningX.length-1;j++) {
    const a=fasteningX[j],b=fasteningX[j+1];
    perimeterFloor.holes.push(hole(toX((a+b)/2),toZ(py),(b-a)*pitch-8.3,3.95,1.66));
  }
  solid('Recess floor below the translucent perimeter',perimeterFloor,z=>roof(z)-7.02,.78,stiffener,.13);
  solid('Pale inner frame behind clear support ribs',recessedFrame,z=>roof(z)-5.66,.90,carrier,.13);
  // Short ends support the clear fascia nearly up to the edge of each key
  // opening. Seen from an oblique angle, this pale lip hides the switch bed.
  for(const sign of [-1,1]) {
    solid('Pale ledge beneath end key openings',rectangle(sign*157.52,0,4.25,113.5,1.40),
      q=>roof(q)-3.18,1.42,paleEnd,.16);
  }
  solid('Clear upper housing and switch apertures',fascia,z=>roof(z)-1.58,1.58,upper,.09).renderOrder=2;

  // These local positions follow the owner-photo layout in the 2d/source layout.
  for (const [bank,py] of rimBanks) {
    for (const [a,b] of [[113,355],[500,748],[888,1137]]) {
      const mid=toX((a+b)/2),z=toZ(py),len=(b-a)*pitch;
      for(const offset of [-1.10,1.10])
        solid(`${bank} transparent stiffener ${a}`,rectangle(mid,z+offset,len,.74,.35),
          q=>roof(q)-5.9,4.03,ribs,.11);
    }
    for (const px of fasteningX) {
      const x=toX(px),z=toZ(py);
      const toEdge=(py<100?-1:1)*(d/2-4.05),mid=(toEdge+z)/2,span=Math.abs(toEdge-z);
      // Moulded webs tie each fastener well to the perimeter return.
      // Their feet and slightly flared caps interrupt the darker joint.
      solid('Pale return under screw mount',rectangle(x,toEdge,4.35,2.30,.95),q=>seamAt(q)+1.28,3.95,carrier,.16);
      const towerFoot=new THREE.Shape();towerFoot.absarc(x,-z,3.17,0,Math.PI*2,false);
      towerFoot.holes.push(roundBore(x,z,1.74));
      solid('Flared foot at moulded screw tower',towerFoot,roof(z)-5.99,.76,carrier,.14);
      for(const side of [-1,1]) solid('Clear gusset to perimeter',rectangle(x+side*1.98,mid,1.04,span+1.2,.48),
        q=>roof(q)-5.76,3.38,ribs,.11);
      const sleeve=new THREE.Shape();
      sleeve.absarc(x,-z,2.75,0,Math.PI*2,false);
      sleeve.holes.push(roundBore(x,z,1.77));
      solid(`${bank} clear screw boss ${px}`,sleeve,roof(z)-6.05,4.62,ribs,.13);
      cylinder('Fastener shadow and recessed shank',x,z,1.71,roof(z)-5.78,3.08,driveShadow);
      function lathe(name,points,material,y) {
        const geometry=new THREE.LatheGeometry(points.map(([r,h])=>new THREE.Vector2(r,h)),40);
        const mesh=new THREE.Mesh(geometry,material); mesh.name=name;
        mesh.position.set(x,y,z);mesh.receiveShadow=true;group.add(mesh);return mesh;
      }
      lathe('Chamfer around recessed screw well',[[2.35,.02],[2.09,-.23],[1.96,-1.29],[1.74,-1.54]],ribs,roof(z));
      lathe('Counterbore wall around recessed head',[[2.00,-1.24],[1.91,-1.31],[1.78,-1.57],[1.64,-1.83],[1.53,-1.88]],
        driveShadow,roof(z));
      cylinder('Optical window over internal fastener',x,z,2.14,roof(z)-.77,.75,bossWindow);
      lathe('Rounded nickel rim of fastener',[[1.54,.05],[1.54,.16],[1.43,.32],[1.22,.42],[1.02,.47]],
        screwSteel,roof(z)-2.32);
      const head=new THREE.Shape();
      head.absarc(0,0,1.03,0,2*Math.PI,false);
      const slot=new THREE.Path(),arm=.72,core=.175;
      for(const [i,[u,v]] of [[-core,-arm],[core,-arm],[core,-core],[arm,-core],[arm,core],[core,core],
        [core,arm],[-core,arm],[-core,core],[-arm,core],[-arm,-core],[-core,-core]].entries()) {
        if(i===0)slot.moveTo(u,v);else slot.lineTo(u,v);
      }
      slot.closePath();head.holes.push(slot);
      const screw=solid(`${bank} recessed cross-head ${px}`,head,roof(z)-2.60,.75,screwSteel,.045);
      screw.position.x=x;screw.position.z=z;screw.rotation.y=.57;
    }
  }
  const dialFloor=roof(knobZ)-.65;
  cylinder('Inset control surround',knobX,knobZ,knobR,roof(knobZ)-2.15,1.95,brightAlloy);
  // Low-profile knob (NuPhy low-dim and appearance2). Local mm.
  // Disc OD 18.97, seated stack 9.20. Four diagonal lobes, R2.25,
  // joined by concave tangent blends. The optional outer cylinder is absent.
  cylinder('Round red dial base',knobX,knobZ,9.484,dialFloor,1.52,dialRed);
  cylinder('Recessed rotating joint',knobX,knobZ,8.95,dialFloor-.22,.24,dialSeat);
  const cross=new THREE.Shape();
  cross.moveTo(0,3.94);
  for(let i=0;i<4;i++) {
    const c=Math.cos(-i*Math.PI/2),s=Math.sin(-i*Math.PI/2);
    const point=(x,z)=>[c*x-s*z,s*x+c*z];
    const curve=(a,b,d,e,f,g)=>cross.bezierCurveTo(...point(a,b),...point(d,e),...point(f,g));
    curve(.83,3.94,1.45,4.36,2.01,4.92);
    cross.lineTo(...point(3.14,6.05));
    curve(4.94,7.85,7.85,4.94,6.05,3.14);
    cross.lineTo(...point(4.92,2.01));
    curve(4.36,1.45,3.94,.83,3.94,0);
  }
  cross.closePath();
  const control=solid('Rounded red X control',cross,dialFloor+1.52,7.38,dialRed,.30);
  control.position.x=knobX;control.position.z=knobZ;
  solid('Status light diffuser',rectangle(toX(led.cx),toZ(led.cy),3.55,14.50,1.76),z=>roof(z)-.20,.42,indicator,.10);
  solid('Status plate',rectangle(toX(badge.x+badge.w/2),toZ(badge.y+badge.h/2),badge.w*pitch,badge.h*pitch,1.12),z=>roof(z)-.25,.62,satin,.19);
  const decor=['11111','00001','00010','00100','00100','00000','11111','10000','11111','00001','11111'];
  const dots=[];
  decor.forEach((line,y)=>[...line].forEach((bit,x)=>{ if(bit==='1') dots.push(rectangle(toX(badge.x+8+x*4.4),toZ(badge.y+11+y*5),1.13,1.20,.04)); }));
  solid('Pixel markings on indicator plaque',dots,z=>roof(z)+.578,.016,metal,0);
  group.userData.type='case';
  return group;
}

export function buildCase(THREE, assembly, layout) {
  const body=makeCase(THREE,layout);
  assembly.add(body);
  return body;
}
