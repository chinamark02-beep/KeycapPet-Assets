const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process')
const dest=path.resolve(__dirname,'../../../../../..','QK100Mk2-Studio.html')
const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8')
const esbuild=process.argv[2]||(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(p=>fs.existsSync(p))||'esbuild'
const js=execFileSync(esbuild,[path.join(__dirname,'view.js'),'--bundle','--format=iife','--minify','--target=es2021'],{maxBuffer:40000000,encoding:'utf8',windowsHide:true})
fs.writeFileSync(dest,html.replace('/*BUNDLE*/',()=>js.replace(/<\/script/gi,'<\\/script')))
console.log(dest)