// QK100 Mk2 / Strawberry Pink. Board coordinates x right, y rear, z up, mm.
// Nominal section fits from the project's Cherry CAD (cherry-profile.js and
// ancore/geometry.js). The external skin, fillet radii, double-shot legends
// and pigment colors are fitted to the manufacturer's 10.jpg and 12.jpg.
// Open undersides and molded socket webs follow the keycap detail in 28.jpg.
const pitch = 19.05, skirtZ = -1.1
const palette = {light:'#fff4ef', mid:'#f1cdd2', dark:'#904e55'}
const rows = [
  // Crown width, projected depth, rearward center, center height, front rise per mm
  [11.93, 14.46, 1.44, 9.30, 0],
  [11.93, 14.46, 1.44, 9.30, 0],
  [12.17, 14.47, 1.50, 7.05, .0550],
  [12.19, 14.54, 1.52, 6.21, .1040],
  [12.19, 14.32, 1.63, 6.91, .1964],
  [12.19, 14.32, 1.63, 6.91, .1964]
]
function section(k) {
  const u = Number(k.u), v = Number(k.v), space = u > 5
  let [width, depth, offset, z, rise] = rows[k.row]
  width += (u - 1) * pitch
  if (v === 2) {
    // Numpad + and Enter bridge two different pairs of rows.
    if (k.row === 2) [depth, offset, z, rise] = [33.45, 1.54, 6.81, .0088]
    else [depth, offset, z, rise] = [33.27, 1.67, 6.93, .0865]
  }
  if (space) [width, depth, offset, z, rise] = [111.99, 14.46, 1.53, 8.51, .155]
  const crown = (x, y) => {
    const localY = y - offset, t = localY / (depth * .5)
    // A long cylindrical key is shallower near the center. End tangents
    // on the convex spacebar follow the longitudinal roll instead.
    return z + skirtZ - localY * rise +
      (space ? -.87 * t*t : .64 * (2*x / width)**2)
  }
  return {width, depth, offset, space, crown, skirtW:18.1+(u-1)*pitch, skirtD:18.1+(v-1)*pitch}
}

// All ink is rasterized once from typed outlines and measured arrow paths.
// Each crown uses the corresponding island at its physical x,y in this atlas.
function print(c, key, profile) {
  const {width:w, depth:d} = profile, tag = key.code
  const label = key.legend.trim()
  if (!label) return
  c.save()
  c.translate(key.x - w / 2, key.y - profile.offset - d / 2)
  c.fillStyle = c.strokeStyle = key.ink||(key.tone === 'dark' ? '#fff1ee' : '#62373b')
  c.lineJoin = 'miter'
  c.textBaseline = 'alphabetic'
  c.font = 'normal 64px Arial, sans-serif'
  // A small increase in tracking keeps the enclosed lowercase counters
  // legible even on the narrow navigation column.
  if ('letterSpacing' in c) c.letterSpacing=label.length>1?'3.3px':'0px'
  const mid = d / 2
  function text(t, x, cy, height, maxWidth, stretch=1) {
    if (!t) return
    const m = c.measureText(t)
    const h = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent
    const width = m.actualBoundingBoxLeft + m.actualBoundingBoxRight
    if (!h || !width) return
    const sy = height / h, sx = Math.min(stretch*sy, maxWidth/width)
    c.save()
    c.translate(x, cy-height*.5)
    c.scale(sx,sy)
    c.fillText(t,m.actualBoundingBoxLeft,m.actualBoundingBoxAscent)
    // Stroke in the same pigment. Subtracting an outline from a bold
    // face leaves a broken antialias fringe on the bracket characters.
    c.lineWidth=tag.startsWith('Key')?2.17:height>3?1.32:1.60
    c.lineJoin='round'
    c.strokeText(t,m.actualBoundingBoxLeft,m.actualBoundingBoxAscent)
    c.restore()
  }
  function path(points, stroke=0) {
    c.beginPath()
    points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y))
    if (stroke) {c.lineWidth=stroke;c.stroke()}
    else {c.closePath();c.fill()}
  }
  function arrow(x,y,angle,length,tail='') {
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    const head = Math.min(length*.40,2.8), r = Math.min(length*.235,1.47)
    const edge = tail==='enter'?.245:Math.min(length*.063,.29)
    path([[0,0],[head,r],[head*.72,edge],[length,edge],[length,-edge],
          [head*.72,-edge],[head,-r]])
    if (tail==='enter') path([[length-edge,0],[length-edge,-1.95]],edge*2)
    if (tail==='stop') path([[0,-r],[0,r]],.40)
    c.restore()
  }
  if (tag.startsWith('Arrow')) {
    const angle = {ArrowUp:Math.PI/2, ArrowLeft:0, ArrowDown:-Math.PI/2, ArrowRight:Math.PI}[tag]
    arrow(4.8-2.85*Math.cos(angle), mid-2.85*Math.sin(angle),angle,5.7)
  } else if (tag==='Tab') {
    arrow(2.0,3.15,0,5.8,'stop')
    text('Tab',1.85,mid,2.3,7.9,1.12)
    arrow(7.8,d-3.15,Math.PI,5.8,'stop')
  } else if (tag.startsWith('Shift')) {
    path([[1.95,mid],[4.7,mid-2.7],[7.45,mid],[6.1,mid],[6.1,mid+2.6],
          [3.3,mid+2.6],[3.3,mid],[1.95,mid],[2.5,mid-.54]],.43)
    text('Shift',9.0,mid,2.26,13,1.12)
  } else if (tag==='Backspace') {
    arrow(2.0,mid,0,3.22)
    text('Backspace',5.86,mid,2.88,w-8.5,1.11)
  } else if (tag==='Enter') {
    arrow(2.05,mid+.68,0,7.35,'enter')
    text('Enter',10.55,mid,2.49,w-12,1.095)
  } else if (tag==='NumpadEnter') {
    text('Enter',1.7,mid-1.95,2.45,w-2.9)
    arrow(1.8,mid+3.0,0,7.8,'enter')
  } else if (/^Key[A-Z]$/.test(tag)) {
    text(label,1.87,4.64,label==='Q'?4.82:4.23,w-3,.948)
  } else if (/^Numpad[0-9]$/.test(tag)) {
    text(label,1.85,4.73,4.01,6.0,1.13)
  } else if (label.includes('\n')) {
    label.split('\n').forEach((t,i) => {
      const cy = i ? d-3.60 : 4.22
      const h = {'~':1.57,'_':.51,'-':.52,'=':1.76,'+':2.82,',':1.52,'.':.92,
                 '"':1.32,"'":1.36,';':2.7,':':2.35,'*':2.85,'<':2.85,'>':2.85,'\x60':1.37}[t] ?? 3.67
      if(t==='_'||t==='-') c.fillRect(1.85,cy-.22,t==='_'?3.85:2.1,.44)
      else if(t==='^') path([[1.85,cy+1.3],[3.35,cy-1.35],[4.85,cy+1.3]],.50)
      else if(t==='.' || t===','){
        c.beginPath();c.arc(2.29,cy,.46,0,2*Math.PI);c.fill()
        if (t===',')path([[2.70,cy],[2.61,cy+.60],[2.04,cy+1.07],[1.91,cy+.88],[2.23,cy+.37]])
      }
      else if(t===String.fromCharCode(39)||t==='"'){
        c.fillRect(1.91,cy-.68,.46,1.36)
        if(t==='"')c.fillRect(3.01,cy-.68,.46,1.36)
      }
      else if(t==='*'){
        for(let i=0;i<3;i++){
          const dx=1.52*Math.cos(i*Math.PI/3),dy=1.52*Math.sin(i*Math.PI/3)
          path([[3.5-dx,cy-dy],[3.5+dx,cy+dy]],.38)
        }
      }
      else if(key.row===1&&/^Digit/.test(tag))text(t,2.02,cy+(i?.38:.83),h*(i?.82:.87),6.2,1.08)
      else text(t,1.85,cy,h,6.2,1.09)
    })
  } else if (/^Numpad/.test(tag) && !/NumLock/.test(tag)) {
    const sym = {NumpadDivide:'÷',NumpadMultiply:'×',NumpadSubtract:'−',NumpadAdd:'+',NumpadDecimal:'.'}[tag]||label
    if (sym==='.'){
      c.beginPath(); c.arc(2.4,mid,.49,0,Math.PI*2); c.fill()
    }
    else if (sym==='×') {
      path([[2.05,mid-1.72],[5.5,mid+1.72]],.5)
      path([[2.05,mid+1.72],[5.5,mid-1.72]],.5)
    } else {
      c.fillRect(2.05,mid-.25,sym==='+'?5.45:4.3,.50)
      if(sym==='+') c.fillRect(4.52,mid-2.73,.50,5.45)
      if(sym==='÷') for(const side of [-1,1]) {
        c.beginPath(); c.arc(4.20,mid+side*1.55,.39,0,Math.PI*2); c.fill()
      }
    }
  } else {
    const h = /^(Esc|Alt|Fn|F\d+|Num)$/.test(label) ? 2.63 :
              /^(PgUp|PgDn|Caps Lock|Super)$/.test(label) ? 2.89 : 2.43
    if(/^F\d+$/.test(label)) text(label,2,mid,h*.935,w-3.46,.962)
    else text(label,tag==='Escape'?2.14:1.82,mid,h,w-3.46,1.10)
  }
  c.restore()
}

// Build a cylindrical crown as a curved rectangular grid. Its boundary is
// shared by the shoulder, so the narrow radius continues around all corners.
function skin(T, key, s, canvasW, canvasH) {
  const pos=[], uv=[], normals=[], colors=[], idx=[]
  const V=T.Vector3
  const {width:w,depth:d,offset:oy,crown,space}=s
  const nx=space?32:28, ny=space?18:key.v===2?10:6, arc=6
  const rim=1.25
  const baseX=s.skirtW/2, baseY=s.skirtD/2
  function point(p,n,shade,u,v) {
    pos.push(p.x,p.y,p.z)
    normals.push(n.x,n.y,n.z)
    uv.push((key.x+u)/canvasW,1-(key.y-v)/canvasH)
    // Mild rose interreflection in the inter-key wells. A crown receives
    // solid pigment, while the lower skirts darken toward the switch.
    const bounce=1-shade
    if(key.cap){
      const cool=key.cap.endsWith('ff')||key.bounce==='blue'
      colors.push(shade*(1-(cool?.5:.03)*bounce),shade*(1-(cool?.08:.03)*bounce),shade*(1+(cool?.64:0)*bounce))
    }else colors.push(shade*(1+.49*bounce),shade*(1-.40*bounce),shade*(1-.30*bounce))
    return pos.length/3-1
  }
  function quad(a,b,c,d) {idx.push(a,b,c,a,c,d)}
  function xy(i,j,hx,hy,r,offset) {
    const edge = Math.min(i,nx-i)
    let x,y
    if (edge<=arc) {
      const t=Math.PI/2*edge/arc
      x=(i===edge?-1:1)*(hx-r+r*Math.cos(t))
      y=hy-r+r*Math.sin(t)
    } else {x=(i-nx/2)*2*(hx-r)/(nx-2*arc); y=hy}
    return new V(x,offset+(2*j/ny-1)*y,0)
  }
  for (let j=0;j<=ny;j++) for (let i=0;i<=nx;i++) {
    const p=xy(i,j,w/2,d/2,rim,oy)
    p.z=crown(p.x,p.y)
    const n=new V(crown(p.x-.01,p.y)-crown(p.x+.01,p.y),
                  crown(p.x,p.y-.01)-crown(p.x,p.y+.01),.02).normalize()
    const at=point(p,n,1,p.x,p.y)
    if(i && j) quad(at-nx-2,at-nx-1,at,at-1)
  }
  const loop=[]
  for (let i=0;i<nx;i++) loop.push([i,0])
  for (let j=0;j<ny;j++) loop.push([nx,j])
  for (let i=nx;i>0;i--) loop.push([i,ny])
  for (let j=ny;j>0;j--) loop.push([0,j])
  const n=loop.length
  const top=loop.map(([i,j])=>j*(nx+1)+i)
  const plan=(w,d,r,offset,z)=>loop.map(([i,j])=>{
    let q=xy(i,j,w,d,r,offset)
    q.z=z(q.x,q.y)
    return q
  })
  const shoulder=plan(w/2,d/2,rim,oy,crown)
  // The rear wall is nearly upright, so the rolling transition to the
  // upper face grows less toward the rear than toward the front.
  const roll=(dr,dz)=>plan(w/2+dr,d/2+dr,rim+dr,oy-dr*.48,(x,y)=>
    crown(x*w/(w+2*dr),oy+(y-oy+dr*.48)*d/(d+2*dr))-dz)
  const skirt=(shrink,dz)=>plan(baseX-shrink,baseY-shrink,.41-shrink,0,()=>skirtZ+dz)
  const lower=skirt(0,.115), upper=roll(.209,.221)
  const rings=[skirt(.105,0),skirt(.03,.033),lower,
    ...[.18,.52,.88].map(t=>lower.map((p,i)=>p.clone().lerp(upper[i],t))),
    upper,roll(.185,.114),roll(.130,.048),roll(.071,.010),shoulder]
  const shade=[.1,.115,.125,.21,.57,.83,.90,.956,.99,.999,1]
  let last=[]
  for(let l=0;l<rings.length;l++) {
    const ring=rings[l]
    const ids=l===rings.length-1?top:ring.map((p,i)=>{
      const tangent = ring[(i+1)%n].clone().sub(p).normalize()
        .add(p.clone().sub(ring[(i+n-1)%n]).normalize())
      const vertical= rings[l+1][i].clone().sub(p).normalize()
      if (l) vertical.add(p.clone().sub(rings[l-1][i]).normalize())
      const normal=l ? tangent.cross(vertical).normalize() : new V(0,0,-1)
      // Add a soft contact fade to shoulders facing the neighbouring rows.
      const flank = normal.x>0 ? normal.x*normal.x : 0
      const shadow = 1 - flank*.23
      // Clamp to blank paint at the edge to keep text off the key walls.
      return point(p,normal,shade[l]*shadow,shoulder[i].x,shoulder[i].y)
    })
    if (l) for (let i=0;i<n;i++) {
      const next=(i+1)%n
      quad(last[i],last[next],ids[next],ids[i])
    }
    last=ids
  }

  // Open skirt and blind MX sockets. All dimensions are in the moving
  // cap frame. The housing rises to z=1.18 relative to a depressed cap.
  const webZ=1.48, X=w/2-.83, Y=key.v===2?-14.92:oy-d/2+.84, B=oy+d/2-1.05
  const roofZ=Math.min(6.8,crown(0,B)-1.04)
  const down=new V(0,0,-1)
  const inside=(p,normal,tone)=>point(p,normal,tone,0,baseY-.27)
  function between(a,b,tone,outer=false) {
    for(let i=0;i<a.length;i++) {
      const j=(i+1)%a.length
      const face=outer?[a[i],a[j],b[j],b[i]]:[a[i],b[i],b[j],a[j]]
      const normal=face[1].clone().sub(face[0]).cross(face[2].clone().sub(face[0])).normalize()
      quad(...face.map(p=>inside(p,normal,tone)))
    }
  }
  function underside(contour,holes,tone) {
    const faces=T.ShapeUtils.triangulateShape(contour,holes)
    const ids=contour.concat(...holes).map(p=>inside(p,down,tone))
    for(const [a,b,c] of faces) idx.push(ids[a],ids[c],ids[b])
  }
  const lip=plan(baseX-.97,baseY-.97,.58,0,()=>skirtZ)
  const bevel=plan(baseX-1.06,baseY-1.06,.54,0,()=>skirtZ+.09)
  const throat=plan(baseX-2.68,baseY-2.07,.66,.65,()=>1.36)
  const roof=plan(X,(B-Y)/2,.80,(B+Y)/2,()=>roofZ)
  between(rings[0],lip,.74)
  between(lip,bevel,.63)
  between(bevel,throat,.48)
  between(throat,roof,.39)

  // Four straight webs meet each socket tangentially. The connecting
  // web of a long key is continuous, with no overlapping cylinder caps.
  const axis=key.v===2?1:0, span=space?50:11.94
  const count=key.u>=2||key.v===2?3:1
  const radius=2.53, halfWeb=.28, angle=Math.asin(halfWeb/radius)
  const directions=[[1,0],[0,1],[-1,0],[0,-1]]
  const elevate=(ring,z)=>ring.map(p=>new V(p.x,p.y,z))
  const cross=[[.64,-2.07],[.64,-.64],[2.07,-.64],[2.07,.64],[.64,.64],[.64,2.07],
               [-.64,2.07],[-.64,.64],[-2.07,.64],[-2.07,-.64],[-.64,-.64],[-.64,-2.07]]
  function socket(k) {
    const t=(k-(count-1)/2)*span, x=axis?0:t, y=axis?t:0
    const circle=[], outline=[]
    const reach=[X-x,B-y,X+x,y-Y]
    for(let i=0;i<4;i++){
      const [dx,dy]=directions[i]
      const edge=(r,h)=>new V(x+dx*r-dy*h,y+dy*r+dx*h,webZ)
      const tangent=Math.sqrt(radius**2-halfWeb**2)
      const a=edge(tangent,-halfWeb),b=edge(tangent,halfWeb)
      circle.push(a,b)
      outline.push(a)
      if(i===axis && k+1<count) {
        outline.push(...socket(k+1))
        underside([a,edge(span-tangent,-halfWeb),edge(span-tangent,halfWeb),b],[],.68)
      } else if(i!==axis+2 || k===0) {
        const length=reach[i]-.12
        const c=edge(length,-halfWeb), e=edge(length,halfWeb)
        outline.push(c,e)
        underside([a,c,e,b],[],.68)
      }
      outline.push(b)
      for(let j=1;j<8;j++) {
        const phi=angle+(Math.PI/2-2*angle)*j/8
        const p=edge(radius*Math.cos(phi),radius*Math.sin(phi))
        circle.push(p)
        outline.push(p)
      }
    }
    const rim=elevate(circle,-1.10)
    const tip=circle.map(p=>new V(x+(p.x-x)*.97,y+(p.y-y)*.97,-1.19))
    const bore=cross.map(([u,v])=>new V(x+u,y+v,-1.19))
    const stop=elevate(bore,2.87)
    between(rim,circle,.59,true)
    between(tip,rim,.80,true)
    underside(tip,[bore],.74)
    between(bore,stop,.36)
    underside(stop,[],.23)
    if(k===0)return outline
    // Begin at the tangent facing the previous socket so that the
    // parent can insert this entire outline into its outward web.
    const start=outline.findIndex(p=>p===circle[9*(axis+2)+1])
    return outline.slice(start).concat(outline.slice(0,start))
  }
  const network=socket(0), roots=elevate(network,roofZ)
  between(network,roots,.52,true)
  underside(roof,[roots],.35)

  // Locating ribs are raised parts of the same molded surface.
  if (key.code==='KeyF'||key.code==='KeyJ') {
    const y=oy-d/2+1.65
    let lastRing
    for (const [radius,h,tilt] of [[.32,-.03,.01],[.27,.21,.40],[.18,.30,.99]]) {
      const ring=[]
      for(let i=0;i<18;i++) {
        const side=i<9?1:-1,t=Math.PI*((i%9)/8-.5)
        const vx=Math.cos(t)*side, vy=Math.sin(t)*side
        const xx=1.68*side+vx*radius, yy=y+vy*radius
        const normal=new V(vx*(1-tilt),vy*(1-tilt),tilt).normalize()
        ring.push(point(new V(xx,yy,crown(xx,yy)+h),normal,tilt>.7?1:.82,xx,yy))
      }
      if(lastRing)for(let i=0;i<18;i++) quad(lastRing[i],lastRing[(i+1)%18],ring[(i+1)%18],ring[i])
      else {
        const base=ring.map(i=>inside(new V().fromArray(pos,3*i),down,.30))
        const center=inside(new V(0,y,crown(0,y)-.04),down,.30)
        for(let i=0;i<18;i++)idx.push(center,base[(i+1)%18],base[i])
      }
      lastRing=ring
    }
    const center=point(new V(0,y,crown(0,y)+.30),new V(0,0,1),1,0,y)
    for(let i=0;i<18;i++) idx.push(center,lastRing[i],lastRing[(i+1)%18])
  }
  const geometry=new T.BufferGeometry()
  geometry.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  geometry.setAttribute('normal',new T.Float32BufferAttribute(normals,3))
  geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  geometry.setIndex(idx)
  geometry.computeBoundingBox()
  geometry.computeBoundingSphere()
  return geometry
}

export function keyset(THREE, layout) {
  const keys=layout.keys, group=new THREE.Group()
  group.name='QK100 Mk2 Strawberry Pink · Cherry profile'
  const canvas=document.createElement('canvas')
  const width=420,height=136
  canvas.width=5120
  canvas.height=Math.ceil(height*canvas.width/width)
  const c=canvas.getContext('2d',{alpha:false})
  c.scale(canvas.width/width,canvas.height/height)
  c.fillStyle=palette.light
  c.fillRect(0,0,width,height)
  const texture=new THREE.CanvasTexture(canvas)
  texture.name='Strawberry Pink | ABS legends'
  texture.colorSpace=THREE.SRGBColorSpace
  texture.anisotropy=4
  const material=new THREE.MeshStandardMaterial({
    map:texture,metalness:0,roughness:.455,vertexColors:true
  })
  material.name='QK100 Mk2 · double-shot ABS'
  // Directional softbox reflected by the cylindrical mold. Use local
  // millimeters for a stable matte stipple, fading it before subpixel aliasing.
  material.onBeforeCompile = shader => {
    shader.vertexShader='attribute vec3 profile; varying vec3 profileV; varying vec3 capPos;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>', '#include <begin_vertex>\n capPos=position;profileV=profile;')
    shader.fragmentShader='varying vec3 profileV; varying vec3 capPos;\n'+shader.fragmentShader.replace(
      '#include <opaque_fragment>', `
      vec3 nWorld = inverseTransformDirection(normal,viewMatrix);
      vec3 rWorld = inverseTransformDirection(reflect(-geometryViewDir,normal),viewMatrix);
      float topWeight = smoothstep(0.40,0.8,nWorld.z);
      float band = smoothstep(0.02,0.68,-rWorld.x + 0.50*rWorld.z);
      float shade = 1.0-topWeight*(0.122-0.15*band);
      shade *= mix(.91,1.,topWeight);
      float rimLight = pow(max(dot(rWorld,normalize(vec3(-.83,.19,.52))),0.0),14.0);
      vec3 p=fract(floor(capPos*13.0)*vec3(.1031,.1030,.0973));
      p+=dot(p,p.yxz+33.33);
      float fleck = (fract((p.x+p.y)*p.z)-0.50)*(1.0-smoothstep(.07,.34,length(fwidth(capPos))));
      outgoingLight=outgoingLight*(shade+fleck*.16)+(.024*band*band*topWeight+.08*rimLight)*vec3(1.0,.93,.88);
      float front=smoothstep(.61,.965,-nWorld.y);
      float right=smoothstep(.61,.965,nWorld.x);
      float pigment=profileV.x, lip=max(0.,profileV.y), highRow=max(0.,-profileV.y);
      float card = smoothstep(-.99,.98,capPos.x/profileV.z+(rWorld.x+.41)*.47);
      vec3 tone = mix(vec3(.62,.59,.605),vec3(1.032,.985,.991),card);
      tone += pigment*vec3(.092,.199,.174);
      tone -= highRow*pow(pigment,3.)*vec3(.112,.14,.141);
      outgoingLight=mix(outgoingLight,outgoingLight*tone+vec3(.115,.122,.121)*card*pigment*pigment,topWeight);
      outgoingLight*=vec3(1.)+front*(vec3(.164,.219,.116)+lip*vec3(1.02,1.71,1.54)+highRow*vec3(.399,.48,.427));
      outgoingLight+=front*lip*vec3(.01,.044,.044);
      outgoingLight*=vec3(1.)-right*(vec3(.085,.121,.19)+pigment*vec3(.132,.465,.438)+highRow*pigment*vec3(.275,.17,.146));
      outgoingLight*=mix(.665,1.,smoothstep(-1.34,1.93,capPos.z))+.085*lip*front*(1.-smoothstep(-1.,.7,capPos.z));
      outgoingLight=min(outgoingLight,vec3(.84))+vec3(.16)*(1.-exp(-max(outgoingLight-vec3(.84),vec3(0.))/.17));
      #include <opaque_fragment>`)
  }
  for(const key of keys) {
    const sectionFit=section(key)
    c.fillStyle=key.cap||palette[key.tone]
    const w=pitch*key.u,h=pitch*key.v
    c.fillRect(key.x-w/2,key.y-h/2,w,h)
    print(c,key,sectionFit)
    const cap=new THREE.Mesh(skin(THREE,key,sectionFit,width,height),material)
    const vert=cap.geometry.attributes.position.count, attrs=new Float32Array(vert*3)
    for(let i=0;i<vert;i++)attrs.set([({light:0,mid:.43,dark:1})[key.tone],key.row===0?-1:Number(key.y>111||key.code==='NumpadEnter'),sectionFit.width/2],3*i)
    cap.geometry.setAttribute('profile',new THREE.BufferAttribute(attrs,3))
    cap.castShadow=true
    cap.receiveShadow=true
    cap.name=key.code+' shell'
    const part=new THREE.Group()
    part.name=key.code
    part.userData={...key}
    part.position.set(key.x,-key.y,0)
    part.add(cap)
    group.add(part)
  }
  return group
}
