import {options} from '../edition3/options.js'
import {studio,surfaces} from '../perspective/studio.js'
import colors from '../perspective/colors.json'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
const {files,bindings,id,name}=__FITTINGS__
const tint='pink', finish='草莓粉'
document.querySelector('#tray').textContent='Cherry 高度　·　哑光 PBT　·　日文假名　·　100 键'
const mode=(label,title,body)=>[label,title,body,0,0,0,0,0,0]
options.modes={
 typing:mode('打字',name+' · '+finish+' QK100 Mk2','俯角 56°。拖动旋转，滚轮放大，双击恢复。'),
 top:mode('俯视',name+' · 正交俯视','对照字样、数字区和功能键的配色。'),
 front:mode('前斜',name+' · 右前方','查看键帽弧面、前壁和铝壳高光。'),
 left:mode('左前斜',name+' · 左前方','从左前方俯视键区，查看键面和前沿。'),
 rear:mode('后斜',finish+' · 后下方','查看后沿、底壳配重和脚垫。')
}
// The studio already samples the nearby plate by height. Add the broad
// aperture falloff down the skirt inside the well; leave all crown inks intact.
function fitSurfaces(meshes){
 surfaces(meshes)
 const done=new Set()
 for(const mesh of meshes){
  const m=mesh.material
  if(mesh.userData.role!=='key'||done.has(m))continue
  const barePbt=m.name.startsWith('pbt-dye-sub/')
  if(!m.isMeshPhysicalMaterial&&!barePbt)continue
  done.add(m)
  m.userData.sharedCapAO=barePbt?'pbt-dye-sub-v1':'hardcourt-v2'
  const before=m.onBeforeCompile.bind(m)
  m.onBeforeCompile=s=>{
   before(s)
   s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
    float wall=1.-smoothstep(.37,.85,inverseTransformDirection(normal,viewMatrix).z);
    float aperture=smoothstep(-1.44,4.45,finishPos.z);
    // Warm interreflection between PBT walls. Preserve the dark lower opening,
    // the softbox position, and the existing highlight shoulder on the crowns.
    float chroma=smoothstep(.26,.48,diffuseColor.r-diffuseColor.g);
    float lift=1.-smoothstep(.52,.91,max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b)));
    outgoingLight*=mix(vec3(1.),vec3(1.168,1.203,1.246),lift);
    outgoingLight+=diffuseColor.rgb*wall*smoothstep(-1.32,4.45,finishPos.z)*
       mix(vec3(.208,.149,.092),vec3(.117,.064,.075),chroma);
    outgoingLight*=mix(vec3(1.),mix(vec3(.435,.39,.34),vec3(1.09,1.075,1.055),aperture),wall);
    #include <opaque_fragment>`)
  }
 }
}
Object.assign(options,{studio,surfaces:fitSurfaces,tint,palette:colors[tint]})
const tag=document.querySelector('.tag')
tag.textContent='草莓粉　×　'+name
document.title=finish+' QK100 Mk2 × '+name+' | KeycapPet'
async function mount(){
 {
  const gltf=await new GLTFLoader().parseAsync(Uint8Array.from(atob(files[id]),c=>c.charCodeAt(0)).buffer,'')
  const source=new Map(),geometry=new Map()
  gltf.scene.traverse(o=>{if(o.isMesh)source.set(o.userData.id,o)})
  const fit=bindings[id]
  options.keyset=(T,layout)=>{
   const result=new T.Group()
   if(source.size!==100)throw Error('装机缺键')
   for(const k of layout.keys){
    const selected=fit[k.code],row=[4,4,3,2,1,1][k.row]
    const cap=source.get(k.code),d=cap?.userData
    if(!cap||d.w!==k.u||d.h!==k.v||d.row!==row||d.sourceId!==selected.art||d.mouldSource!==selected.shape)throw Error('规格不匹配 '+k.code)
    if(Math.abs(1000*cap.position.x-k.x)>.001||Math.abs(1000*cap.position.z-k.y)>.001)throw Error('中心偏移 '+k.code)
    const raw=cap.geometry
    if(!geometry.has(raw))geometry.set(raw,raw.clone().scale(1000,1000,1000).rotateX(Math.PI/2).translate(0,0,-1.1))
    const material=cap.material
    if(material.map)material.map.anisotropy=8
    const mesh=new T.Mesh(geometry.get(raw),material)
    mesh.castShadow=mesh.receiveShadow=true
    mesh.name=k.code+' shell'
    const part=new T.Group()
    part.name=k.code
    part.userData={...k,sourceKit:selected.kit,printId:d.sourceId,printRow:d.sourceRow,profile:d.geometry,fitRow:row}
    part.position.set(k.x,-k.y,0)
    part.add(mesh)
    result.add(part)
   }
   return result
  }
 }
 await import('../edition3/view.js')
 // Add a soft table contact term to the existing direct shadow, in world millimetres.
 const floor=window.study.scene.children.find(o=>o.material?.isShadowMaterial)
 if(floor){
  floor.material.onBeforeCompile=s=>{
   s.vertexShader='varying vec2 deskPos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ndeskPos=position.xy;')
   s.fragmentShader='varying vec2 deskPos;\n'+s.fragmentShader.replace('#include <tonemapping_fragment>',`
    vec2 q=abs(deskPos-vec2(2.,-1.5))-vec2(196.,54.);
    float d=length(max(q,vec2(0.)))+min(max(q.x,q.y),0.)-8.;
    gl_FragColor.a=gl_FragColor.a*.36+.23*exp(-.105*max(0.,d))+.12*exp(-.045*max(0.,d));
    gl_FragColor.rgb=vec3(.012,.025,.055);
    #include <tonemapping_fragment>`)
  }
  floor.material.needsUpdate=true
  window.study.resize()
 }
 window.yak={id,tint,palette:'#f8ebec'}
}
mount().catch(err=>{document.querySelector('#caption').textContent=String(err);console.error(err)})
