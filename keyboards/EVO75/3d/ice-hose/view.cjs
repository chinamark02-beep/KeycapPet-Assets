// Inline the available GLBs and the shared interaction engine into one offline file.
const fs=require('fs'),path=require('path'),zlib=require('zlib'),{execFileSync}=require('child_process')
const outputs=path.resolve(__dirname,'../../../../../..')
const series=path.join(outputs,'KeycapPet/src/three/series'),dest=path.join(outputs,'EVO75-Hose')
const read=f=>fs.readFileSync(f,'utf8')
const {cameras}=JSON.parse(read(path.join(dest,'check/EVO75-ice.json')))
const names=JSON.parse(read(path.join(__dirname,'catalog.json'))).map(([id,cn,en])=>[id.slice(6),cn,en,'橡皮管'])
const model=name=>path.join(dest,'calibrated','EVO75-'+name+'.glb')
const catalog=names.filter(([name])=>fs.existsSync(model(name)))
if(catalog.length!==names.length)throw Error('Missing EVO75 finish')
const embedded=catalog.map(([name])=>{
 const data=fs.readFileSync(model(name))
 return '<script id="model-'+name+'" type="application/octet-stream">'+zlib.gzipSync(data,{level:5}).toString('base64')+'</script>'
}).join('\n')
const js=read(path.join(series,'interactive.js'))
function segment(from,until){
 const p=js.indexOf(from),q=until?js.indexOf(until,p):js.length
 if(p<0||q<=p)throw Error('Common interactive viewer changed at '+from)
 return js.slice(p,q)
}
// Common CAD occlusion module, adapted to the metre-based parent transform of GLB.
const shader=read(path.join(__dirname,'../model/occlusion.js'))
 .replace(/^import .+$/m,'')
 .replace('export function contact(renderer,scene,meshes,shadow)','function shade(renderer,scene,meshes,shadow,inverse)')
 .replace('s.uniforms.heights=', 's.uniforms.toCAD={value:inverse};s.uniforms.heights=')
 .replaceAll('varying vec3 ambientPos;', 'varying vec3 ambientPos;uniform mat4 toCAD;')
 .replace('ambientPos=(modelMatrix*','ambientPos=(toCAD*modelMatrix*')
 .replace('vec3 ambientN=inverseTransformDirection(normal,viewMatrix);','vec3 ambientN=normalize(mat3(toCAD)*inverseTransformDirection(normal,viewMatrix));')
 .replace('return rebake','prepass.dispose();return target')
 .replace('float occ=obscurance',[
   'if(metalnessFactor<.14){',
   ' float wall=1.-smoothstep(.30,.89,ambientN.z);',
   ' float openTop=smoothstep(-2.9,5.8,ambientPos.z);',
   ' outgoingLight*=mix(1.,mix(.41,1.,openTop),wall*smoothstep(-3.95,-.9,ambientPos.z));',
   '}',
   'float occ=obscurance'
 ].join('\n'))
const source=read(path.join(__dirname,'../tyrian05/view-engine.js'))
 .replace('/*selectLabel*/',"coating+'　·　'+en")
 .replace('/*imports*/',()=>segment('import * as T','import sets')+shader)
 .replace('null/*cameras*/',()=>JSON.stringify(cameras))
 .replace('null/*catalog*/',()=>JSON.stringify(catalog))
 .replace('/*decode*/',()=>segment('const binary=await','delete window.kpAsset'))
 .replace('/*studio*/',()=>segment('const renderer=new',' root.traverse(o=>{')+
  "const mirror=new T.RectAreaLight(0xfffafa,1.45,.23,.345);mirror.position.set(-.081,-.312,.059);mirror.lookAt(-.081,0,.059);mirror.rotateZ(.55);scene.add(mirror)\n")
 .replace('/*caps*/',()=>segment(' root.traverse(o=>{',' const pad='))
 .replace('/*interactive*/',()=>segment(' const pad=',' window.live='))
 .replace("if(o.material.name==='mirror.bottom')o.material.color.multiplyScalar(3.15)",
  "if(o.material.name==='mirror.bottom'&&!o.material.userData.lit){o.material.color.multiplyScalar(2.85);o.material.userData.lit=true}")
 .replace("renderer.toneMappingExposure=.736","renderer.toneMappingExposure=.692")
 .replace("scene.environmentIntensity=.255","scene.environmentIntensity=.162")
 .replace("new T.DirectionalLight(0xfff8ef,1.51)","new T.DirectionalLight(0xfffbf3,1.12)")
 .replace("const floor=new", "panel(-.033,-.11,.125,.55,.136,2.3,0xfffaf6);panel(-.108,.142,-.052,.152,.146,1.92,0xfffbf8);panel(.176,.063,.05,.038,.208,1.2,0xf2f8ff);const floor=new")
 .replace("new T.ShadowMaterial({opacity:.46})","new T.ShadowMaterial({opacity:.095})")
 .replace("panel(.24,.12,-.15,.17,.05,6,0xf1f5ff)","panel(.20,.155,-.12,.162,.048,5.4,0xe0efff)")
 .replace('KeyT KeyI KeyC KeyK Space KeyT KeyY KeyP KeyE Enter','KeyE KeyV KeyO Digit7 Digit5 Space KeyC KeyA KeyP Enter')
const dep=path.resolve(outputs,'../work/qk60he/deps/node_modules')
const exe=process.env.ESBUILD||path.join(dep,'esbuild/esbuild.exe')
const code=execFileSync(exe,['--bundle','--minify','--target=es2021','--format=iife','--loader=js','--legal-comments=inline'],{
 input:source,cwd:series,env:{...process.env,NODE_PATH:[dep,process.env.NODE_PATH].filter(Boolean).join(path.delimiter)},maxBuffer:8e6
}).toString('utf8')
const html=read(path.join(__dirname,'../tyrian05/view.html')).replace('切换阳极紫材质','切换套件配色').replace('阳极紫 · Anodized Tyrian','橡皮管').replace('阳极紫 ｜ 材质对照','橡皮管 ｜ 阳极配色').replace('#554361','#325868').replace('#98406a','#5491a9').replace('</svg>EVO75','</svg>EVO75 × 橡皮管') .replace('<button data-shot="escape">Esc</button>','<button data-shot="novelty">F1–F4</button><button data-shot="escape">Esc</button>').replace('<!--models-->',()=>embedded).replace('/*engine*/',()=>code)
fs.writeFileSync(path.join(dest,'Preview.html'),html)
console.log('Preview.html',Buffer.byteLength(html),'bytes',Object.keys(cameras).length,'cameras',catalog.map(x=>x[0]))
