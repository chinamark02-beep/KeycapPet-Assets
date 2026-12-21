import {options} from '../edition3/options.js'
import {studio,surfaces} from '../perspective/studio.js'
import colors from '../perspective/colors.json'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import swaps from '../../../../keycaps/TUT-Hardcourt/presentation.json'

const {variants,tint,defaultId,files,bindings} = __FITTINGS__
const finish=tint==='silver'?'亮银':'海蓝'
const aliases={
 base:{Fn:'Fn1'},rally:{Fn:'Fn1',...swaps.mounted},
 section6:{End:'End4',Delete:'Delete4',PageUp:'PgUp3',PageDown:'PgDn2',Fn:'Kana'},
 designer:{End:'EndNum',Delete:'DeleteR4',PageUp:'PgUpR3',PageDown:'PgDnR2',Fn:'Fn1u'},
 admin:{End:'END4',Delete:'Delete4',PageUp:'Pgup3',PageDown:'Pgdn2',MetaRight:'ContextMenu',Fn:'Onefn'}
}
const slug=location.hash.slice(1), id=Object.hasOwn(variants,slug)?slug:defaultId
const name=variants[id]
const mode=(label,title,body)=>[label,title,body,0,0,0,0,0,0]
options.modes={
 typing:mode('打字',name+' · '+finish+' QK100 Mk2','俯角 56°。拖动旋转，滚轮放大，双击恢复。'),
 top:mode('俯视',name+' · 正交俯视','对照字样、数字区和功能键的配色。'),
 front:mode('前斜',name+' · 右前方','查看键帽弧面、前壁和铝壳高光。'),
 left:mode('左斜',name+' · 左前方','从左前方俯视键区，查看键面和前沿。'),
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
    float aperture=smoothstep(-1.12,5.8,finishPos.z);
    outgoingLight*=mix(vec3(1.),mix(vec3(.32,.36,.42),vec3(1.07,1.10,1.13),aperture),wall);
    #include <opaque_fragment>`)
  }
 }
}
Object.assign(options,{studio,surfaces:fitSurfaces,tint,palette:colors[tint]})
const tag=document.querySelector('.tag')
tag.textContent=''
for(const [key,label] of Object.entries(variants)){
 const btn=document.createElement('button')
 btn.textContent=label;btn.setAttribute('aria-pressed',String(key===id))
 btn.onclick=()=>{if(key!==id){sessionStorage.setItem('hc-pose',window.study?.state.pose||'typing');location.hash=key;location.reload()}}
 tag.append(btn)
}
document.title=finish+' QK100 Mk2 × '+name+' | KeycapPet'
async function mount(){
 if(id!=='stock'){
  const gltf=await new GLTFLoader().parseAsync(Uint8Array.from(atob(files[id==='rally'?'base':id]),c=>c.charCodeAt(0)).buffer,'')
  const source=new Map(),geometry=new Map()
  gltf.scene.traverse(o=>{if(o.isMesh)source.set(o.userData.id,o)})
  const fit=tint==='blue'?{End:'F1',Delete:'F1',PageUp:'KeyQ',PageDown:'KeyA'}:{}
  options.keyset=(T,layout)=>{
   const result=new T.Group()
   for(const k of layout.keys){
    const selected=bindings?.[id]?.[k.code]
    if(bindings&&!selected)throw Error('未配置 '+id+' '+k.code)
    const art=source.get(selected?.art||aliases[id]?.[k.code]||k.code)
    const shape=selected?source.get(selected.shape):(fit[k.code]?source.get(fit[k.code]):art)
    const row=[4,4,3,2,1,1][k.row]
    if(!art||!shape||art?.userData.w!==k.u||art?.userData.h!==k.v||shape.userData.w!==k.u||shape.userData.h!==k.v||shape.userData.row!==row)throw Error('规格不匹配 '+k.code)
    const raw=shape.geometry
    if(!geometry.has(raw))geometry.set(raw,raw.clone().scale(1000,1000,1000).rotateX(Math.PI/2).translate(0,0,-1.1))
    const material=art.material
    if(material.map)material.map.anisotropy=8
    const mesh=new T.Mesh(geometry.get(raw),material)
    mesh.castShadow=mesh.receiveShadow=true
    mesh.name=k.code+' shell'
    const part=new T.Group()
    part.name=k.code
    part.userData={...k,printId:art.userData.id,printRow:art.userData.row,profile:shape.userData.geometry,fitRow:row}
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
 const pose=sessionStorage.getItem('hc-pose')
 if(pose&&options.modes[pose])window.study.activate(pose)
 sessionStorage.removeItem('hc-pose')
}
mount().catch(err=>{document.querySelector('#caption').textContent=String(err);console.error(err)})
