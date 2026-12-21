const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process')
const target=path.resolve(__dirname,'../../../../../../EVO75S-StarGrey','EVO75S-StarGrey.html')
const esbuild=(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(p=>fs.existsSync(p))||'esbuild'
const read=(p,enc)=>fs.readFileSync(path.resolve(__dirname,p),enc)
const js=execFileSync(esbuild,['--bundle','--format=iife','--minify','--target=es2021'],{cwd:__dirname,input:"import './view.js'",maxBuffer:60000000,encoding:'utf8',windowsHide:true})
if(!js.includes('__CAPDATA__')||!js.includes('__WEIGHT__'))throw Error('Missing texture binding')
fs.writeFileSync(target,read('index.html','utf8').replace('/*BUNDLE*/',()=>js.replace('__CAPDATA__',read('../../../../keycaps/EVO75S-StarGrey/3d/model/evo75s-stargrey.glb','base64')).replace('__SIX__',read('../../../../keycaps/TUT-Section6/3d/model/tut-section6.glb','base64')).replace('__WEIGHT__',read('../model/weight.svg','base64')).replace(/<\/script/gi,'<\\/script')))
console.log(target)