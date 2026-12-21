const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process')
const dest=path.resolve(process.argv[2]||path.join(__dirname,'../../../../../..','QK100Mk2-Studio.html'))
const html=fs.readFileSync(path.resolve(__dirname,'../edition3/index.html'),'utf8').replace('材质与结构　03','摄影棚　/　1.11').replace('</style>',`
.tag:before{display:none}
.tag{display:inline-flex;gap:5px;flex-wrap:wrap;background:transparent;padding:0}
.tag button{font-size:14px;padding:4px 9px}
.tag button[aria-pressed=true]{background:#432d3a;color:#fff}
</style>`)
const esbuild=(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(p=>fs.existsSync(p))||'esbuild'
const js=execFileSync(esbuild,['--bundle','--format=iife','--minify','--target=es2021'],{cwd:__dirname,input:"import './configure.js';import '../edition3/view.js'",maxBuffer:40000000,encoding:'utf8',windowsHide:true})
fs.writeFileSync(dest,html.replace('/*BUNDLE*/',()=>js.replace(/<\/script/gi,'<\\/script')))
console.log(dest)
