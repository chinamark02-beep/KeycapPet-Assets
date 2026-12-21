// QK100 Mk2 / Strawberry Pink. Board coordinates x right, y rear, z up, mm.
// Nominal section fits from the project's Cherry CAD (cherry-profile.js and
// ancore/geometry.js). The external skin, fillet radii, double-shot legends
// and pigment colors are fitted to the manufacturer's 10.jpg and 12.jpg.
// Inner mounts and switch hardware are outside this exterior study.
const pitch = 19.05, skirtZ = -1.1
const palette = {light:'#f9e7e4', mid:'#efcbce', dark:'#a96770'}
const rows = [
  // Crown width, projected depth, rearward center, center height, front rise per mm
  [12.06, 14.43, 1.43, 9.30, 0],
  [12.06, 14.43, 1.43, 9.30, 0],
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
      (space ? -.87 * t*t : .51 * (2*x / width)**2)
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
  c.fillStyle = c.strokeStyle = key.tone === 'dark' ? '#fff0e6' : '#663f42'
  c.lineJoin = 'miter'
  c.textBaseline = 'alphabetic'
  c.font = 'bold 48px Arial, sans-serif'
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
    // The molded type is between Arial regular and bold. Inset the
    // vector outlines, including enclosed counters, before rasterization.
    c.strokeStyle=palette[key.tone]
    c.lineWidth=height>3.0?1.48:.72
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
    arrow(2.0,mid,0,3.55)
    text('Backspace',6.25,mid,2.83,w-8.5,1.12)
  } else if (tag==='Enter') {
    arrow(2.05,mid+.68,0,7.35,'enter')
    text('Enter',10.55,mid,2.42,w-12,1.08)
  } else if (tag==='NumpadEnter') {
    text('Enter',1.7,mid-1.95,2.45,w-2.9)
    arrow(1.8,mid+3.0,0,7.8,'enter')
  } else if (/^Key[A-Z]$/.test(tag)) {
    text(label,1.87,4.64,label==='Q'?4.95:4.35,w-3)
  } else if (/^Numpad[0-9]$/.test(tag)) {
    text(label,1.85,4.64,3.94,6.0,1.13)
  } else if (label.includes('\n')) {
    label.split('\n').forEach((t,i) => {
      const cy = i ? d-3.60 : 4.22
      const h = {'~':1.57,'_':.51,'-':.52,'=':1.76,'+':2.82,',':1.52,'.':.92,
                 '"':1.32,"'":1.36,';':2.7,':':2.35,'*':2.85,'<':2.85,'>':2.85,'\x60':1.37}[t] ?? 3.56
      if(t==='_'||t==='-') c.fillRect(1.85,cy-.22,t==='_'?3.85:2.1,.44)
      else if(t==='^') path([[1.85,cy+1.3],[3.35,cy-1.35],[4.85,cy+1.3]],.50)
      else text(t,1.85,cy,h,6.2,1.09)
    })
  } else if (/^Numpad/.test(tag) && !/NumLock/.test(tag)) {
    const sym = {NumpadDivide:'÷',NumpadMultiply:'×',NumpadSubtract:'−',NumpadAdd:'+',NumpadDecimal:'.'}[tag]||label
    if (sym==='.') text('.',1.95,mid,.98,1.35)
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
    const h = /^(Esc|Alt|Fn|F\d+|Num)$/.test(label) ? 2.58 :
              /^(PgUp|PgDn|Caps Lock|Super)$/.test(label) ? 2.78 : 2.36
    text(label,tag==='Escape'?2.14:1.82,mid,h,w-3.46,1.10)
  }
  c.restore()
}

// Build a cylindrical crown as a curved rectangular grid. Its boundary is
// shared by the shoulder, so the narrow radius continues around all corners.
function skin(T, key, s, canvasW, canvasH) {
  const pos=[], uv=[], normals=[], colors=[], idx=[]
  const V=T.Vector3
  const {width:w,depth:d,offset:oy,crown,space}=s
  const nx=space?32:22, ny=space?16:key.v===2?8:4, arc=5
  const rim=1.34
  const baseX=s.skirtW/2, baseY=s.skirtD/2
  function point(p,n,shade,u,v) {
    pos.push(p.x,p.y,p.z)
    normals.push(n.x,n.y,n.z)
    uv.push((key.x+u)/canvasW,1-(key.y-v)/canvasH)
    // Mild rose interreflection in the inter-key wells. A crown receives
    // solid pigment, while the lower skirts darken toward the switch.
    const bounce=1-shade
    colors.push(shade*(1+.26*bounce),shade*(1-.31*bounce),shade*(1-.25*bounce))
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
  const skirt=(shrink,dz)=>plan(baseX-shrink,baseY-shrink,.79-shrink,0,()=>skirtZ+dz)
  const lower=skirt(0,.135), upper=roll(.29,.295)
  const rings=[skirt(.15,0),skirt(.042,.046),lower,
    lower.map((p,i)=>p.clone().lerp(upper[i],.41)),
    upper,roll(.215,.104),roll(.119,.025),shoulder]
  const shade=[.17,.20,.24,.57,.83,.956,.993,1]
  let last=[]
  for(let l=0;l<rings.length;l++) {
    const ring=rings[l]
    const ids=l===rings.length-1?top:ring.map((p,i)=>{
      const tangent = ring[(i+1)%n].clone().sub(p).normalize()
        .add(p.clone().sub(ring[(i+n-1)%n]).normalize())
      const vertical= rings[l+1][i].clone().sub(p).normalize()
      if (l) vertical.add(p.clone().sub(rings[l-1][i]).normalize())
      const normal=l ? tangent.cross(vertical).normalize() : new V(0,0,-1)
      // Clamp to blank paint at the edge to keep text off the key walls.
      return point(p,normal,shade[l],shoulder[i].x,shoulder[i].y)
    })
    if (l) for (let i=0;i<n;i++) {
      const next=(i+1)%n
      quad(last[i],last[next],ids[next],ids[i])
    }
    else {
      const center=point(new V(0,0,skirtZ),new V(0,0,-1),.4,0,oy+d/2)
      for (let i=0;i<n;i++) idx.push(center,ids[(i+1)%n],ids[i])
    }
    last=ids
  }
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
  canvas.width=4096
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
    map:texture,metalness:0,roughness:.54,vertexColors:true
  })
  material.name='QK100 Mk2 · double-shot ABS'
  for(const key of keys) {
    const sectionFit=section(key)
    c.fillStyle=palette[key.tone]
    const w=pitch*key.u,h=pitch*key.v
    c.fillRect(key.x-w/2,key.y-h/2,w,h)
    print(c,key,sectionFit)
    const cap=new THREE.Mesh(skin(THREE,key,sectionFit,width,height),material)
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
