import {options} from '../edition3/options.js'
import {studio,surfaces} from './studio.js'
import {keyset} from '../trylight/keys.js'
import colors from './colors.json'

const variants={'stock-pink':'草莓粉','stock-blue':'海蓝','stock-silver':'亮银','ancore-light':'草莓粉 × 安可拉的灯'}
const which=location.hash.slice(1)
const id=Object.hasOwn(variants,which)?which:'stock-pink'
const name=variants[id]
const mode=(label,title,body)=>[label,title,body,0,0,0,0,0,0]
options.modes={
 typing:mode('打字',name+' · 打字视角','从空格键侧看向键盘，俯角 56°。拖动观察高光，滚轮放大，双击恢复。'),
 top:mode('俯视',name+' · 正交俯视','沿面板法线查看原始键位和分色。'),
 front:mode('前斜',name+' · 右前方','从右前方查看键帽顶面、前壁和铝壳长边。'),
 left:mode('左斜',name+' · 左前方','从左前方俯视键区，查看键面和前沿。'),
 rear:mode('后斜',name+' · 后下方','查看后沿、底壳配重和脚垫。')
}
Object.assign(options,{studio,surfaces,tint:id.split('-')[1],palette:colors[id.split('-')[1]],keyset:id==='ancore-light'?keyset:undefined})
const tag=document.querySelector('.tag')
tag.textContent=''
for(const [slug,label] of Object.entries(variants)){
 const btn=document.createElement('button')
 btn.textContent=label;btn.setAttribute('aria-pressed',String(id===slug))
 btn.onclick=()=>{if(id!==slug){location.hash=slug;location.reload()}}
 tag.append(btn)
}
document.title='QK100 Mk2 · '+name+' | KeycapPet'
