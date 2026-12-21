const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process')
const variants={admin:'管理员', hard:'硬地', 'taro-a':'芋泥啵啵 A', 'taro-b':'芋泥啵啵 B', stock:'亮银原配'}
const set={variants,tint:'silver',defaultId:'admin',files:{},bindings:require('./fit.json')}
const dest=path.resolve(process.argv[2])
const html=fs.readFileSync(path.resolve(__dirname,'../edition3/index.html'),'utf8')
 .replace('材质与结构　03','阳极银　 /　TUTKEYS')
 .replace('草莓粉 | 金属与光学组件','阳极银套件试装')
 .replace('草莓粉','土酱')
 .replace('<div class="tools">','<div id="tray"></div><div class="tools">')
 .replace('</style>',`
#tray{display:flex;align-items:center;gap:20px;justify-content:space-between;font-size:14px;color:#4b6379;padding:10px 0 0}
#tray a{color:#245c95;border-color:#b2c8df;white-space:nowrap}
#desc{color:#577087}
#action{color:#254964;border-color:#b6cce1;background:#edf4fe}
header div:first-child{flex-wrap:wrap}
` +
`
.tag:before{display:none}
body{background:#f5f7fa;color:#162d46}header,footer{border-color:#cfdae6}
button,.kicker,footer,footer a,h2{color:#364e68}button:hover{border-color:#6e99be}
button[aria-pressed=true]{background:#163b60}
#styles{background:#dfe9f0}#styles button[aria-pressed=true]{color:#224665}
stage-area{background:radial-gradient(ellipse at 44% 22%,#f9fbfc,#dbe4ed);border-color:#ccd9e5}
#caption,#readout{background:#e7f0faad;color:#183d66}
.tag{display:inline-flex;gap:5px;flex-wrap:wrap;background:transparent;padding:0}
.tag button{font-size:14px;padding:4px 9px}
.tag button[aria-pressed=true]{background:#0070b6;color:#fff}
</style>`)
const esbuild=(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(p=>fs.existsSync(p))||'esbuild'
const js=execFileSync(esbuild,['--bundle','--format=iife','--minify','--target=es2021'],{cwd:__dirname,input:"import './mount.js'",maxBuffer:40000000,encoding:'utf8',windowsHide:true})
for(const k of Object.keys(set.bindings)){
 set.files[k]=fs.readFileSync(path.resolve(__dirname,'assembled','qk100mk2-'+k+'.glb')).toString('base64')
}
const data=JSON.stringify(set)
if(!js.includes('__FITTINGS__'))throw new Error('GLB binding missing')
fs.writeFileSync(dest,html.replace('/*BUNDLE*/',()=>js.replace('__FITTINGS__',data).replace(/<\/script/gi,'<\\/script')))
console.log(dest)
