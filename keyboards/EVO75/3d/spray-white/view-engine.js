/*imports*/
const pick=q=>document.querySelector(q),stage=pick('main'),label=pick('output')
const cameras=null/*cameras*/,isEvo=true,stroke=3.35
const models=new Map(),catalog=null/*catalog*/,select=pick('#kits')
for(const [id,coating,en,name] of catalog)select.add(new Option(coating+'　×　'+name,id))
async function load(name){
 if(!models.has(name)){
  const task=(async()=>{
    const data=pick('#model-'+name).textContent
    /*decode*/
    return (await new GLTFLoader().parseAsync(binary,'')).scene
  })()
  models.set(name,task)
  task.catch(()=>models.delete(name))
 }
 return models.get(name)
}
function indicate(id){
 const [,coating,en,title]=catalog.find(x=>x[0]===id)
 select.value=id
 pick('h1 em').textContent=coating+' · '+en
 document.title='EVO75 · '+coating+' ｜ '+title
}
// Keep at most two kits resident across a long comparison session.
const passes=new WeakMap()
async function evict(active){
 for(const [id,task] of models){
  if(models.size<=2)break
  if(id===active)continue
  const scene=await task,assets=new Set()
  models.delete(id)
  passes.get(scene)?.dispose()
  scene.traverse(o=>{
   if(!o.isMesh)return
   assets.add(o.geometry);assets.add(o.material)
   for(const v of Object.values(o.material))if(v?.isTexture)assets.add(v)
  })
  for(const a of assets){a.dispose();a.image?.close?.()}
 }
}
async function init(){
 let active=(catalog.find(x=>x[0]===location.hash.slice(1))||catalog[0])[0]
 indicate(active)
 let root=await load(active)
 /*studio*/
 function index(){
  caps.clear();followers.clear()
  /*caps*/
  if(caps.size!==80||followers.size!==80)throw Error('Incomplete EVO75')
  if(!root.userData.occluded){
    // The common occlusion prepass runs in the original upper frame, millimetres.
    // Convert world-space fragment positions and normals back to this basis.
    const chip=root.getObjectByName('EVO75').children[0],meshes=[]
    root.traverse(o=>{if(o.isMesh)meshes.push(o)})
    const inverse=chip.matrixWorld.clone().invert()
    const group=chip.parent,temp=new T.Scene(),offset=chip.position.clone()
    temp.add(chip);chip.position.set(0,0,0)
    for(const o of meshes)if(o.userData.role==='key')o.material.userData.sharedCapAO='pbt'
    passes.set(root,shade(renderer,temp,meshes,{visible:false},inverse))
    chip.position.copy(offset);group.add(chip);root.updateMatrixWorld(true)
    root.userData.occluded=true
  }
 }
 index()
 /*interactive*/
 let loading=false
 async function swap(name){
  if(loading||name===active)return
  loading=true
  select.disabled=true
  label.textContent='正在切换装配…'
  try{
    const next=await load(name)
    run.forEach(clearTimeout);held.clear()
    for(const k of caps.keys())travel(k,0)
    scene.remove(root);root=next;scene.add(root);root.updateMatrixWorld(true)
    index();active=name
    indicate(name)
    await evict(name)
    dirty=true
    label.textContent=caps.size+' 键'
  }finally{
    loading=false
    select.disabled=false
  }
 }
 select.disabled=false
 select.onchange=()=>{select.blur();swap(select.value).catch(fail)}
 window.live={caps,followers,get root(){return root},travel,set,camera:()=>camera,axis,stroke,kit:()=>active,swap}
}
function fail(e){label.textContent='载入失败，请用支持 WebGL 2 的新版浏览器打开。';console.error(e)}
init().catch(fail)
