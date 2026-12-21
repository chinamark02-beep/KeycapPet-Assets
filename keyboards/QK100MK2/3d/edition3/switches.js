// External mechanism, in millimetres. Profile inferred from QK100 Mk2 29.jpg
// and the sockets in 28.jpg. This models the visible travel and fit, not
// the contact stack, electronics, or the inside of the switch below the plate.
export function switches(T, layout, board) {
  const root = new T.Group(), units = Object.create(null)
  root.name = 'Mk2 / plate, sockets and sliders'
  const colors = new Map()
  const color = hex => {
    if (!colors.has(hex)) colors.set(hex, new T.Color(hex))
    return colors.get(hex)
  }
  const materials = {}
  const addMaterial = (role, roughness, metalness) => {
    const mat = new T.MeshStandardMaterial({vertexColors:true,roughness,metalness})
    mat.name = 'Mk2 ' + role
    materials[role] = mat
  }
  addMaterial('switch',.40,.018)
  addMaterial('stem',.305,.007)
  addMaterial('wire',.245,.83)
  addMaterial('plate',.553,.046)

  function rect(w,h,r=0,x=0,y=0,n=2) {
    const points=[]
    for(let i=0;i<4;i++){
      const X=x+(i===0||i===3?1:-1)*(w/2-r)
      const Y=y+(i<2?1:-1)*(h/2-r)
      if(!r){points.push([X,Y]);continue}
      for(let j=0;j<=n;j++){
        const a=(i+j/n)*Math.PI*.5
        points.push([X+Math.cos(a)*r,Y+Math.sin(a)*r])
      }
    }
    return points
  }

  // Each layer is a continuous border. Joining two borders also supports a
  // ledge or bevel. Inner contours wind the other way around the guide bore.
  function batch(){
    const xyz=[],rgb=[],tri=[]
    function vertex(p,z,shade){
      const c=color(shade)
      xyz.push(p[0],p[1],z);rgb.push(c.r,c.g,c.b)
      return xyz.length/3-1
    }
    function loop(a,za,b,zb,ca,cb=ca,invert=false){
      for (let i=0;i<a.length;i++){
        const j=(i+1)%a.length
        const u=vertex(a[i],za,ca),v=vertex(a[j],za,ca)
        const w=vertex(b[j],zb,cb),q=vertex(b[i],zb,cb)
        if(invert)tri.push(u,q,w,w,v,u)
        else tri.push(u,v,w,w,q,u)
      }
    }
    function lid(a,z,c,holes=[],flip=false){
      const V=pts=>pts.map(p=>new T.Vector2(...p))
      const faces=T.ShapeUtils.triangulateShape(V(a),holes.map(V))
      const start=xyz.length/3
      for(const rim of [a,...holes])for(const p of rim)vertex(p,z,c)
      for(const [i,j,k] of faces){
        if(flip)tri.push(start+k,start+j,start+i)
        else tri.push(start+i,start+j,start+k)
      }
    }
    function loft(rings,inks,open=false){
      for(let i=1;i<rings.length;i++){
        const [a,z]=rings[i-1],[b,Z]=rings[i]
        loop(a,z,b,Z,inks[i-1],inks[i])
      }
      if(!open){
        lid(...rings[0],inks[0],[],true)
        lid(...rings[rings.length-1],inks[inks.length-1])
      }
    }
    function block(x,y,w,h,z,Z,c,r=0,b=0){
      const a=rect(w,h,r,x,y,1)
      const layers=[[a,z],[a,Z-b]]
      if(b) layers.push([rect(w-2*b,h-2*b,r?Math.max(.013,r-b):0,x,y,1),Z])
      loft(layers,layers.map(()=>c))
    }
    function done(){
      const geo=new T.BufferGeometry()
      geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
      geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
      geo.setIndex(tri);geo.computeVertexNormals()
      geo.computeBoundingBox();geo.computeBoundingSphere()
      return geo
    }
    return {loop,lid,loft,block,done}
  }

  const white=0xfff9ed, milk=0xf5f1e6, warm=0xe5e0d5, side=0xbab7ad
  const pale=0xffefc6, ivory=0xfff8e0, shadow=0x706861
  const cream=0xefcc89, cavity=0x534e49, steel=0xaca49a

  // A rectangular chute is left open all the way through the support. The
  // ivory shoulder descends through it while the plate and outer frame stay put.
  function housing(){
    const a=batch()
    const flange=rect(15.48,15.48,.53), flangeLip=rect(15.20,15.20,.39)
    const bore=rect(6.48,6.48,.29), mouth=rect(6.85,6.85,.46)
    const plug=rect(13.80,13.80,.41)
    a.lid(plug,-8.53,cavity,[],true)
    a.lid(bore,-8.53,cavity)
    a.loop(plug,-8.53,plug,-7.49,shadow,side)
    a.loop(plug,-7.49,flange,-7.49,side)
    a.loop(flange,-7.49,flange,-6.95,side,warm)
    a.loop(flange,-6.95,flangeLip,-6.81,warm,milk)
    a.lid(flangeLip,-6.81,warm,[bore])
    a.loop(bore,-8.53,bore,-2.565,shadow,warm,true)
    a.loop(bore,-2.565,mouth,-2.42,warm,white,true)
    const crown=rect(10.37,10.40,.43)
    const ledge=rect(10.92,10.96,.67)
    const lip=rect(10.75,10.82,.62)
    a.loop(ledge,-3.22,lip,-2.59,warm,milk)
    a.loop(lip,-2.59,crown,-2.42,milk,white)
    a.lid(crown,-2.42,white,[mouth])
    a.lid(ledge,-3.22,side,[bore],true)
    // Broad tapered sides plus two open grooves on either side of each latch.
    for(const sign of [-1,1]){
      const wall=(width,length,offset,z,r)=>[rect(width,length,r,sign*offset,0,1),z]
      const strut=(depth,y,z)=>[rect(1.26,depth,.125,sign*4.53,y,1),z]
      a.loft([wall(3.65,6.66,5.16,-6.81,.26),wall(2.84,6.66,4.75,-4.65,.23),
        wall(1.98,6.66,4.33,-3.22,.21)],[side,warm,milk])
      for(const dir of [-1,1]){
        a.loft([strut(3.71,dir*5.19,-6.81),strut(2.96,dir*4.82,-4.7),
          strut(1.92,dir*4.30,-3.22)],[side,warm,milk])
      }
      a.loft([[rect(7.79,1.81,.16,0,sign*4.26,1),-6.81],
        [rect(7.79,1.81,.1,0,sign*4.26,1),-3.22]],[0x857e72,milk])
      // Dark cutouts reveal a pair of inner spring clips.
      a.block(0,sign*6.28,7.55,1.17,-6.79,-6.56,cavity,.055)
      a.block(0,sign*7.06,7.79,.383,-6.81,-6.15,warm,.067,.063)
      a.block(0,sign*7.51,2.51,.41,-6.81,-6.73,shadow,.064)
      for(const dir of [-1,1]){
        a.block(sign*6.30,dir*5.56,1.49,2.56,-6.81,-6.706,0x87817a,.16)
        a.block(sign*7.26,dir*5.53,.38,3.58,-6.81,-6.24,warm,.053,.048)
      }
    }
    return a.done()
  }
  function clips(){
    const a=batch()
    for(const dir of [-1,1]){
      a.block(0,dir*6.37,5.81,.34,-6.56,-6.25,steel,.04,.036)
      for(const sign of [-1,1])a.block(sign*6.26,dir*5.21,1.04,.53,-6.706,-6.48,steel,.055,.046)
    }
    return a.done()
  }
  function stem(stabilizer=false){
    const a=batch()
    const dims=stabilizer?5.63:6.09
    a.loft([[rect(dims,dims,.303,0,0,1),-4.51],[rect(dims,dims,.303,0,0,1),-1.62],
      [rect(dims-.53,dims-.53,.15,0,0,1),-1.32]],[0x937343,cream,pale])
    function cross(arm,h){
      return [[h,arm],[arm,arm],[arm,h],[-arm,h],[-arm,arm],[-h,arm],
              [-h,-arm],[-arm,-arm],[-arm,-h],[arm,-h],[arm,-arm],[h,-arm]]
    }
    const edge=cross(.58,2)
    a.loft([[edge,-1.32],[edge,-1.22],[edge,2.55],[cross(.50,1.92),2.63]],
           [cream,pale,ivory,0xfffef4])
    return a.done()
  }
  function guide(){
    const a=batch()
    const base=rect(7.28,10.92,.34),slip=rect(6.87,7.95,.35)
    const hole=rect(5.89,5.89,.27)
    const mouth=rect(6.10,6.10,.37)
    const foot=rect(7.04,10.62,.38)
    a.lid(foot,-8.53,cavity,[],true)
    a.lid(hole,-8.53,cavity)
    a.loop(foot,-8.53,foot,-7.49,side,milk)
    a.loop(foot,-7.49,base,-7.49,milk)
    a.loop(base,-7.49,base,-6.78,warm,milk)
    a.loop(base,-6.78,slip,-3.12,warm,milk)
    a.lid(slip,-3.12,milk,[mouth])
    a.loop(hole,-3.31,mouth,-3.12,warm,white,true)
    a.loop(hole,-8.53,hole,-3.31,cavity,warm,true)
    return a.done()
  }
  function bar(span){
    // Extrude the bent rod as an X/Y path with a ten-sided circular section.
    const pts=[new T.Vector3(-span,-5.28,-6.97),new T.Vector3(-span,-7.37,-6.97),
      new T.Vector3(-span+.91,-8.31,-6.97),new T.Vector3(span-.91,-8.31,-6.97),
      new T.Vector3(span,-7.37,-6.97),new T.Vector3(span,-5.28,-6.97)]
    const curve=new T.CurvePath()
    for(let i=1;i<pts.length;i++)curve.add(new T.LineCurve3(pts[i-1],pts[i]))
    const geo=new T.TubeGeometry(curve,Math.ceil(span*2+9),.39,8,false)
    const c=color(0xe0d9cf)
    const rgb=Array.from({length:geo.attributes.position.count},()=>[c.r,c.g,c.b]).flat()
    geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
    return geo
  }

  // Plate outlines follow the actual deck windows. All switch cutouts remain
  // clear of the narrow F-row bridges, the display bay and the arrow separator.
  // Inset the same CAD windows by .19 mm. The strip shares PrintScreen's opening.
  const regions=board.regions.slice(0,7).map(([x,y,w,h],i)=>{
    if(i===5){x+=57.24;w-=57.24}
    return rect(w-.38,h-.38,[1.16,1.16,1.16,1.16,1.12,1.14,1.31][i],x+w/2,-y-h/2)
  })
  const X=i=>board.main[i][0], left=X(0)+.19, right=X(1)-.19,
        arrowR=X(3)-.19, arrowL=X(5)+.19, fn=X(7)-.19
  regions.push([[left+1.05,-29.85],[right-1.09,-29.85],[right,-30.94],[right,-106.06],
    [arrowR-1.12,-106.06],[arrowR,-107.18],[arrowR,-124.25],[arrowR-1.14,-125.39],
    [arrowL+.77,-125.39],[arrowL,-124.62],[arrowL,-106.80],[fn,-106.80],
    [fn,-124.62],[fn-.77,-125.39],[left+1.06,-125.39],[left,-124.33],[left,-30.91]].reverse())
  const holes=regions.map(()=>[])
  const body=housing(),inner=stem(),latch=clips(),sat=stem(true),sleeve=guide()
  const bars={}
  const mesh=(group,geometry,role,part,code,x=0,y=0,spin=0)=>{
    const obj=new T.Mesh(geometry,materials[role])
    obj.name=(code||'Mk2')+' / '+part
    obj.position.set(x,y,0);obj.rotation.z=spin
    obj.userData={role}
    if(code)obj.userData.key=code
    obj.castShadow=obj.receiveShadow=true
    group.add(obj)
    return obj
  }
  for(const k of layout.keys){
    const fixed=new T.Group(),moving=new T.Group()
    fixed.name=k.code+' / fixed';moving.name=k.code+' / slider'
    fixed.position.set(k.x,-k.y,0);moving.position.copy(fixed.position)
    root.add(fixed,moving)
    units[k.code]={fixed,moving}
    const panel=k.row===0?(k.x<40?0:k.x<125?1:k.x<205?2:k.x<290?3:k.x<334?4:5):k.x>334?6:7
    holes[panel].push(rect(14,14,.32,k.x,-k.y,1))
    mesh(fixed,body,'switch','shell',k.code)
    mesh(fixed,latch,'wire','clips',k.code)
    mesh(moving,inner,'stem','cross',k.code)
    if(k.u>=2||k.v===2){
      const spin=k.v===2?Math.PI*.5:0
      const span=k.u>5?50:11.94
      const L=span*Math.cos(spin),M=span*Math.sin(spin)
      for(const dir of [-1,1]){
        const x=dir*L,y=dir*M
        holes[panel].push(rect(spin?10.77:7.16,spin?7.16:10.77,.42,k.x+x,-k.y+y,1))
        mesh(fixed,sleeve,'switch','guide '+dir,k.code,x,y,spin)
        mesh(moving,sat,'stem','aux '+dir,k.code,x,y,spin)
      }
      mesh(fixed,bars[span]??=bar(span),'wire','stabilizer',k.code,0,0,spin)
    }
  }
  const a=batch()
  for(let i=0;i<regions.length;i++){
    const outline=regions[i],inside=holes[i]
    a.lid(outline,-7.49,0xdddce4,inside)
    a.lid(outline,-8.54,0xaba7ac,inside,true)
    a.loop(outline,-8.54,outline,-7.49,0x605b66,0xd6d5df)
    for(const hole of inside)a.loop(hole,-8.54,hole,-7.49,0x736e74,0xb1afb8,true)
  }
  const deck=mesh(root,a.done(),'plate','socket plate')
  return {root,units,deck}
}