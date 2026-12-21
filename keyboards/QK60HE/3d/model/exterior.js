// Surveyed outlines in side-profiles.json are [Z,Y] in the inclined switch frame.
// Front faces use [X,Y]. The typist sits at +Z. All dimensions are millimetres.
import profiles from './side-profiles.json';
import {buildSideRails} from './side-overlays.js';
import {buildLongBeams} from './long-beams.js';
import {buildRearCasting} from './rear-corners.js';
import {formFrontClevis} from './front-corners.js';

function contour(T, points, radius=.45) {
  const s=new T.Shape();
  const corners=points.map(([x,y],i) => {
    const prev=points[(i+points.length-1)%points.length], next=points[(i+1)%points.length];
    const before=Math.hypot(prev[0]-x,prev[1]-y), after=Math.hypot(next[0]-x,next[1]-y);
    const r=Math.min(radius,before*.42,after*.42);
    return {x,y, enter:[x+(prev[0]-x)*r/before,y+(prev[1]-y)*r/before],
                 leave:[x+(next[0]-x)*r/after,y+(next[1]-y)*r/after]};
  });
  s.moveTo(...corners[0].enter);
  for(const corner of corners) {
    s.lineTo(...corner.enter);
    s.quadraticCurveTo(corner.x,corner.y,...corner.leave);
  }
  s.closePath();
  return s;
}

function circle(T,x,y,r) {
  const path=new T.Path();
  path.absarc(x,y,r,0,2*Math.PI,true);
  return path;
}

export function buildExterior(T, group, keys, tools, materials) {
  const {solid, box, rounded, disc, polygon}=tools;
  const {shell,lining,pocket,shoe,plateFinish}=materials;
  const halfWidth=148.95;
  const gasket=new T.MeshStandardMaterial({color:'#d6e1d5',roughness:.78});

  function side(sign,name,shape,outside,depth,material,bevel) {
    // Extrusion normal is -X. Both exposed faces stop at the same nominal radius.
    const x = sign<0 ? -outside+depth : outside;
    return solid(name,shape,depth,material,'side',[x,0,0],bevel);
  }
  // The shoulder inside the key aperture is a narrow, separate machined return.
  for(const z of [-46.7,50.8]) box('Key well end return',288.5,2.1,.85,lining,0,-1.05,z);
  // The shoulder and folded flange stop at each inspection port. Retaining a
  // closed cosmetic rim here places a crossbar directly in front of the switch.
  const rimSpans=[[-46.7,-44.8],[-15.42,50.8]];
  for(const sign of [-1,1])
    for(const [start,end] of rimSpans)
      box('Interrupted side return around key well',.85,2.1,end-start,lining,
        sign*143.98,-1.05,(start+end)/2);
  // A narrow support rail remains beside the outer sockets. The plate
  // retreats across each light window, preserving the full 14 mm cuts.
  const windowEdges=[[145.4,-49.55],[145.4,-48.12],[141.66,-46.30],
    [141.66,-35.64],[145.4,-34.18],[145.4,13.78],[141.66,15.80],
    [141.66,26.13]];
  const plate=contour(T,[[-143.15,-51.8],[143.15,-51.8],...windowEdges,
    [141.10,27.4],[141.10,44.55],[145.4,44.55],[145.4,45.35],
    [143.15,47.6],[-143.15,47.6],[-145.4,45.35],[-145.4,44.55],[-141.10,44.55],
    [-141.10,43.1],[-126.35,43.1],[-126.35,29.1],[-141.1,29.1],[-141.10,27.4],
    ...windowEdges.slice().reverse().map(([x,y])=>[-x,y])],.45);
  for(const key of keys) {
    // Esc is retained on three sides. Its outside edge opens onto the sight.
    if(key.code!=='Escape') plate.holes.push(rounded(T,key.x-7,-key.z-7,14,14,.26));
    if(key.u>=2) {
      const spacing=key.code==='Space'?50:11.9;
      for(const offset of [-spacing,spacing])
        plate.holes.push(rounded(T,key.x+offset-3.35,-key.z-6.1,6.7,12.2,.22));
    }
  }
  const piercings=solid('Switch plate with 61 switch cutouts and stabiliser slots',
    plate,1.05,plateFinish,'horizontal',[0,-4.05,0],.05);
  // Only the recessed vertical faces are shielded from the room lights by
  // the flange. Preserve the silver plate finish on the top and cutouts.
  const {position,normal}=piercings.geometry.attributes;
  const shade=[];
  for(let i=0;i<position.count;i++){
    const reach=Math.abs(position.getX(i)),depth=position.getZ(i);
    const inRecess=reach>141.5&&reach<141.85&&
      ((depth>34&&depth<48)||(depth< -14&&depth> -27));
    const factor=inRecess?1-.66*Math.abs(normal.getX(i)):1;
    shade.push(factor,factor,factor);
  }
  piercings.geometry.setAttribute('color',new T.Float32BufferAttribute(shade,3));
  piercings.material=plateFinish.clone();
  piercings.material.vertexColors=true;
  piercings.userData.lightTransfer=1;

  buildLongBeams(T,group,tools,{contour,circle},materials);
  buildRearCasting(T,group,tools,contour,shell);

  for(const sign of [-1,1]) {
    const flank=sign<0?'Left':'Right';
    const outside=halfWidth-.52;
    for(const [start,end] of rimSpans)
      side(sign,flank+' folded return beside key well',contour(T,[
        [start,-.75],[end,-.75],[end,-2.68],[start,-2.68]],.25),145.55,2.42,lining,.12);
    const sideShell=(name,profile) => side(sign,flank+' '+name,profile,outside,3.48,shell,.22);
    const portMouth=(points,radius,spread)=>{
      const ring=contour(T,points,radius);
      const center=new T.Box2().setFromPoints(ring.getPoints(6)).getCenter(new T.Vector2());
      return contour(T,points.map(([z,y])=>[center.x+(z-center.x)*spread,center.y+(y-center.y)*spread]),radius*spread);
    };
    side(sign,'Floor of recessed rear-side panel',contour(T,profiles.rearPocket.map(([z,y])=>
      [-49.8+(z+49.8)*1.09,-8.6+(y+8.6)*1.075]),.8),outside-.91,.76,lining,.10);
    const cheek=contour(T,profiles.frontCheek,.90);
    const frontOpening=portMouth(profiles.frontWindow,.8,1.125);
    cheek.holes.push(frontOpening);
    for(const [z,y] of profiles.screwCenters.slice(1)) cheek.holes.push(circle(T,z,y,2.20));
    formFrontClevis(T,sideShell('front clevis with triangular opening',cheek),sign,true);
    // The forward sight continues through the metal below the rail.
    const skirt=contour(T,[[43.04,-12.46],[50.36,-2.60],[54.20,-2.45],
      [54.20,-13.24],[44.12,-13.36]],.38);
    skirt.holes.push(portMouth(profiles.frontWindow,.8,1.04));
    side(sign,flank+' triangular port extension',skirt,144.82,3.04,lining,.035);
    side(sign,flank+' inset behind triangular port',contour(T,[
      [41.9,-13.65],[49.56,-2.28],[54.97,-2.17],[54.97,-13.70],[44.0,-13.96]],.60),
      142.76,1.85,lining,.07);
    side(sign,flank+' end of sloping partition between pad and front sight',contour(T,[
      [42.1,-12.9],[49.85,-3.10],[50.83,-2.68],[43.52,-12.90]],.27),
      144.93,2.40,lining,.06);
    disc(flank+' locating post in front sight',1.42,1.09,lining,[sign*143.24,-7.32,52.6],[sign,0,0]);
    buildSideRails(T,group,sign,outside,profiles,{side,contour,circle,disc},
                   {shell,lining,pocket});
    // Along the broad windows the milky suspension is set back from the rails.
    // Leave the upper gap open to the shoulder of the switch body under Esc.
    const guideSilhouette=[...profiles.guide.slice(0,3),[-28.45,-4.81],[-22.4,-4.76],
      [-12.3,-4.76],[3.77,-4.71],[29.8,-4.27],[44.8,-4.14],[42.15,-11.49],...profiles.guide.slice(11)];
    const pad=side(sign,flank+' translucent suspension pad',contour(T,guideSilhouette,.82),
      outside-4.85,3.0,gasket,.45);
    pad.userData.lightTransfer=.42;
    {
      // Two opposite-handed pads show the same paired mould marks. The
      // silver unit exposes the front crosses on the right in the second port.
      const mouldPoints=ring=>ring.map(([z,y])=>[sign<0?z:-z,y]);
      const imprint=gasket.clone();
      imprint.color.multiplyScalar(.926);
      const marks=profiles.guideCrosses.map(ring=>contour(T,mouldPoints(ring),.17));
      for(const stroke of profiles.guideStrokes) {
        const path=new T.SplineCurve(mouldPoints(stroke).map(p=>new T.Vector2(...p)));
        const points=path.getPoints(Math.max(4,(stroke.length-1)*2)), left=[],right=[];
        for(let j=0;j<points.length;j++) {
          const tang=points[Math.min(j+1,points.length-1)].clone()
            .sub(points[Math.max(j-1,0)]).normalize();
          const dx=-tang.y*.106,dy=tang.x*.106,p=points[j];
          left.push([p.x+dx,p.y+dy]);right.push([p.x-dx,p.y-dy]);
        }
        marks.push(polygon(T,left.concat(right.reverse())));
      }
      const mark=side(sign,flank+' shallow mould relief, crosses and twin rules',
        marks,outside-4.85+.48,.075,imprint,0);
      mark.userData.lightTransfer=.42;
    }
    side(sign,'Dark foam lip visible below guide',contour(T,profiles.foam,.32),
      outside-4.74,2.70,shoe,.21);
    // The two angled ends and the long line are part of the same mould.
    const rules=profiles.guideGroove.map(([z,y])=>[-sign*(z-3),y-1.25]);
    const grooves=[contour(T,rules,.28)];
    for(const z of [36.30,38.66])
      grooves.push(contour(T,[[z,-10.04],[z+4.47,-4.94],[z+5.59,-4.94],[z+1.17,-10.04]]
        .map(([p,y])=>[-sign*p,y]),.31));
    const guideFinish=gasket.clone();
    guideFinish.color.multiplyScalar(.957);
    side(sign,'Lower return and twin slant lines moulded in silicone',grooves,
      outside-4.39,.092,guideFinish,.018);
  }
}
