const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process')
const dest=path.resolve(__dirname,'../../../../../..','QK100Mk2-Ancore-Light.html')
const source=fn=>fs.readFileSync(path.resolve(__dirname,'../edition3',fn),'utf8')
const html=source('index.html').replace('材质与结构　03','安可拉的灯　/　试搭').replace('<title>','<title>安可拉的灯 · ')
const scene=source('view.js').replaceAll("from './","from '../edition3/").replace("from '../edition3/keys.js'","from '../trylight/keys.js'").replace('草莓粉 · 100 键','草莓粉 × 安可拉的灯').replace('双屏、声律灯和独立灯光键均可试按。','试搭 100 颗金属漆键帽，Fn 位使用酒红色门廊主题键。')
const esbuild=(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(p=>fs.existsSync(p))||'esbuild'
const js=execFileSync(esbuild,['--bundle','--format=iife','--minify','--target=es2021'],{cwd:__dirname,input:scene,maxBuffer:40000000,encoding:'utf8',windowsHide:true})
fs.writeFileSync(dest,html.replace('/*BUNDLE*/',()=>js.replace(/<\/script/gi,'<\\/script')))
console.log(dest)