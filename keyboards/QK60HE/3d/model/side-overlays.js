// The two sides use the same CNC section. The exterior flange, diagonal web and
// bottom shoe sit at different distances from the switch plate (mm).
import {formFrontClevis} from './front-corners.js';
import {smoothFillets} from './surface.js';

export function buildSideRails(T, group, sign, outside, profiles, tools, materials) {
  const {side,contour,circle,disc}=tools;
  const {shell,lining,pocket}=materials;
  const name=sign<0?'Left ':'Right ';
  const point=(r,y,z)=>[sign*(outside+r),y,z];
  const mix=(a,b,t)=>a+(b-a)*t;
  const addMesh=(title,geometry,material)=>{
    const mesh=new T.Mesh(geometry,material);
    mesh.name=name+title; mesh.castShadow=true; mesh.receiveShadow=true;
    group.add(mesh); return mesh;
  };
  // Build separate faces. Each CNC angle produces one ribbon of reflection.
  // Use the reference normal so that the mirrored side has outward winding.
  function quad(vertices,a,b,c,d,normal) {
    const ab=new T.Vector3().subVectors(new T.Vector3(...b),new T.Vector3(...a));
    const ac=new T.Vector3().subVectors(new T.Vector3(...c),new T.Vector3(...a));
    if(ab.cross(ac).dot(normal)>0) vertices.push(...a,...b,...c,...a,...c,...d);
    else vertices.push(...a,...c,...b,...a,...d,...c);
  }
  function geometry(vertices) {
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(vertices,3)); g.computeVertexNormals();
    return g;
  }

  // Each window has a wider mouth and an inside wall below the first rolled
  // edge. The wall changes depth independently of the nearly flush outer rail.
  for(const [label,outline,spread] of [['switch sight',profiles.switchWindow,1.08],['triangular opening',profiles.frontWindow,1.125]]) {
    const border=contour(T,outline,label==='switch sight'?.62:.8).getPoints(6);
    const center=new T.Box2().setFromPoints(border).getCenter(new T.Vector2());
    const verts=[];
    const bands=[[.222,spread+.008],[.19,spread-.01],[.08,spread-.032],[-.52,.982],[-.82,.974],[-3.55,.974]];
    const from=(point2,depth,factor)=>point(depth,mix(center.y,point2.y,factor),mix(center.x,point2.x,factor));
    for(let k=1;k<bands.length;k++)for(let i=1;i<border.length;i++) {
      const a=border[i-1],b=border[i];
      const n=new T.Vector3(sign*.18,center.y-(a.y+b.y)*.5,center.x-(a.x+b.x)*.5);
      quad(verts,from(a,...bands[k-1]),from(b,...bands[k-1]),from(b,...bands[k]),from(a,...bands[k]),n);
    }
    const rim=addMesh(label+' with splayed entrance and deep inner return',geometry(verts),shell);
    if(label==='triangular opening'){
      const finish=shell.clone();finish.vertexColors=true;rim.material=finish;
      formFrontClevis(T,rim,sign,true);
      const pos=rim.geometry.attributes.position,norm=rim.geometry.attributes.normal,colors=[];
      const pale=new T.Color(0xffffff),shade=new T.Color('#ac8b85');
      for(let i=0;i<pos.count;i++){
        const depth=outside+.22-sign*pos.getX(i);
        const weight=T.MathUtils.smoothstep(depth,.02,1.79)*(.64+.19*Math.max(0,norm.getY(i)));
        const c=pale.clone().lerp(shade,weight);
        colors.push(c.r,c.g,c.b);
      }
      rim.geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3));
    }
  }

  // The removable girder visible in the open chassis has a continuous inset
  // web. On the assembled board its upper flange steps outward beside Tab.
  side(sign,name+'recessed diagonal web and upper girder',contour(T,profiles.topBridge.map(([z,y])=>[z,Math.min(2.16,y)]),.60),
       outside-1.55,2.00,shell,.13);
  const sections=[
    // top Z, lower Z, bottom height, extra outward reach
    [-25.06,-23.98,-2.44,-.72],[-21.1,-20.4,-2.49,-.72],
    [-19.35,-19.2,-2.86,-.72],[-18.22,-18.16,-3.28,-.72],
    [-17.50,-17.64,-3.34,-.72],[-17.14,-17.27,-3.36,-.61],
    [-16.63,-16.77,-3.36,-.12],[-16.28,-16.40,-3.36,-.04],
    [10.9,10.9,-3.36,-.04],[26.8,26.8,-3.40,-.04],
    [35.9,35.9,-3.31,-.04],[36.7,36.7,-2.95,-.04],[37.8,37.8,-2.20,-.04],
    [39.1,39.1,-1.89,-.04],[45.55,45.55,-1.89,-.04],
    [46.6,46.02,-2.08,-.04],[47.4,46.29,-2.48,-.04],[51.98,46.94,-3.06,-.04]
  ];
  const shaft=[];
  let prev;
  for(const [zt,zb,bottom,flange] of sections) {
    const top=2.64;
    const at=(r,y)=>point(r,y,mix(zb,zt,(y-bottom)/(top-bottom)));
    const ring=[
      at(-3.59,top-.05),at(-.45+flange,top-.05),
      at(-.13+flange,top-.12),at(.14+flange,top-.45),
      at(.18+flange,top-.62),at(.18+flange,bottom+.45),
      at(.12+flange,bottom+.24),at(-.13+flange,bottom+.035),
      at(-.34+flange,bottom-.03),at(-3.59,bottom+.05),
      at(-3.76,bottom+.23),at(-3.76,top-.19),at(-3.59,top-.05)
    ];
    if(prev) {
      const normals=[[0,1],[.20,1],[.47,.71],[1,.38],[1,0],[1,-.37],[.61,-.72],[.35,-1],[0,-1],[-1,-1],[-1,0],[-1,1]];
      normals.forEach(([nx,ny],i)=>quad(shaft,prev[i],ring[i],ring[i+1],prev[i+1],new T.Vector3(sign*nx,ny,0)));
    }
    if(!prev||zt===sections.at(-1)[0]) {
      const end=ring.slice(0,-1);
      const faces=T.ShapeUtils.triangulateShape(end.map(([x,y])=>new T.Vector2(x,y)),[]);
      for(const tri of faces) {
        if(!prev)tri.reverse();
        for(const j of tri)shaft.push(...end[j]);
      }
    }
    prev=ring;
  }
  addMesh('sculpted upper flange with stepped heel and lower chamfer',geometry(shaft),shell);

  // A triangular shelf rises from the low beam into the opening. Its outside
  // face is set behind the lower rail, leaving two distinct diagonal arrises.
  // The screw boss terminates at the lower rail. The web sweeps up from
  // that point; the small flat behind it belongs to the recessed seat.
  const lowerWeb=contour(T,[
    [-19.23,-17.75],[-18.48,-17.27],[-17.62,-17.04],[-12.50,-13.13],
    [-11.58,-12.49],[-10.51,-12.05],[-9.47,-11.85],
    ...profiles.frontShoe.slice(4)
  ],.92);
  side(sign,name+'setback behind the rising sill',
    contour(T,[[-20.47,-15.03],[-13.23,-14.86],[-10.85,-14.01],[-13.33,-16.92],
      [-18.44,-17.82],[-19.62,-17.46]],.30),outside-2.16,1.35,shell,.14);
  const [zc,yc]=profiles.screwCenters[0];
  lowerWeb.holes.push(circle(T,zc,yc,2.20));
  side(sign,name+'recessed lower web and window sill',lowerWeb,outside-1.20,2.35,shell,.24);
  const shoe=contour(T,[
    [-18.76,-17.30],[-17.96,-17.16],[37.98,-11.70],[39.22,-11.60],
    [39.10,-11.78],[35.43,-12.39],[34.31,-16.98],[-18.08,-22.05],[-18.55,-21.61],[-19.30,-18.34]
  ],.42);
  shoe.holes.push(circle(T,zc,yc,2.21));
  side(sign,name+'front rail with raised diagonal shelf',shoe,outside-.04,2.04,shell,.29);
  // A continuous milled wall runs down to the pocket floor in the tower.
  const fitted=profiles.rearPocket.map(([z,y])=>[-49.8+(z+49.8)*.965,-8.6+(y+8.6)*.968]);
  side(sign,name+'recessed floor of rear pocket',contour(T,fitted,.93),outside-.81,.37,lining,.17);

  const stainless=new T.MeshPhysicalMaterial({color:'#f6f3ed',metalness:.76,roughness:.21,
    clearcoat:.22,clearcoatRoughness:.12,envMapIntensity:1.62});
  const cutSteel=new T.MeshStandardMaterial({color:'#c7c6b8',metalness:.80,roughness:.23});
  const boreFinish=new T.MeshStandardMaterial({color:'#aa8c83',metalness:.52,roughness:.43});
  const boreFloor=new T.MeshStandardMaterial({color:'#3f3533',metalness:.34,roughness:.49});
  for(let index=0;index<profiles.screwCenters.length;index++) {
    const [z,y]=profiles.screwCenters[index],radius=index===0?1.67:1.62;
    const headDepth=index===0?-.14:-.91;
    const angle=(index===0?.21:index===1?.44:.03)*sign;
    function ring(radius,depth,sides=0) {
      return Array.from({length:72},(_,i)=>{
        const phase=i*2*Math.PI/72;
        // The centre fixing has a hexagonal recess. The two forward
        // fixings have six rounded lobes visible in both silver side shots.
        const a=sides?phase%(Math.PI/3)-Math.PI/6:0;
        const drive=index===0?Math.cos(Math.PI/6)/Math.cos(a):.91+.165*Math.cos(6*phase);
        const r=sides?radius*drive:radius;
        return point(depth,y+r*Math.sin(phase+angle),z+r*Math.cos(phase+angle));
      });
    }
    // Share the lathe vertices around each ring to retain the curved highlight
    // all the way to the six flat broached walls.
    function surface(title,rings,finish) {
      const vertices=rings.flat(2),indices=[];
      for(let r=1;r<rings.length;r++) {
        for(let i=0;i<72;i++) {
          const a=(r-1)*72+i,b=(r-1)*72+(i+1)%72,c=b+72,d=a+72;
          if(sign<0)indices.push(a,b,c,a,c,d);
          else indices.push(a,c,b,a,d,c);
        }
      }
      const g=new T.BufferGeometry();
      g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
      g.setIndex(indices); g.computeVertexNormals();
      const turned=addMesh(title,g,finish);
      if(index>0)formFrontClevis(T,turned,sign);
    }
    const screwRings=index===0?[
      [1,-.18],[.995,-.10],[.98,-.035],[.942,.060],[.87,.15],[.75,.228],
      [.62,.270],[.49,.285],[.42,.267,6]
    ]:[
      [1,-.26],[.996,-.15],[.981,-.043],[.949,.069],[.88,.18],[.77,.29],
      [.64,.369],[.49,.418],[.42,.399,6]
    ];
    surface('turned dome of recessed socket screw',screwRings.map(([r,x,n])=>ring(radius*r,headDepth+x,n)),stainless);
    surface('polished broach entry and socket walls',
      [ring(radius*.42,headDepth+(index===0?.267:.399),6),ring(radius*.35,headDepth+.185,6),
       ring(radius*.32,headDepth-.10,6),ring(radius*.285,headDepth-.19,6)],cutSteel);
    // Add intermediate rings where the vertical bore runs into the mitre.
    // Keep the last lip tangent to the outside face of the front casting.
    const topSeat=index===0 ? [ring(2.24,.09),ring(2.09,.015)] :
      [ring(2.18,.16),ring(2.06,.08),ring(2.02,-.005),ring(1.98,-.12),
       ring(1.94,-.25),ring(1.92,-.38),ring(1.9,-.46)];
    surface('tapered seat behind side counterbore',
      [...topSeat,ring(radius+.24,headDepth-.03),ring(radius+.035,headDepth-.23)],index===0?boreFinish:lining);
    const socket=disc(name+'shadow within recessed drive',radius*.34,.15,boreFloor,point(headDepth-.268,y,z),[sign,0,0],group,30);
    const shank=disc(name+'shadow around shank',radius*1.045,.25,boreFloor,point(headDepth-.417,y,z),[sign,0,0],group,64);
    if(index>0){
      formFrontClevis(T,socket,sign);
      formFrontClevis(T,shank,sign);
    }
  }

  // The catch has a gently crowned face, rolled edges on both ends, and a
  // brushed uncut border on each side of the central band of V grooves.
  const latchAlloy=new T.MeshPhysicalMaterial({color:'#f6cfbf',metalness:.78,roughness:.31,
    clearcoat:.22,clearcoatRoughness:.19,envMapIntensity:1.31});
  const mounting=profiles.catch.map(([z,y])=>[-35.6+(z+35.6)*.942,-12.1+(y+12.1)*.94]);
  side(sign,name+'shadow below removable catch',contour(T,mounting,.66),outside-1.23,1.56,pocket,.22);
  side(sign,name+'formed rose alloy catch',contour(T,mounting,.94),outside-.78,1.95,latchAlloy,.17);
  const latch=[],grid=[];
  const roll=t=>Math.sqrt(Math.max(0,1-(1-t)*(1-t)));
  // Ten separate parallel cuts, 0.64 mm centres. Shape the flanks and
  // polished lips independently so a moving reflection picks out the V.
  const us=[0,.002,.005,.011,.021,.035,.052,.073,.098,.124,.154,.178]
    .map(u=>[u,u*1.48,0]);
  for(let tooth=0;tooth<10;tooth++)
    for(const [offset,depth] of [[-.25,0],[-.17,-.017],[-.045,-.12],[.045,-.12],[.17,-.017],[.25,0]]){
      const dz=(tooth+offset)*.64;
      us.push([.192+dz/10.64,.34+dz/13.31,depth]);
    }
  for(const u of [.789,.818,.839,.859,.875,.89,.905,.918,.931,.943,.954,.963,.971,.979,.986,.992,.996,.999,1])
    us.push([u,u,0]);
  for(const [u,b,corrugation] of us) {
    const inset=t=>1.47*(1-roll(Math.min(1,t/.137)))+.78*(1-roll(Math.min(1,(1-t)/.07)));
    const zt=mix(-42.49,-31.85,u),yt=mix(-9.39,-5.61,u)-inset(u);
    const zb=mix(-42.01,-28.70,b),yb=mix(-18.56,-17.22,b)+inset(b);
    grid.push([0,.012,.028,.047,.10,.50,.90,.953,.972,.988,1].map(v=>{
      // The polished right flank rolls inward more deeply than the brushed
      // heel. The knurl terminates at each rounded end of the stamping.
      const edge=.14*roll(Math.min(1,Math.min(v,1-v)/.025));
      const t=mix(u,b,v);
      const crown=.18*roll(Math.min(1,t/.03))+1.1*roll(Math.min(1,(1-t)/.212));
      const dome=.022+edge+crown+.10*Math.sin(Math.PI*t);
      return point(dome+corrugation,mix(yt,yb,v),mix(zt,zb,v));
    }));
  }
  const normal=new T.Vector3(sign,0,0);
  for(let i=1;i<grid.length;i++)
    for(let j=1;j<grid[i].length;j++)
      quad(latch,grid[i-1][j-1],grid[i][j-1],grid[i][j],grid[i-1][j],normal);
  const skirt=[
    grid.map(column=>column[0]),grid.map(column=>column.at(-1)).reverse(),grid[0],grid.at(-1).slice().reverse()
  ];
  for(const chain of skirt) {
    const ends=chain.map(([x,y,z])=>point(-.81,y,z));
    for(let i=1;i<chain.length;i++) {
      const a=chain[i-1],b=chain[i];
      const outward=new T.Vector3(0,(a[1]+b[1])/2+12,(a[2]+b[2])/2+35);
      quad(latch,a,b,ends[i],ends[i-1],outward);
    }
  }
  const knurled=geometry(latch);
  smoothFillets(knurled);
  addMesh('crowned knurled catch and rolled uncut lands',knurled,latchAlloy);
}
