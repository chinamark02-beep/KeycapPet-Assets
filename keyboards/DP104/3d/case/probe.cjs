// node probe.cjs <outputDir> [grey|silver|blue]. Local WebGL, no image sources.
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process')
const exe=process.env.ESBUILD||process.env.NODE_PATH.split(path.delimiter).map(p=>path.join(p,'esbuild/esbuild.exe')).find(i=>fs.existsSync(i))
const dest=path.resolve(process.argv[2])
fs.mkdirSync(dest,{recursive:true})
const code=execFileSync(exe,['--bundle','--minify','--format=iife','--target=es2021'],{cwd:__dirname,maxBuffer:32e6,input:`
import * as T from 'three'
import {buildCase} from './index.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import cfg from '../layout.json'
import {createCloseupEnvironment} from '../../../../../src/three/closeup-light.js'
window.ready=(async()=>{
const render=new T.WebGLRenderer({antialias:true, preserveDrawingBuffer:true})
const scene=new T.Scene()
scene.background=new T.Color('#e5e7ec')
scene.environment=createCloseupEnvironment(T,render).texture
scene.environmentIntensity=.83
const root=new T.Group()
scene.add(root)
if(window.payload){
 const data=Uint8Array.from(atob(window.payload),c=>c.charCodeAt(0))
 const obj=await new GLTFLoader().parseAsync(data.buffer,'')
 const c=obj.scene.children[0].children.find(o=>o.name.includes('anodized')&&o.name.includes('case'))
 if(!c||!c.children.length)throw Error('GLB has no DP104 shell')
 root.add(c)
}else buildCase(T,root,cfg,'${process.argv[3]||'grey'}')
const c=new T.OrthographicCamera(-1,1,1,-1,.1,2600)
const normal=new T.MeshNormalMaterial()
const mats={}
root.traverse(m=>{
 if(!m.geometry)return
 if(!mats[m.material.name]){
   const col=['#eca8a9','#ff8a24','#bc6dd5','#f8ca84','#ceacd5','#ffaa46','#d5f5cd','#ffe695','#a9abae','#ed5e54','#6a75b5','#545075','#824ee1','#d4e3ef','#bd8aaa','#f9da82']
   mats[m.material.name]=new T.MeshBasicMaterial({color:col[Object.keys(mats).length%col.length]})
 }
 m.userData.source=m.material
})
window.capture=([pos,look,up,w,h,pix],mode='')=>{
 render.setSize(pix,Math.round(h/w*pix),false)
 c.position.set(...look).addScaledVector(new T.Vector3(...pos).normalize(),1200)
 c.up.set(...up);c.lookAt(...look);c.left=-w/2;c.right=w/2;c.top=h/2;c.bottom=-h/2
 c.updateProjectionMatrix()
 root.traverse(m=>{
   if(!m.geometry)return
   m.material=mode==='id'?mats[m.userData.source.name]:mode==='normal'?normal:m.userData.source
 })
 render.render(scene,c)
 return render.domElement.toDataURL().split(',')[1]
}
})()`})
const axes=[0,1,0],mid=[0,-13,0]
const shots={
 top:[axes,[0,0,0],[0,0,-1],462,155,1732],
 under:[[0,-1,-.105],mid,[0,0,-1],462,155,1732],
 side:[[1,0,0],[0,-12,0],axes,155,47,1178],
 left:[[-1,0,0],[0,-12,0],axes,155,47,1178],
 front:[[0,0,1],mid,axes,457,58,1732],
 rear:[[0,0,-1],mid,axes,457,58,1920],
 hardware:[[.15,-.26,-1],[174,-19,-63],axes,104,48,1236],
 socket:[[.12,-.39,-1],[0,-25,-65],axes,35,21,722],
 corner:[[.81,.49,-1],[193,-16,-43],axes,110,70,1100],
 corner2:[[-.81,.49,-1],[-193,-16,-43],axes,110,70,1100],
 corner3:[[-.81,.49,1],[-193,-16,43],axes,110,70,1100],
 corner4:[[.81,.49,1],[193,-16,43],axes,110,70,1100],
 angle:[[.11,-1,-.25],[0,-25,0],[0,0,-1],462,175,1732]
}
;(async()=>{
 const browser=await require('playwright-core').chromium.launch({executablePath:process.env.KEYCAPPET_BROWSER,headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader']})
 try{
  const p=await browser.newPage({offline:true})
  p.on('pageerror',err=>console.error(err))
  if(process.argv[4])await p.evaluate(raw=>{window.payload=raw},fs.readFileSync(process.argv[4]).toString("base64"))
  await p.addScriptTag({content:code.toString()})
  await p.evaluate(()=>window.ready)
  for(const [id,v] of Object.entries(shots))for(const mode of ['','normal','id']){
   const pic=await p.evaluate(([v,m])=>window.capture(v,m),[v,mode])
   fs.writeFileSync(path.join(dest,id+mode+'.png'),Buffer.from(pic,'base64'))
  }
 }finally{await browser.close()}
})()
