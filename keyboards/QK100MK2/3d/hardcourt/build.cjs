const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process')
const pbt=process.argv[3]==='pbt'
const silver=process.argv[3]==='silver'||pbt
const set=pbt?{
 tint:'silver',defaultId:'nova',
 variants:{nova:'怪物超新星 · Color 03',skyline:'土酱天际线',stock:'亮银原配'},
 files:{nova:'Monster-Supernova',skyline:'TUT-Skyline'},
 bindings:require('../pbt06/fit.json')
}:silver?{
 tint:'silver',defaultId:'section6',
 variants:{section6:'土酱对空六课',designer:'土酱设计狗',admin:'土酱管理员',stock:'亮银原配'},
 files:{section6:'Section6',designer:'Designer',admin:'Admin'}
}:{
 tint:'blue',defaultId:'base',variants:{base:'硬地 · 主配列',rally:'硬地 · 透色增补',stock:'海蓝原配'},
 files:{base:'Hardcourt'}
}
const dest=path.resolve(process.argv[2]||path.join(__dirname,'../../../../../..',pbt?'QK100Mk2-Silver-PBT.html':silver?'QK100Mk2-Silver-TUT.html':'QK100Mk2-Blue-Hardcourt.html'))
const html=fs.readFileSync(path.resolve(__dirname,'../edition3/index.html'),'utf8').replace('材质与结构　03',pbt?'阳极亮银　/　PBT 热升华':silver?'TUTKEYS　/　SILVER':'TUTKEYS　/　HARD COURT').replace('</style>',`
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
for(const [k,folder] of Object.entries(set.files)){
 const label=pbt?folder:'TUT-'+folder
 const file='../../../../keycaps/'+label+'/3d/model/'+label.toLowerCase()+'.glb'
 set.files[k]=fs.readFileSync(path.resolve(__dirname,file)).toString('base64')
}
const data=JSON.stringify(set)
if(!js.includes('__FITTINGS__'))throw new Error('GLB binding missing')
fs.writeFileSync(dest,html.replace('/*BUNDLE*/',()=>js.replace('__FITTINGS__',data).replace(/<\/script/gi,'<\\/script')))
console.log(dest)
