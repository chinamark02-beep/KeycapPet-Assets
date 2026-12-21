// DP104, shell datum in mm. X right, Y up, +Z front. Mount angle applied by assembly.
import {etchings,wordmark} from './markings.js'

export function buildCase(T,root,cfg,color){
  const {w,d,front=19.6,tilt}=cfg,W=w/2,D=d/2,angle=tilt*Math.PI/180,
    cs=Math.cos(angle),sn=Math.sin(angle),tan=Math.tan(angle)
  const C=front+D*sn,foot=1.06,bp=(C-foot)/cs,P=z=>bp-tan*z
  const R=2.95,pi=Math.PI,co=Math.cos,si=Math.sin
  const chassis=new T.Group()
  chassis.name='DP104 • anodized case • '+color
  root.add(chassis)
  const rgb={
    grey:  ['#505864','#b6bfcb','#373e49','#69707b','#1b1e25','#8e97a4','#353942'],
    silver:['#e0d6cf','#887f7c','#b1a8a2','#c8b0a2','#7b7574','#d6c7bc','#d6d2cc'],
    blue:  ['#acbfd8','#c0c8d4','#e5cbd3','#b3bfcd','#dde1e8','#d9e5ee','#c9cbd0']
  }[color]
  function mat(name,color,metalness=.78,roughness=.36){
    const m=new T.MeshStandardMaterial({color,metalness,roughness})
    m.name='DP104 / '+name
    return m
  }
  const top=mat('anodized 6063 upper',rgb[0],.73,.355),bottom=mat('anodized 6063 base',rgb[1],.76,.34),
    waist=mat('milled waist',rgb[2],.76,.34),plate=mat('satin ballast',rgb[3],.8,.315),
    bar=mat('switch carrier',rgb[4],.715,.358),glint=mat('cut edges',rgb[5],.85,.265),
    boot=mat('silicone',rgb[6],.035,.78),shadow=mat('joint core','#181920',.25,.6),
    engraving=mat('mirror milled engraving','#85858a',.989,.115),
    pits=mat('weight dot facets',rgb[3],.98,.185),
    red=mat('switches crimson','#bc3338',.68,.294),ink=mat('legends','#eaeaec',.11,.51),
    nickel=mat('USB shield','#b2b7c1',.89,.235),contact=mat('USB terminals','#cb9c56',.83,.24)
  const V=(x,y,z)=>new T.Vector3(x,y,z)
  // Surface frames are right-handed. A positive third coordinate comes out of the part.
  const down=(x,z,p)=>V(x,-p,z), underside=(x,u,h)=>V(x,-bp+sn*u-cs*h,cs*u+sn*h)
  const back=(x,p,h)=>V(x,-p,-D-h)
  function shape(name,m){
    const pos=[],norm=[],uv=[],idx=[]
    function vertex(q,n){
      pos.push(q.x,q.y,q.z)
      norm.push(n.x,n.y,n.z)
      uv.push((q.x+.63*q.y)/16,(q.z-.74*q.y)/16)
    }
    function face(outer,holes,fn,rev=false){
      const as=loop=>loop.map(([x,y])=>new T.Vector2(x,y))
      const geom=as(outer),inner=holes.map(as),triangles=T.ShapeUtils.triangulateShape(geom,inner)
      const rows=geom.concat(...inner),start=pos.length/3
      let n
      for(const [a,b,c] of triangles){
        const u=rows[a],v=rows[b],w=rows[c]
        const cross=(v.x-u.x)*(w.y-u.y)-(v.y-u.y)*(w.x-u.x)
        if(Math.abs(cross)<1e-10)continue
        if(!n)n=fn(u.x,u.y)
        idx.push(start+a, ...((cross>0)===rev?[start+c,start+b]:[start+b,start+c]))
      }
      for(const {x,y} of rows){
        const p=fn(x,y)
        const normal=fn(x+.01,y).sub(p).cross(fn(x,y+.01).sub(p)).normalize()
        vertex(p,rev?normal.negate():normal)
      }
    }
    // Connect two matching rings. Smooth only through a tangent turn, leave milled facets crisp.
    function strip(a,b,inward=false,open=false){
      const n=a.length,jump=inward?-1:1
      const start=pos.length/3
      if(n!==b.length)throw Error(name+' bridge size')
      const dir=(arr,i,j)=>arr[j].clone().sub(arr[i]).normalize()
      const tangent=(arr,i)=>{
        if(open&&i===0)return dir(arr,0,1)
        if(open&&i===n-1)return dir(arr,i-1,i)
        return dir(arr,(i+n-1)%n,i).add(dir(arr,i,(i+1)%n)).normalize()
      }
      for(const row of [a,b])for(let i=0;i<n;i++){
        const normal=tangent(row,i).cross(b[i].clone().sub(a[i])).normalize().multiplyScalar(jump)
        vertex(row[i],normal)
      }
      for(let i=0;i<n-(open?1:0);i++){
        const j=(i+1)%n,u=start+i,v=start+j
        if(inward)idx.push(u,u+n,v,v,u+n,v+n)
        else idx.push(u,v,u+n,v,v+n,u+n)
      }
    }
    function add(){
      if(!idx.length)return
      const g=new T.BufferGeometry()
      g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
      g.setAttribute('normal',new T.Float32BufferAttribute(norm,3))
      g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
      g.setIndex(idx)
      const mesh=new T.Mesh(g,m)
      mesh.name='DP104 · '+name
      mesh.receiveShadow=mesh.castShadow=true
      chassis.add(mesh)
      return mesh
    }
    return {strip,face,add}
  }
  const arc=(u,v,r,a,b,count=10)=>Array.from({length:count+1},(_,i)=>[
    u+r*co(a+(b-a)*i/count),v+r*si(a+(b-a)*i/count)])
  function rect(x,y,w,d,r,k=8){
    const l=x-w/2+r,t=y-d/2+r,a=x+w/2-r,b=y+d/2-r
    return [...arc(a,t,r,-pi/2,0,k),...arc(a,b,r,0,pi/2,k),
            ...arc(l,b,r,pi/2,pi,k),...arc(l,t,r,pi,1.5*pi,k)]
  }
  const circle=(x,y,r,k=14)=>arc(x,y,r,0,pi,k/2).slice(0,-1).concat(arc(x,y,r,pi,pi*2,k/2).slice(0,-1))
  const ring=(q,fn,h)=>q.map(([x,y])=>fn(x,y,h))
  function solid(name,m,q,fn,levels,base=true){
    const a=shape(name,m)
    let prev
    for(const [h,inset] of levels){
      const loop=q(inset),line=ring(loop,fn,h)
      if(prev)a.strip(prev,line)
      else if(base)a.face(loop,[],(x,y)=>fn(x,y,h),true)
      prev=line
    }
    const [h,i]=levels[levels.length-1]
    a.face(q(i),[],(x,y)=>fn(x,y,h))
    return a.add()
  }
  const rounded=(x,y,w,d,r,k=8)=>step=>rect(x,y,w-step*2,d-step*2,r-step,k)
  const outer=step=>rect(0,0,w-2*step,d-2*step,R-step,16)
  const openings=cfg.openings.map(o=>rounded(o.x,o.z,o.w,o.d,o.r))
  // The arrow opening is a single inverted T with two concave inside corners.
  openings.push(step=>{
    const {x,z}=cfg.arrow,r=1.16-step,s=.83+step
    const mx=9.865-step,ax=mx+19.05,top=z-ax,join=z-mx,btm=z+mx
    return [...arc(x+mx-r,top+r,r,-pi/2,0),...arc(x+mx+s,join-s,s,pi,pi/2),
      ...arc(x+ax-r,join+r,r,-pi/2,0),...arc(x+ax-r,btm-r,r,0,pi/2),
      ...arc(x-ax+r,btm-r,r,pi/2,pi),...arc(x-ax+r,join+r,r,pi,pi*1.5),
      ...arc(x-mx-s,join-s,s,pi/2,0),...arc(x-mx+r,top+r,r,pi,1.5*pi)]
  })
  const rail=shape('Top frame • 10 milled openings',top)
  rail.face(outer(.48),openings.map(q=>q(-.205)),(x,z)=>down(x,z,0),true)
  const edge=shape('Top frame • continuous 0.48 mm edge',glint)
  const rim=[[0,.48],[.045,.33],[.28,.075],[.42,.006],[.49,0],[10.62,0],[10.95,.32]]
  for(let i=1;i<rim.length;i++){
    const q=j=>ring(outer(rim[j][1]),down,rim[j][0])
    ;(i===2?edge:rail).strip(q(i-1),q(i))
  }
  for(const q of openings){
    const a=ring(q(-.205),down,0),b=ring(q(0),down,.205),c=ring(q(0),down,10.95)
    rail.strip(a,b,true);rail.strip(b,c,true)
  }
  rail.face(outer(.32),openings.map(q=>q(0)),(x,z)=>down(x,z,10.95))
  rail.add();edge.add()
  solid('Interlock • perimeter rebate',waist,outer,down,[[10.946,1.63],[11.08,1.51],[12.20,1.51],[12.26,1.56]])

  // Lower casting. The four tangent arcs share stations at the waist, break and sole.
  const heel=3.42,crease=26.26,bias=.37,waistY=12.16,parting=11.82
  const bottomOutline=i=>rect(0,heel/2,w-2*i,d-heel-2*i,R-i,16)
  const bpRing=bottomOutline(0).map(([x,z])=>down(x,z,P(z)-bias))
  const br=outer(0).map(([x,z])=>down(x,z,crease))
  const upper=ring(outer(0),down,waistY)
  const e=shape('Casting • satin shoulder',bottom),cut=shape('Casting • milled lips',glint)
  for(const i of [0,17,34,51]){
    const front=i===17||i===34
    const q=a=>a.slice(i,i+17)
    if(!front)e.strip(q(upper),q(br),false,true)
    e.strip(front?q(upper):q(br),q(bpRing),false,true)
    cut.strip(q(ring(outer(.34),down,parting)),q(upper),false,true)
  }
  const pair=(a,i)=>[a[i],a[(i+1)%a.length]]
  cut.strip(pair(ring(outer(.34),down,parting),33),pair(upper,33),false,true)
  e.strip(pair(upper,33),pair(bpRing,33),false,true)
  cut.strip(bpRing,bottomOutline(.36).map(([x,z])=>down(x,z,P(z))))
  // Close the shelf between the inset waist and the bright cut. With the
  // top cover hidden this loop still terminates against the rebate on all arcs.
  const shelfOuter=ring(outer(.34),down,parting), shelfInner=ring(outer(1.51),down,parting)
  for(const index of [0,17,34,51])e.strip(shelfInner.slice(index,index+17),shelfOuter.slice(index,index+17),false,true)
  e.strip(pair(shelfInner,33),pair(shelfOuter,33),false,true)
  const tw=W-R,td=D-R,stepP=P(-D+heel)-bias
  for(const sign of [-1,1]){
    const side=(u,p,k)=>V(sign*(W+k),-p,u)
    // The upper rail overhangs a two-step recessed side panel. Side station
    // coordinates are measured on the side elevation in s14, not a top crop.
    const contour=(delta,head)=>{
      const u=-48.6,v=16.65,r=6.5-delta
      const l=35.2-delta*2.43,g=7.86,t=6.46-delta*.52
      const first=arc(u,v,r,pi*.895,pi/2-angle,22)
      const last=arc(l,g,t,pi/2-angle,Math.asin((head-g)/t),16)
      return [[-57.85+delta,head],...first,...last]
    }
    const outside=contour(0,waistY)
    const wall=[[-td,waistY],...outside,[td,waistY],[td,P(td)-bias],[-td+heel,P(-td+heel)-bias],[-td,crease]]
    e.face(wall,[],(u,v)=>side(u,v,0),sign<0)
    const profile=[
      [0,0,waistY],[.34,-.31,parting],[.55,-.55,parting],
      [.9,-.62,parting],[1.4,-.62,parting],[1.6,-.86,11.4],
      [3.66,-.86,11.26],[4.08,-1.31,11.13]
    ]
    for(let j=1;j<profile.length;j++){
      const band=([dx,k,h])=>ring(contour(dx,h),side,k)
      ;(j===1||j===5?cut:e).strip(band(profile[j-1]),band(profile[j]),sign>0,true)
    }
    for(const end of [-1,1]){
      const n=end<0?0:outside.length-1
      const a=[side(end*td,waistY,0),side(...outside[n],0)]
      const b=[side(end*td,parting,-.34),side(...contour(.34,parting)[n],-.31)]
      if(end>0){a.reverse();b.reverse()}
      cut.strip(a,b,sign>0,true)
      const c=b.map(p=>V(sign*(W-1.51),p.y,p.z))
      e.strip(b,c,sign>0,true)
      const land=profile.slice(1).map(([dx,k,h])=>side(...contour(dx,h)[n],k))
      const inset=land.map(p=>V(sign*(W-1.51),p.y,p.z))
      e.strip(land,inset,sign*end<0,true)
    }
    const mouth=contour(4.08,11.13),topLand=[mouth[0],mouth[mouth.length-1]].map(([u,v])=>side(u,v,-1.31))
    e.strip(topLand,topLand.map(p=>V(sign*(W-1.51),p.y,p.z)),sign>0,true)
    const label=shape((sign===1?'Right':'Left')+' ledge • two rows of dimples',bottom)
    const marks=[]
    for(let i=0;i<2;i++)for(let j=0;j<9;j++){
      const loop=circle(-48.4+j*1.57+i*.78,12.42+1.38*i,.572,12)
      marks.push(loop)
      const backloop=circle(-48.4+j*1.57+i*.78,12.42+1.38*i,.314,12)
      cut.strip(ring(loop,side,-1.31),ring(backloop,side,-1.64),sign<0)
      label.face(backloop,[],(u,p)=>side(u,p,-1.64),sign<0)
    }
    label.face(contour(4.08,11.13),marks,(u,p)=>side(u,p,-1.31),sign<0)
    label.add()
  }
  // Rear bifurcated shoulder above a separate carrier. Port and sliders are
  // apertures in slanted panels, with recess walls and an independent tongue.
  const shoulders=(y,b)=>[
    [-tw,y],[-198.14+.2*b,y],
    ...arc(-192.8,10.16,5.3-.35*b,pi*.881,pi*.5,16),
    ...arc(192.8,10.16,5.3-.35*b,pi*.5,pi*.119,16),[198.14-.2*b,y],[tw,y]]
  const pa=shoulders(waistY,0),pb=shoulders(parting,1)
  cut.strip(ring(pa,back,0),ring(pb,back,-.35),true,true)
  e.face([...pb,[tw,10.95],[-tw,10.95]],[],(x,p)=>back(x,p,-1.19))
  e.strip(ring(pb,back,-.35),ring(pb,back,-1.19),true,true)
  const backEdge=t=>[...arc(-193.96,24.05,4.12-t,pi,1.5*pi,16),...arc(193.96,24.05,4.12-t,1.5*pi,2*pi,16)]
  const carrierEdge=t=>[[-198.08+t,crease],...backEdge(t),[198.08-t,crease]]
  const seam=shape('Rear shadow gap',shadow)
  e.face([...pa,[tw,crease],...carrierEdge(0).reverse(),[-tw,crease]],[],(x,p)=>back(x,p,0))
  seam.strip(ring(carrierEdge(0),back,0),ring(carrierEdge(.27),back,-.11),false,true)
  cut.strip(ring(carrierEdge(.27),back,-.11),ring(carrierEdge(.56),back,.182),false,true)
  const faceBend=(x,p,h)=>back(x,p,h-heel*(p-crease)/(stepP-crease))
  for(const sign of [-1,1]){
    const quad=(a,b)=>[[sign*a,crease],[sign*b,crease],[sign*b,stepP],[sign*a,stepP]]
    e.face(quad(198.08,tw),[],(x,p)=>faceBend(x,p,0))
    seam.face(quad(197.81,198.08),[],(x,p)=>faceBend(x,p,-.11))
    cut.face(quad(197.52,197.81),[],(x,p)=>faceBend(x,p,.182-(Math.abs(x)-197.52)*1.01))
  }
  e.add();cut.add();seam.add()
  const backPanel=shape('Rear hardware • dual angled face',bar)
  const g=shape('Rear hardware • edge breaks',glint)
  const usb=rounded(0,26.96,14.28,7.82,3.88,20)
  const controls=[[180.45,29.49,10.94,3.54],[163.06,29.49,7.12,3.54]]
  const sliders=controls.map(q=>rounded(...q,1.74,12))
  function part(loop,top){
    const out=[]
    for(let i=0;i<loop.length;i++){
      const a=loop[i],b=loop[(i+1)%loop.length]
      if(top?a[1]<=crease:a[1]>=crease)out.push(a)
      if((a[1]-crease)*(b[1]-crease)<0)out.push([a[0]+(b[0]-a[0])*(crease-a[1])/(b[1]-a[1]),crease])
    }
    return out
  }
  const upperUsb=part(usb(0),true),lowerUsb=part(usb(0),false)
  function across(pts){
    const j=pts.findIndex(([,v],i)=>v===crease && pts[(i+1)%pts.length][1]!==crease)
    return pts.slice(j).concat(pts.slice(0,j)).reverse()
  }
  backPanel.face([...carrierEdge(.56),...across(upperUsb)],[],(x,p)=>back(x,p,.182))
  backPanel.face([[-197.52,crease],...across(lowerUsb),[197.52,crease],[197.52,stepP],[-197.52,stepP]],sliders.map(q=>q(0)),(x,p)=>faceBend(x,p,.182))
  const bezel=(x,p,k)=>p<=crease?back(x,p,.182+k):faceBend(x,p,.182+k)
  const connector=shape('USB-C • black liner',shadow)
  const portLoop=q=>{
    const pts=q(0),res=[]
    for(let i=0;i<pts.length;i++){
      const a=pts[i],b=pts[(i+1)%pts.length];res.push(a)
      if((a[1]-crease)*(b[1]-crease)<0)res.push([a[0]+(b[0]-a[0])*(crease-a[1])/(b[1]-a[1]),crease])
    }
    return res
  }
  const outUsb=portLoop(usb),inUsb=outUsb.map(([x,p])=>[x*.968,26.96+(p-26.96)*.946])
  g.strip(ring(outUsb,bezel,0),ring(inUsb,bezel,-.23))
  connector.strip(ring(inUsb,bezel,-.23),ring(inUsb,back,-3.17))
  const housing=rounded(0,26.96,9.42,3.73,1.81,16)
  connector.face(inUsb,[housing(0)],(x,p)=>back(x,p,-3.17))
  const plug=shape('Receptacle • nickel rim',nickel)
  plug.face(housing(0),[housing(.31)],(x,p)=>back(x,p,-3.17))
  plug.strip(ring(housing(.31),back,-3.17),ring(housing(.31),back,-6.35))
  connector.face(housing(.31),[],(x,p)=>back(x,p,-6.35))
  solid('USB-C tongue',shadow,rounded(0,26.96,6.56,.73,.33),back,[[-6.37,0],[-3.91,0],[-3.82,.08]])
  for(let i=0;i<12;i++)solid('USB-C contact '+i,contact,rounded((i-5.5)*.48,26.60,.22,.075,.036,3),back,[[-6.33,0],[-4.06,0]])
  const metal=shape('Switch legends',ink)
  controls.forEach(([x,y,w,h],i)=>{
    const q=sliders[i]
    g.strip(ring(q(0),bezel,0),ring(q(.19),bezel,-.17))
    connector.strip(ring(q(.19),bezel,-.17),ring(q(.19),bezel,-1.62))
    connector.face(q(.19),[],(x,y)=>bezel(x,y,-1.62))
    const shift=i?-.94:0
    solid(i?'Win • Mac':'2.4G • USB • Bluetooth',red,rounded(x+shift,y,i?4.56:6.87,2.82,1.395,14),bezel,[[-1.61,0],[.34,0],[.52,.19],[.57,.33]])
    for(const {path,holes} of etchings[i]){
      metal.face(path,holes,(u,v)=>back(x-u,y-4.53+v,.204),true)
    }
  })
  plug.add();metal.add();connector.add();g.add();backPanel.add()
  undersideDetail({shape,rect,arc,circle,ring,solid,rounded,underside,bpRing,bottomOutline,cs,heel,D,R,W,boot,bottom,plate,bar,shadow,glint,pits,engraving})
  return chassis
}


function undersideDetail({shape,rect,arc,circle,ring,solid,rounded,underside,bpRing,bottomOutline,cs,heel,D,R,W,boot,bottom,plate,bar,shadow,glint,pits,engraving}){
  // In the underside datum U is distance along the table; H increases towards the desk.
  const sole=shape('Sole • bevel and weight cavity',bottom),rim=shape('Sole • pocket bevel',glint)
  const y0=(-D+heel+.36)/cs
  const weightArc=t=>{
    const r=15.4-t,cx=182.55,cy=2.00
    return [[-197.95+t,y0+6.05+t],[197.95-t,y0+6.05+t],
      ...arc(cx,cy,r,0,Math.PI/2,24),...arc(-cx,cy,r,Math.PI/2,Math.PI,24)]
  }
  const pocket=t=>[[-197.95+t,y0],[197.95-t,y0],...weightArc(t).slice(2)]
  const outline=bottomOutline(.36).map(([x,z])=>[x,z/cs])
  // A U-shaped seat, open on the rear-facing shoulder.
  const seat=[...outline,pocket(-.16)[0],...pocket(-.16).slice(1).reverse()]
  const soles=[]
  for(let ix of [-1,1])for(let iz of [-1,1]){
    const x=ix*(W-9.83),z=iz>0?59.49:-56.30
    const socket=rounded(x,z,11.22,11.22,2.95,11)
    soles.push(socket(0))
    sole.strip(ring(socket(0),underside,0),ring(socket(.1),underside,-.37))
    sole.face(socket(.1),[],(a,b)=>underside(a,b,-.37))
    const pad=shape('Foot '+(ix>0?'right':'left')+' '+(iz>0?'front':'rear'),boot)
    let prev
    for(const [n,h] of [[.23,-.369],[.23,.64],[.31,.87],[.5,1.03],[.68,1.06]]){
      const loop=ring(socket(n),underside,h)
      if(prev)pad.strip(prev,loop)
      prev=loop
    }
    const well=rounded(x,z,5.53,5.53,2.02,10)
    pad.face(socket(.68),[well(0)],(u,v)=>underside(u,v,1.06))
    pad.strip(ring(well(0),underside,1.06),ring(well(.46),underside,.626))
    pad.face(well(.46),[],(u,v)=>underside(u,v,.626))
    pad.face(socket(.23),[],(u,v)=>underside(u,v,-.369),true)
    pad.add()
  }
  const logo=wordmark.map(q=>{
    const centre=(Math.max(...q.map(p=>p[0]))+Math.min(...q.map(p=>p[0])))*.5
    return q.map(([x,y])=>[-(x*.90+.10*centre-74.5)*.29,56.52+(y-15)*.25])
  })
  const inset=shape('Sole • blind stamp Ticktype',plate)
  const holes=[[[113,15],[118,15],[117,18],[112,18]],[[137,14],[141,13],[142,15],[136,16]]]
  const signed=q=>q.reduce((n,[x,y],i)=>n+x*q[(i+1)%q.length][1]-y*q[(i+1)%q.length][0],0)
  const orient=q=>signed(q)<0?q.slice().reverse():q
  for(const [i,path] of logo.entries()){
    const counter=i>6?[holes[i-7].map(([x,y])=>[-(x-74.5)*.29,56.52+(y-15)*.25])]:[]
    inset.face(path,counter,(u,v)=>underside(u,v,-.14))
    rim.strip(ring(orient(path),underside,0),ring(orient(path),underside,-.14))
    for(const q of counter){
      rim.strip(ring(orient(q),underside,-.14),ring(orient(q),underside,0))
      sole.face(q,[],(u,v)=>underside(u,v,0))
    }
  }
  sole.face(seat,[...soles,...logo],(u,v)=>underside(u,v,0))
  rim.strip(ring(pocket(-.16).slice(1),underside,0).concat([underside(...pocket(-.16)[0],0)]),
            ring(pocket(.14).slice(1),underside,-.27).concat([underside(...pocket(.14)[0],-.27)]),false,true)
  sole.face(pocket(.14),[],(u,v)=>underside(u,v,-.43))
  sole.add();rim.add();inset.add()
  solid('Heel • continuation of rear insert',bar,rounded(0,y0+2.96,395.45,5.75,.41),underside,[[-.42,0],[-.24,0],[-.065,.19]])
  const weight=shape('Ballast • perforated field',plate)
  weight.strip(ring(weightArc(.24),underside,-.425),ring(weightArc(.24),underside,-.218))
  weight.strip(ring(weightArc(.24),underside,-.218),ring(weightArc(.425),underside,-.055))
  weight.face(weightArc(.24),[],(u,v)=>underside(u,v,-.425),true)
  // Source coordinates are read from the back with the port at the top edge.
  const pixel=(x,y)=>[(967.0-x)/3.99,(y-547.52)/3.955+1.48]
  const digits=[
   [[342,401],[383,401],[383,422],[363,422],[363,497],[383,497],[383,519],[342,519]],
   [[392,401],[412,401],[433,422],[433,497],[412,519],[392,519],[392,497],[402,497],[412,487],[412,432],[402,422],[392,422]],
   [[466,401],[507,401],[507,422],[487,422],[487,456],[507,456],[507,478],[487,478],[487,519],[466,519]],
   [[516,401],[535,401],[557,422],[557,456],[535,478],[516,478],[516,456],[525,456],[536,445],[536,432],[525,422],[516,422]],
   [[590,401],[639,401],[639,497],[667,497],[667,519],[590,519],[590,497],[617,497],[617,422],[590,422]],
   [[700,422],[721,401],[741,401],[741,422],[731,422],[721,432],[721,487],[731,497],[741,497],[741,519],[721,519],[700,497]],
   [[750,401],[770,401],[791,422],[791,497],[770,519],[750,519],[750,497],[760,497],[770,487],[770,432],[760,422],[750,422]],
   [[824,401],[845,401],[845,445],[856,456],[893,456],[893,401],[914,401],[914,519],[893,519],[893,478],[845,478],[824,456]],
   [[947,498],[969,498],[969,519],[947,519]],
   [[1462,404],[1531,404],[1525,428],[1511,428],[1494,494],[1472,494],[1487,428],[1456,428]],
   [[1541,404],[1553,404],[1553,437],[1587,437],[1587,458],[1553,458],[1553,494],[1532,494],[1532,436]],
   [[1562,503],[1587,503],[1587,524],[1562,524]]
  ]
  const tt=[[1455,395],[1562,395],[1562,428],[1596,428],[1596,467],[1562,467],[1562,494],[1596,494],[1596,533],[1553,533],[1553,503],[1524,503],[1524,437],[1518,437],[1501,503],[1461,503],[1476,437],[1445,437]]
  const badges=[...digits.slice(0,9),tt]
  function near(q,x,y){
    let inside=false
    for(let i=0;i<q.length;i++){
      const [a,b]=q[i],[c,d]=q[(i+1)%q.length]
      if((y>b)!==(y>d)&&x<(c-a)*(y-b)/(d-b)+a)inside=!inside
      const t=Math.min(1,Math.max(0,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)))
      if(Math.hypot(x-a-t*(c-a),y-b-t*(d-b))<5.55)return true
    }
    return inside
  }
  const dots=[]
  for(const [start,top,m,n] of [[305,390.85,52,11],[1396.6,404.8,18,9]]){
    for(let j=0;j<n;j++)for(let i=0;i<m;i++){
      if((i===0||i===m-1)&&(j===0||j===n-1))continue
      const x=start+i*13.75,y=top+j*13.785
      if(!badges.some(q=>near(q,x,y)))dots.push(pixel(x,y))
    }
  }
  for(let u=-3;u<=3;u++)for(let v=-3;v<=3;v++){
    const a=Math.abs(u),b=Math.abs(v)
    if((a===3&&b<=1)||(a===1&&b>=1)||(b===3&&a<=1)||(b===1&&a>=1)){
      dots.push(pixel(1119.2+u*13.75,459.85+v*13.75))
      dots.push(pixel(1239.9+(u-v)*9.723,459.85+(u+v)*9.723))
    }
  }
  const dotFloors=shape('Ballast • '+dots.length+' blind round pockets',pits)
  const dotLoops=dots.map(([x,y])=>{
    const q=circle(x,y,.895,12),ch=circle(x,y,.761,12)
    dotFloors.strip(ring(q,underside,-.055),ring(ch,underside,-.282))
    dotFloors.face(ch,[],(u,v)=>underside(u,v,-.282))
    return q
  })
  const mirror=shape('Ballast • DP104. and Ticktype chamfered inlays',engraving)
  const glyph=q=>orient(q.map(([x,y])=>pixel(x,y)))
  const outside=badges.map(glyph),inside=digits.slice(9).map(glyph)
  const slot=rect(...pixel(1337,460),2.39,12.61,1.16,10)
  outside.push(slot)
  weight.face(weightArc(.425),[...dotLoops,...outside],(u,v)=>underside(u,v,-.055))
  const recess=outside[9]
  weight.face(recess,inside,(u,v)=>underside(u,v,-.188))
  weight.strip(ring(recess,underside,-.055),ring(recess,underside,-.188))
  for(const q of [...outside.slice(0,9),slot,...inside]){
    const h=inside.includes(q)?-.188:-.055
    mirror.strip(ring(q,underside,h),ring(q,underside,-.352))
    mirror.face(q,[],(u,v)=>underside(u,v,-.352))
  }
  weight.add();dotFloors.add();mirror.add()
}
