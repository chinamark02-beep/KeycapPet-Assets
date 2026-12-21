// CU • independent machined profiles from owner's plan & CU vendor slides 12, 13.
// Coordinates are mm. The bottom plane is horizontal after the 3° case rotation.
import atlas from '../../../../keycaps/NUT65-CU-Owner-Set/3d/model/art-data.js'
export const RakeDeg=3
// Rectified front witness points on the owner's photograph imply 109.9–111.2 mm.
// Keep fixed switch centres and well clearance. Only the outer envelope follows D.
const pitch=19.05,W=1486*pitch/90,D=110.85,A=W/2,B=D/2,C=-pitch/84,Z=-5*pitch/84
const base=z=>-15.2+(z-C)*Math.tan(RakeDeg*Math.PI/180)
const xs=(u)=>W*(.5-u/942),zs=(v)=>C+D*(v/320-.5)

// Closed contour with actual circular tangency. Insets follow offsets of the same
// four corner centres. Refine corners only, to keep the long flats optically flat.
function rr(u,v,w,d,r,n=10){
 const out=[]
 for(const [x,y,a] of [[1,-1,-1],[1,1,0],[-1,1,1],[-1,-1,2]])
  for(let i=0;i<=n;i++){
   const t=(a+i/n)*Math.PI/2
   out.push([u+x*(w/2-r)+Math.cos(t)*r,v+y*(d/2-r)+Math.sin(t)*r])
  }
 return out
}
const inflate=(r,a)=>rr(r[0],r[1],r[2]+2*a,r[3]+2*a,r[4]+a,r[5])
const frame=a=>rr(0,C,W-2*a,D-2*a,4.05-a,18)
const hr=y=>(x,z)=>[x,typeof y==='function'?y(z):y,z]
const floor=(d=0)=>hr(z=>base(z)+d)
const wall=z=>(x,y)=>[x,y,z]
const footprint=([x,y,w,h,r])=>[xs(x+w/2),zs(y+h/2),W*w/942,D*h/320,r*W/942]

function well(out){
 // The half-unit stop is part of the front rail on both owner and vendor photos.
 const q=rr(0,Z,16*pitch+.94+2*out,5*pitch+.94+2*out,1.21+out)
 const z=Z+2.5*pitch+.47+out,x=4.75*pitch,h=Z+1.5*pitch+.46+out
 const r=.93+out,t=.96-out,p=x+pitch*.25-.42-out,l=x-pitch*.25+.42+out
 const res=q.slice(0,22)
 function arc(u,v,r,st,dir){for(let i=0;i<=10;i++){const s=(st+dir*i/10)*Math.PI/2;res.push([u+r*Math.cos(s),v+r*Math.sin(s)])}}
 arc(p+r,z-r,r,1,1);arc(p-t,h+t,t,0,-1);arc(l+t,h+t,t,-1,-1);arc(l-r,z-r,r,0,1)
 return res.concat(q.slice(22))
}
export function buildNutCase(T,assembly){
 const group=new T.Group();group.name='NUT65-CU • case';assembly.add(group)
 const mat=(name,color,metalness,roughness,coat=0)=>new T.MeshPhysicalMaterial({name:'CU • '+name,color,metalness,roughness,clearcoat:coat,clearcoatRoughness:.27})
 const ruby=mat('garnet bead-blasted anodized',0xb51e2a,.68,.395,.085)
 const edge=mat('polished scarlet cutting bevel',0xd3373d,.82,.26,.105)
 const cheek=mat('anodized vertical return',0xa71724,.69,.37,.075)
 const copper=mat('satin copper gold',0xdab460,.91,.31,.10)
 const facets=mat('milled copper edge',0xf1d186,.95,.21,.075)
 const recess=mat('copper inlet',0x826236,.82,.405)
 const insert=mat('pearl silver weight',0xc9c2ba,.76,.425,.06)
 const silver=mat('polished nickel bevel',0xe2dbcd,.92,.245)
 const seam=mat('compressed gasket',0x3d2524,.14,.60)
 const black=mat('black elastomer',0x22242d,.025,.77)
 const dark=mat('graphite interior',0x151624,.125,.66)
 const plate=mat('coated mounting plate',0x292b33,.47,.54)
 const frost=mat('frosted window off',0xa7a5a4,.08,.53)
 const enamel=mat('vermillion enamel',0xb81724,.34,.325,.38)
 const ink=mat('off-white pad print',0xfffdf7,.065,.485)
 const onyx=mat('black nickel inset',0x26252b,.72,.26,.085)
 // Mild isotropic bead-blast variation. UVs are derived from sheet lengths in mm.
 let seed=79
 const grit=new Uint8Array(128*128*4)
 for(let n=0;n<grit.length;n+=4){
  const r=(seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296
  grit.set([255,Math.round(210+r*44),255,255],n)
 }
 const tex=new T.DataTexture(grit,128,128,T.RGBAFormat)
 tex.name='CU • oxide grain';tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.minFilter=T.LinearMipmapLinearFilter
 tex.magFilter=T.LinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true
 for(const m of [ruby,cheek,copper,insert])m.roughnessMap=tex

 function mesh(name,m,xyz,uv,idx){
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(xyz.flat(),3))
  g.setAttribute('uv',new T.Float32BufferAttribute(uv.flat(),2))
  g.setIndex(idx);g.computeVertexNormals()
  const obj=new T.Mesh(g,m);obj.name='CU • '+name;obj.castShadow=obj.receiveShadow=true;group.add(obj)
  return obj
 }
 function panel(name,m,q,holes,fn,reverse=false){
  const t=x=>x.map(p=>new T.Vector2(...p)),p=[q,...holes].flat()
  let idx=T.ShapeUtils.triangulateShape(t(q),holes.map(t)).flat()
  if(reverse)idx.reverse()
  return mesh(name,m,p.map(v=>fn(...v)),p.map(([x,y])=>[x/12,y/12]),idx)
 }
 // A layer is a parametric contour with its own exact surface mapping.
 function band(name,m,[q,fn],[r,gn],flip=false,skip=[]){
  const n=q.length,lo=q.map(v=>fn(...v)),hi=r.map(v=>gn(...v)),idx=[],uv=[],points=[]
  let s=0
  for(let i=0;i<n;i++){
   const j=(i+1)%n
   const u=new T.Vector3(...lo[i]),v=new T.Vector3(...lo[j]),a=new T.Vector3(...hi[i]),b=new T.Vector3(...hi[j])
   const end=s+v.distanceTo(u)/12
   if(!skip.includes(i)){
    const k=points.length
    points.push(lo[i],hi[i],lo[j],hi[j]);uv.push([s,0],[s,a.distanceTo(u)/12],[end,0],[end,b.distanceTo(v)/12])
    idx.push(k,k+1,k+2,k+2,k+1,k+3)
   }
   s=end
  }
  if(flip)idx.reverse()
  const obj=mesh(name,m,points,uv,idx)
  // Preserve tangent normals at the circular returns. Hard folds retain their edge.
  const a=obj.geometry.attributes.normal
  function smooth(i,j){
    const u=new T.Vector3().fromBufferAttribute(a,i),v=new T.Vector3().fromBufferAttribute(a,j)
    if(u.dot(v)<.982)return
    u.add(v).normalize();a.setXYZ(i,u.x,u.y,u.z);a.setXYZ(j,u.x,u.y,u.z)
  }
  for(let i=0;i<a.count;i+=4){
   const j=(i+4)%a.count
   if(points[i+2].every((v,k)=>Math.abs(v-points[j][k])<1e-6)){smooth(i+2,j);smooth(i+3,j+1)}
  }
  return obj
 }
 const row=(a,y)=>[frame(a),hr(y)]
 const top=row(.36,1.30),g1=row(.262,1.265),g2=row(.038,1.045),g3=row(0,.955)
 const g4=row(0,-7.01),g5=row(.095,-7.125),g6=row(.28,-7.27)
 const aperture=[well(.19),hr(1.30)],mouth=[well(0),hr(1.11)],end=[well(0),hr(-7.27)]
 panel('single milled top and Fn bridge',ruby,top[0],[aperture[0]],top[1],true)
 band('upper arris',ruby,g1,top);band('polished top perimeter',edge,g2,g1);band('outer shoulder',cheek,g3,g2)
 band('keywell chamfer',edge,mouth,aperture,true);band('keywell return',cheek,end,mouth,true)
 band('side and back walls',cheek,g4,g3,false,[37])
 band('lower shoulder',cheek,g5,g4);band('lower anodized bevel',edge,g6,g5)
 panel('lower shell return',cheek,g6[0],[end[0]],g6[1])
 const front=C+B,windowLen=(2*(A-5.6)-3*1.95)/4
 const slots=Array.from({length:4},(_,i)=>[(i-1.5)*(windowLen+1.95),-4.92,windowLen,1.06,.42])
 const flat=(x0,x1,y0,y1)=>[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]
 panel('four separate diffuser slots',cheek,flat(-A+4.05,A-4.05,-7.01,.955),slots.map(x=>inflate(x,.11)),wall(front))
 for(const [i,s] of slots.entries()){
  const full=[inflate(s,.11),wall(front)],opening=[inflate(s,0),wall(front-.11)],seal=[inflate(s,0),wall(front-.37)]
  band('window chamfer '+i,edge,full,opening,true);band('window return '+i,seam,opening,seal,true)
  panel('diffuser '+i,frost,seal[0],[],seal[1])
 }
 const shoulder=row(.66,-7.65),waist=row(1.38,-7.37)
 band('aluminium lower cut',silver,waist,g6)
 band('gasket line',seam,row(1.38,-7.65),waist)
 panel('gold rim return',facets,shoulder[0],[frame(1.38)],shoulder[1],true)
 // The rear copper cheek is pinched in at the desk plane and returns to full
 // width over the first 30 mm. The four tangent points are shared by all bands.
 function baseLoop(i,y,offset){
  const q=frame(i),r=[]
  for(let k=0;k<q.length;k++){
   const [x,z]=q[k]
   r.push([x-Math.sign(x)*offset*Math.max(0,Math.min(1,(C-B+33-z)/29)),z])
   if(k===18||k===56){
    const mid=[60,38,33,30,24,16,8]
    for(const d of (k===56?mid:mid.reverse())){
     const v=Math.max(0,Math.min(1,(33-d)/29))
     r.push([x-Math.sign(x)*offset*v,C-B+d])
    }
   }
  }
  return [r,y]
 }
 const b0=baseLoop(1.43,floor(),2.95),b1=baseLoop(.73,floor(.715),2.95)
 const b2=baseLoop(.73,hr(-8.09),.02),b3=baseLoop(.66,hr(-7.65),0)
 band('diamond cut foot chamfer',facets,b0,b1)
 band('swept copper cheek',copper,b1,b2,false,[b1[0].length-1])
 band('machined copper lip',facets,b2,b3)
 const [xl,zr]=b1[0][0],xh=b2[0][0][0],low=base(zr)+.715,high=-8.09,mid=(high+low)*.5
 const slot=[0,mid,12.65,5.67,1.50]
 panel('USB-C port surround',copper,[[-xl,low],[xl,low],[xh,high],[-xh,high]],[inflate(slot,.3)],wall(zr),true)
 const R=(s,i,d)=>[inflate(s,i),wall(zr+d)]
 band('port cut lip',facets,R(slot,.30,0),R(slot,0,.30))
 band('port bore',recess,R(slot,0,.30),R(slot,0,1.92))
 const connector=[0,mid,9.3,3.53,1.64]
 panel('connector bed',dark,inflate(slot,0),[inflate(connector,.24)],wall(zr+1.92),true)
 band('USB housing',silver,R(connector,.24,1.92),R(connector,.24,1.45),true)
 panel('USB contact rim',silver,inflate(connector,.24),[inflate(connector,0)],wall(zr+1.45),true)
 band('USB insert well',onyx,R(connector,0,1.45),R(connector,0,4.05))
 panel('USB cavity',black,inflate(connector,0),[],wall(zr+4.05),true)
 const pin=[0,mid,6.42,.78,.29]
 band('USB inner tongue',dark,R(pin,0,4.05),R(pin,0,2.12),true)
 panel('USB tongue edge',plate,inflate(pin,0),[],wall(zr+2.12),true)
 for(let i=0;i<12;i++)panel('USB brass pad '+i,facets,flat((i-5.5)*.48-.118,(i-5.5)*.48+.118,zr+2.19,zr+3.89),[],hr(mid+.396),true)

 const cutouts=atlas.keys.map(k=>[(k.x+k.w*.5-751)*pitch/90,Z+(k.row-2)*pitch,14.05,14.05,.36,3])
 const stabilizers=[]
 for(const [i,k] of atlas.keys.entries()){
   if(k.u<2)continue
   for(const dir of [-1,1])stabilizers.push([cutouts[i][0]+dir*(k.code==='Space'?50:11.9),cutouts[i][1],6.86,13.25,.54,3])
 }
 const plY=-4.35
 const plateShape=well(-.035)
 panel('switch plate • 67 square cutouts',plate,plateShape,[...cutouts,...stabilizers].map(s=>inflate(s,.17)),hr(plY),true)
 panel('absorber below plate',dark,well(-.015),[],hr(-6.28),true)
 for(const [i,s] of [...cutouts,...stabilizers].entries()){
  const label=i<67?atlas.keys[i].code:'stabilizer '+(i-67)
  band(label+' • bare brass cut',facets,[inflate(s,0),hr(plY-.16)],[inflate(s,.17),hr(plY)],true)
  band(label+' • switch seat',plate,[inflate(s,0),hr(-6.28)],[inflate(s,0),hr(plY-.16)],true)
  const t=i<67?dark:insert
  band(label+' • top housing',t,[inflate(s,-.14),hr(-6.28)],[inflate(s,-.19),hr(-3.82)])
  panel(label+' • shoulder',t,inflate(s,-.19),[],hr(-3.82),true)
 }
 // Shared machined recess of the silver weight, emblem and number plaque.
 const wellBack=footprint([16.9,26.2,908.2,154.5,10.8])
 const pads=[[20.1,7.4],[848,7.4],[32,292],[831,292]].map(([x,y])=>footprint([x,y,74,14.2,6.85]))
 panel('recessed underside',copper,b0[0],[wellBack,...pads].map(s=>inflate(s,.30)),floor())
 const cup=(name,s)=>{
  band(name+' • lower lip',facets,[inflate(s,.30),floor()],[inflate(s,0),floor(.26)],true)
  band(name+' • inner wall',recess,[inflate(s,0),floor(.26)],[inflate(s,0),floor(.91)],true)
  panel(name+' • pocket floor',recess,inflate(s,0),[],floor(.91))
 }
 cup('weight',wellBack)
 const solid=(name,s,m,edge,d,off=.06)=>{
  const ring=[inflate(s,-d),floor(off)],rim=[inflate(s,0),floor(off+d)],seat=[inflate(s,0),floor(.91)]
  panel(name,m,ring[0],[],ring[1]);band(name+' • polished bevel',edge,ring,rim);band(name+' • return',m,rim,seat)
 }
 for(const [i,s] of pads.entries()){
  cup('foot '+i,s);solid('foot '+i,s,black,black,.21,-.94)
 }
 const main=footprint([108,29,814,148.7,8])
 solid('inset weight',main,insert,silver,.23)
 solid('badge',footprint([19.8,29,84,99.4,7]),insert,silver,.18)
 solid('NUT-CU plaque',footprint([19.8,132,84,45.7,7]),enamel,edge,.24)
 // The portrait and the paired acorn marks share the underside plane but have
 // their own machined boundaries. Art is defined in a bottom-facing 942 × 320 grid.
 const M='moveTo',L='lineTo',C3='bezierCurveTo',Q='quadraticCurveTo'
 const stamp=(name,m,lines,depth=.026)=>{
  const p=new T.Shape()
  for(const [call,...v] of lines)p[call](...v)
  const q=p.getPoints(12).map(s=>[xs(s.x),zs(s.y)])
  if(q[0][0]===q.at(-1)[0]&&q[0][1]===q.at(-1)[1])q.pop()
  panel(name,m,q,[],floor(depth))
  // Extrude to the inset so that polished silhouettes do not float at grazing angles.
  const signed=q.reduce((sum,[x,y],i)=>sum+x*q[(i+1)%q.length][1]-y*q[(i+1)%q.length][0],0)
  band(name+' • print edge',m,[q,floor(depth)],[q,floor(.06)],signed<0)
 }
 stamp('little acorn cap',ink,[[M,449,117],[C3,438,104,446,90,459,83],[L,453,76],[Q,451,70,457,73],[L,466,79],[C3,485,64,500,72,496,82],[C3,490,95,460,119,449,117]])
 stamp('little acorn hull',ink,[[M,456,123],[C3,473,114,490,101,497,89],[C3,495,108,499,127,509,136],[Q,504,139,503,143],[C3,484,150,464,136,456,123]])
 stamp('little acorn glint',insert,[[M,467,124],[L,474,120],[Q,480,132,492,136],[Q,477,138,467,124]],.006)
 stamp('large acorn cap',ink,[[M,501,83],[C3,497,68,514,57,535,58],[Q,537,43,545,40],[Q,549,40,547,44],[L,542,58],[C3,561,58,579,72,573,88],[C3,555,94,518,91,501,83]])
 stamp('large acorn hull',ink,[[M,503,91],[Q,529,99,569,94],[C3,564,124,549,142,532,144],[L,525,150],[C3,507,139,497,119,503,91]])
 stamp('cap polished facet',onyx,[[M,544,91],[L,559,61],[C3,570,66,577,79,573,88],[Q,566,91,544,91]],.002)
 stamp('shell polished facet',onyx,[[M,541,96],[L,569,94],[C3,564,124,549,142,532,144],[L,525,150],[Q,518,144,515,140]],.002)
 stamp('shell glint',silver,[[M,554,101],[L,559,101],[C3,558,113,552,125,541,129],[Q,550,118,554,101]],-.019)
 // Domed badge with cut eyes and a pearl base.
 const med=(name,x,y,w,h,r,col,z)=>{
  const path=inflate(footprint([x,y,w,h,r]),0)
  panel(name,col,path,[],floor(z))
  band(name+' • wall',col,[path,floor(z)],[path,floor(.06)])
 }
 med('badge engraving',36,50,42,50,20,recess,.022)
 med('badge domed profile',38,52,39,49,18,insert,.002)
 med('badge visor',29,86,57,20,9,recess,-.013)
 med('badge polished ledge',31,87,54,18,8,silver,-.034)
 for(const x of [47,61])med('badge eye',x,65,3.6,13,1.65,onyx,-.02)
 const chars=[
  [[0,14],[0,0],[3,0],[10,8],[10,0],[13,0],[13,14],[10,14],[3,6],[3,14]],
  [[0,0],[3,0],[3,11],[9,11],[9,0],[12,0],[12,12],[10,14],[2,14],[0,12]],
  [[0,0],[12,0],[12,3],[7.6,3],[7.6,14],[4.3,14],[4.3,3],[0,3]],
  [[0,6],[7,6],[7,9],[0,9]],
  [[12,0],[12,3],[3,3],[3,11],[12,11],[12,14],[2,14],[0,12],[0,2],[2,0]]
 ]
 let x=21.8
 for(const i of [0,1,2,3,4,1]){
  const ch=chars[i]
  const outline=ch.map(([u,v])=>[xs(x+u*.968),zs(146+v)])
  panel('NUT-CU • '+'NUT-C'[i],ink,outline,[],floor(.01))
  band('NUT-CU • relief',ink,[outline,floor(.01)],[outline,floor(.06)],true)
  x+=Math.max(...ch.map(p=>p[0]))*.968+2
 }
 return group
}
