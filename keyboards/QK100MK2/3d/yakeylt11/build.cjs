const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process')
const dest=path.resolve(process.argv[2])
const id=process.argv[3],name=({yakeylt:'土酱乳酸菌 · 红色个性排',cream:'土酱乳酸菌 · 奶油原配'})[id]
if(!name)throw Error('select yakeylt or cream')
const set={files:{},id,name,bindings:{[id]:require('./assembled/'+id+'-fit.json')}}
for(const key of [id]){
 set.files[key]=fs.readFileSync(path.join(__dirname,'assembled','qk100mk2-'+key+'.glb')).toString('base64')
}
const html=fs.readFileSync(path.resolve(__dirname,'../edition3/index.html'),'utf8')
 .replace('材质与结构　03','TUTKEYS　 /　YAKEYLT')
 .replace('草莓粉 | 金属与光学组件','草莓粉 × '+name)

 .replace('<div class="tools">','<div id="tray"></div><div class="tools">')
 .replace('</style>',`
#tray{display:flex;align-items:center;gap:20px;justify-content:space-between;font-size:14px;color:#4b6379;padding:12px 0 0}
#tray a{color:#982336;border-color:#b2c8df;white-space:nowrap}
#desc{color:#82635a}
#action{color:#a01f31;border-color:#dfc7b9;background:#fff5eb}
header div:first-child{flex-wrap:wrap}
.tag .divider{align-self:stretch;width:1px;background:#b9c7d7;margin:3px 9px}
.tag button[data-case]:before{content:'';display:inline-block;vertical-align:-1px;background:#d5d8de;width:13px;height:13px;border-radius:50%;border:1px solid #25374b25;margin-right:6px}
.tag button[data-case=blue]:before{background:#94bbdf}
.tag button[data-case][aria-pressed=true]:before{border-color:#ffffff7a}
` +
`
.tag:before{display:none}
body{background:#f8f6f4;color:#34222a}header,footer{border-color:#cfdae6}
button,.kicker,footer,footer a,h2{color:#67393b}button:hover{border-color:#6e99be}
button[aria-pressed=true]{background:#ae2439}
#styles{background:#dfe9f0}#styles button[aria-pressed=true]{color:#224665}
stage-area{background:radial-gradient(ellipse at 44% 22%,#fffcfa,#e9e1de);border-color:#ccd9e5}
#caption,#readout{background:#fff9f5ad;color:#752733}
.tag{display:inline-flex;gap:5px;flex-wrap:wrap;background:transparent;padding:0}
.tag button{font-size:14px;padding:4px 9px}
.tag button[aria-pressed=true]{background:#0070b6;color:#fff}
</style>`)
const esbuild=(process.env.NODE_PATH||'').split(path.delimiter).map(p=>path.join(p,'esbuild','esbuild.exe')).find(p=>fs.existsSync(p))||'esbuild'
const js=execFileSync(esbuild,['--bundle','--format=iife','--minify','--target=es2021'],{cwd:__dirname,input:"import './mount.js'",maxBuffer:40000000,encoding:'utf8',windowsHide:true})
const data=JSON.stringify(set)
if(!js.includes('__FITTINGS__'))throw new Error('GLB binding missing')
fs.writeFileSync(dest,html.replace('/*BUNDLE*/',()=>js.replace('__FITTINGS__',data).replace(/<\/script/gi,'<\\/script')))
console.log(dest)
