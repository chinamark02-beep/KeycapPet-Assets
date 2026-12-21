// The CU copper housing, silver-coloured inset and identification badge are
// reconstructed from the CU product views. Pitch calibrates the owner's plan.
// The rectified 942 × 320 reference coordinates describe ratios, not CAD sizes.
export const RakeDeg = 3;
const pitch = 19.05;
const width = 1486*pitch/90, depth = 466*pitch/84;
const centreZ = -pitch/84;
const angle = RakeDeg*Math.PI/180;
const base = z => -15.2 + Math.tan(angle)*(z-centreZ);
const refX = u => width*(.5-u/942);
const refZ = v => centreZ+depth*(v/320-.5);

function rounded(T,Ctor,cx,cy,w,h,r) {
  const s=new Ctor(), l=cx-w/2, b=cy-h/2, right=cx+w/2, top=cy+h/2;
  s.moveTo(l+r,b); s.lineTo(right-r,b); s.quadraticCurveTo(right,b,right,b+r);
  s.lineTo(right,top-r); s.quadraticCurveTo(right,top,right-r,top);
  s.lineTo(l+r,top); s.quadraticCurveTo(l,top,l,top-r);
  s.lineTo(l,b+r); s.quadraticCurveTo(l,b,l+r,b); s.closePath();
  return s;
}

export function buildNutCase(T,assembly) {
  const mat=(name,color,metalness,roughness)=>new T.MeshStandardMaterial({name,color,metalness,roughness});
  const scarlet=mat('CU · red anodized aluminium',0x9e252e,.79,.46);
  const edge=mat('CU · cut anodized rim',0xab2b32,.84,.34);
  const copper=mat('CU · warm finished copper bottom',0xb6994e,.89,.33);
  const machined=mat('CU · bright lower chamfer',0xc6a65c,.94,.27);
  const insert=mat('CU · pale inset plate',0xc4bcb1,.78,.36);
  const pocket=mat('CU · copper pocket around inset',0x9b834e,.86,.41);
  const groove=mat('CU · recessed seam',0x39302a,.46,.53);
  const black=mat('CU · rubber feet',0x24232a,0,.87);
  const enamel=mat('CU · badge red',0xb12837,.22,.38);
  const light=mat('CU · badge light marking',0xe6ded1,.35,.43);
  const emblemDark=mat('CU · dark emblem relief',0x494847,.58,.36);
  const frost=mat('CU · front diffuser',0xb8b5ae,.04,.53);
  function mesh(name,g,m){
    const o=new T.Mesh(g,m);o.name=name;o.castShadow=true;o.receiveShadow=true;assembly.add(o);return o;
  }
  function slab(name,s,y,height,m,bevel=.1) {
    const g=new T.ExtrudeGeometry(s,{depth:height,bevelEnabled:bevel>0,bevelThickness:bevel,
      bevelSize:bevel,bevelSegments:3,curveSegments:12});
    g.rotateX(-Math.PI/2);g.translate(0,y,0);return mesh(name,g,m);
  }
  const rect=(x,z,w,d,r)=>rounded(T,T.Shape,x,-z,w,d,r);
  const upper=rect(0,centreZ,width-.65,depth-.65,3.2);
  const bedZ=(237-242)*pitch/84;
  upper.holes.push(rounded(T,T.Path,0,-bedZ,16*pitch+1.1,5*pitch+1.1,1.15));
  slab('CU · aluminium upper housing',upper,-7.15,8.12,scarlet,.33);
  const lip=rect(0,centreZ,width-.62,depth-.62,3.22);
  lip.holes.push(rounded(T,T.Path,0,-centreZ,width-1.44,depth-1.44,2.82));
  slab('CU · narrow outer light break',lip,.955,.11,edge,.035);
  slab('CU · recessed switch bed',rect(0,bedZ,16*pitch+1,5*pitch+1,1),-2.8,.57,groove,.07);
  slab('CU · half-unit blocker beside Fn',rect((31+12.75*90-751)*pitch/90,(27+4.5*84-242)*pitch/84,
    pitch*.5-.7,pitch-.25,.55),-2.8,3.8,scarlet,.24);

  const makeLoop=(inset,height)=>{
    const a=width/2-inset,b=depth/2-inset,r=3.25-inset*.35;
    const corners=[[a-r,-b+r,-90],[a-r,b-r,0],[-a+r,b-r,90],[-a+r,-b+r,180]];
    const ring=[];
    for(const [x,z,start] of corners)for(let i=0;i<=8;i++){
      const t=(start+90*i/8)*Math.PI/180, zz=centreZ+z+r*Math.sin(t);
      ring.push(new T.Vector3(x+r*Math.cos(t),height(zz),zz));
    }
    return ring;
  };
  function band(name,lower,upper,m,openRear=false){
    const points=lower.concat(upper),n=lower.length,indices=[];
    for(let i=0;i<n;i++){
      const j=(i+1)%n;
      if(openRear && j===0)continue;
      indices.push(i,i+n,j,j,i+n,j+n);
    }
    const g=new T.BufferGeometry().setFromPoints(points);g.setIndex(indices);g.computeVertexNormals();mesh(name,g,m);
  }
  // The bottom plane rests level after applying the 3-degree installation rake.
  const bottom=makeLoop(1.65,base), sideLow=makeLoop(.78,z=>base(z)+.78);
  const sideHigh=makeLoop(.78,()=>-7.85),step=makeLoop(1.12,()=>-7.40);
  band('CU · bottom perimeter chamfer',bottom,sideLow,machined);
  band('CU · copper side walls',sideLow,sideHigh,copper,true);
  band('CU · upper edge of copper casting',sideHigh,step,machined);
  band('CU · joint below aluminium shell',step,makeLoop(1.12,()=>-7.04),groove);

  // The CU photographs show the USB-C opening in the copper rear band.
  const end=sideLow[0], z=end.z, y0=end.y, y1=sideHigh[0].y;
  const mid=(y0+y1)*.5, slotW=9.3,slotH=3.55;
  const back=new T.Shape();
  back.moveTo(-end.x,y0);back.lineTo(end.x,y0);back.lineTo(end.x,y1);back.lineTo(-end.x,y1);back.closePath();
  back.holes.push(rounded(T,T.Path,0,mid,slotW,slotH,1.55));
  const panel=new T.ExtrudeGeometry(back,{depth:.46,bevelEnabled:false,curveSegments:10});
  panel.translate(0,0,z);mesh('CU · rear wall with USB-C opening',panel,copper);
  function socket(name,w,h,r,zz,m){
    const p=rounded(T,T.Shape,0,mid,w,h,r);
    const g=new T.ShapeGeometry(p,12);g.rotateY(Math.PI);g.translate(0,0,zz);mesh(name,g,m);
  }
  socket('USB-C · dark recessed socket',10,4.2,1.55,z+1.9,black);
  socket('USB-C · connector tongue',6.2,.78,.30,z+1.50,groove);

  // Front light window is represented unlit in the owner's configuration.
  const win=rounded(T,T.Shape,0,-6.5,width*.71,.52,.24);
  const winGeo=new T.ShapeGeometry(win);winGeo.translate(0,0,centreZ+depth/2+.015);
  mesh('CU · inset front edge diffuser',winGeo,frost);

  // Back print viewed from below, with the badge at the physical right end.
  const fromRef=(x,y,w,h,r,Ctor=T.Shape)=>rounded(T,Ctor,refX(x+w/2),-refZ(y+h/2),
    width*w/942,depth*h/320,r*width/942);
  const bottomShape=new T.Shape();
  bottom.forEach((p,i)=>i?bottomShape.lineTo(p.x,-p.z):bottomShape.moveTo(p.x,-p.z));
  bottomShape.closePath();
  bottomShape.holes.push(fromRef(7,22,907,158,12,T.Path));
  function downFace(name,s,offset,m){
    const g=new T.ShapeGeometry(s,14);g.rotateX(-Math.PI/2);
    const pos=g.attributes.position;
    for(let i=0;i<pos.count;i++)pos.setY(i,base(pos.getZ(i))+offset);
    const ix=g.index.array;
    for(let i=0;i<ix.length;i+=3)[ix[i+1],ix[i+2]]=[ix[i+2],ix[i+1]];
    g.computeVertexNormals();mesh(name,g,m);
  }
  downFace('CU · underside with recessed insert pocket',bottomShape,0,copper);
  downFace('CU · inset shadow reveal',fromRef(6,21,910,161,12),.19,pocket);
  function panelRect(name,x,y,w,h,r,m,offset){
    downFace(name,fromRef(x,y,w,h,r),offset,m);
  }
  panelRect('CU · long pale inset plate',104,26,802,148,8,insert,.085);
  panelRect('CU · small badge plate',13,28,79,104,8,insert,.078);
  panelRect('CU · red NUT-CU plaque',16,135,79,38,7,enamel,.060);
  // Rounded, proud rubber inserts on all four corners of the resting plane.
  for(const [u,v] of [[12,4],[819,3],[26,291],[835,291]]){
    const s=fromRef(u,v,76,16,7.9);
    const g=new T.ExtrudeGeometry(s,{depth:.68,bevelEnabled:true,bevelSize:.28,
      bevelThickness:.22,bevelSegments:3,curveSegments:12});
    g.rotateX(-Math.PI/2);
    const a=g.attributes.position;
    for(let i=0;i<a.count;i++)a.setY(i,a.getY(i)+base(a.getZ(i))-.77);
    g.computeVertexNormals();mesh('CU · inset elastomer foot',g,black);
  }
  // Vector outlines of the two acorns, small badge and model mark. These sit
  // on the plate, so they stay sharp on close inspection from either side.
  function marking(name,lines,m,offset) {
    const s=new T.Shape();
    for(const [kind,...v] of lines){
      const pts=v.map((a,i)=>i%2?-refZ(a):refX(a));
      s[kind](...pts);
    }
    s.closePath();downFace(name,s,offset,m);
  }
  const M='moveTo',L='lineTo',C='bezierCurveTo';
  marking('CU · small acorn cap',[[M,442,110],[C,435,98,447,85,460,79],[C,453,73,454,71,458,73],
    [L,468,79],[C,490,71,498,79,486,94],[C,470,114,447,126,442,110]],light,.047);
  marking('CU · small acorn nut',[[M,452,122],[C,469,116,484,104,493,92],
    [C,495,117,502,133,508,139],[L,497,142],[C,479,152,462,137,452,122]],light,.047);
  marking('CU · large acorn cap',[[M,496,84],[C,495,68,518,61,533,60],
    [C,536,50,540,45,547,45],[L,542,60],[C,562,61,570,78,565,91],
    [C,550,98,508,94,496,84]],light,.046);
  marking('CU · large acorn nut',[[M,500,95],[C,519,100,542,102,561,97],
    [C,558,124,543,143,528,144],[L,521,151],[C,502,138,495,120,500,95]],light,.046);
  marking('CU · dark acorn cap facet',[[M,552,66],[C,564,71,570,84,564,92],
    [C,557,95,545,95,536,94],[L,552,66]],emblemDark,.024);
  marking('CU · dark acorn body facet',[[M,533,100],[L,560,98],[C,558,122,544,143,528,144],
    [L,521,150],[L,511,138],[L,533,100]],emblemDark,.024);
  marking('CU · small acorn engraving',[[M,467,126],[L,475,123],[C,480,134,484,136,490,138],
    [C,482,140,472,136,467,126]],insert,.019);
  marking('CU · acorn highlight',[[M,546,106],[L,553,104],[C,552,120,546,130,538,133],
    [C,542,124,545,115,546,106]],insert,.014);
  const badgeInk=mat('CU · small badge engraving',0x867662,.6,.39);
  panelRect('CU · badge domed silhouette',26,51,44,52,18,badgeInk,.047);
  panelRect('CU · badge relief',29,55,38,47,16,insert,.018);
  panelRect('CU · badge base',25,89,48,14,6,badgeInk,.004);
  for(const x of [40,55])panelRect('CU · badge recess',x,64,4,13,1.8,badgeInk,-.004);
  const letters={N:['1001','1101','1011','1001','1001'],U:['1001','1001','1001','1001','0110'],
    T:['1111','0110','0110','0110','0110'],'-':['000','000','111','000','000'],
    C:['0111','1000','1000','1000','0111']};
  const paths=[];
  let at=20;
  for(const ch of 'NUT-CU'){
    for(const [row,bits] of letters[ch].entries())for(let col=0;col<bits.length;col++)
      if(bits[col]==='1')paths.push(fromRef(at+col*2.56,146+row*2.65,2.58,2.67,.15));
    at+=(letters[ch][0].length+1)*2.56;
  }
  downFace('CU · model identification',paths,.016,light);
}
