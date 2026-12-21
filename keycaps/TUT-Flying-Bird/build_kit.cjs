// Flying Bird • construction on the 100 × 115 single crown used in the library.
const fs=require('fs'),path=require('path'),{convertSVGTextToPath,createCanvas}=require('@napi-rs/canvas')
const root=__dirname, out=path.join(root,'2d','art'),layout=require('../../keyboards/QK100MK2/3d/studio/layout.json')
fs.mkdirSync(out,{recursive:true})
const save=(file,obj)=>fs.writeFileSync(path.join(root,file),JSON.stringify(obj,null,2)+'\n')
const keys=[],palette={linen:'#f6f1e7',sand:'#efe4d3',sky:'#94c6e4',azure:'#51a6e0',red:'#ae2f3b',mist:'#b4d6e5',glass:'#e9ddcf',lagoon:'#5ea0c5'}
const W='linen',S='sand',L='sky',B='azure',C='#438eca',I='#fffbef'
const ctx=createCanvas(1,1).getContext('2d')
const wrap=(content,t)=>'<g transform="'+t+'">'+content+'</g>'
const d=(path,c=C)=>'<path d="'+path+'" fill="'+c+'" fill-rule="evenodd"/>'
const stroke=(path,c=C,width=4)=>'<path d="'+path+'" fill="none" stroke="'+c+'" stroke-width="'+width+'" stroke-linejoin="round" stroke-linecap="round"/>'
const text=(str,x,y,h,c=C,max=2000,face='Arial',style='bold')=>{
 const fontSize=80
 ctx.font=style+' '+fontSize+'px "'+face+'"'
 const size=ctx.measureText(str),escaped=str.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
 const raw=convertSVGTextToPath('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="250"><text x="0" y="120" font-family="'+face+'" font-size="'+fontSize+'" font-weight="'+style+'" fill="'+c+'">'+escaped+'</text></svg>').toString()
 const paths=raw.slice(raw.indexOf('>',raw.indexOf('<svg'))+1,raw.lastIndexOf('</svg>'))
 if(!paths.includes('<path'))throw Error('No curve for '+str)
 const scale=h/57,scalex=Math.min(scale,max/size.width)
 return wrap(paths,'translate('+x+' '+(y+h)+') scale('+scalex+' '+scale+') translate(0 -120)')
}
// Swallows: a swept fork tail, long outer primaries and a compact head/beak.
const wing=[
 'M1 52L12 47Q13 42 21 41L31 42Q39 24 72 4L65 18L71 15L62 27L68 24L56 42L65 43L96 30L80 47L98 57L68 53L53 56Q64 68 77 85L66 82L71 88Q45 83 29 60L18 58Z',
 'M2 13Q29 15 45 33L48 45Q65 13 95 11L84 18L91 19L73 31L77 33L61 45Q73 44 79 50L93 55L80 57L72 64L62 63Q52 86 32 99Q39 75 36 64L26 66L14 91L16 62L3 51L24 53Q17 39 2 13Z',
 'M5 54L14 50Q17 43 27 43L31 44Q34 24 50 7L52 18Q49 28 48 40L65 37L87 17L79 42L97 49L65 50L54 57L66 72L69 89Q45 74 34 63L17 60Z',
 'M20 4L30 14Q38 9 41 22L46 35Q65 40 95 77L80 71L86 82Q62 68 51 60L50 80L57 100L39 83L26 93L34 66L29 56L20 76Q12 59 20 4Z']
function bird(x,y,w,i=0,c=C,angle=0){return wrap(d(wing[i],c),'translate('+x+' '+y+') scale('+w/100+') rotate('+angle+' 50 50)')}
function note(x,y,w,i=0,c=C){
 const head='<ellipse cx="17" cy="77" rx="15" ry="11" fill="'+c+'" transform="rotate(-24 17 77)"/>'
 let body=head+stroke('M29 74V14',c,5)
 if(i===0)body+=d('M27 12Q46 28 67 27L65 43Q52 42 27 29Z',c)
 else body+=d('M27 14L86 2V20L27 32Z'+(i===2?' M27 37L86 25V35L27 47Z':''),c)+stroke('M83 10V63',c,5)+wrap(head,'translate(54 -11)')
 return wrap(body,'translate('+x+' '+y+') scale('+w/100+')')
}
function music(width){
 return Array.from({length:5},(_,i)=>stroke('M0 '+(31+i*14)+'H'+width,'#72aede',2.8)).join('')+
 note(11,11,64)+bird(64,6,69,0,C,-14)+bird(149,42,48,1,C,-20)+note(207,21,77,1)
}
function arrow(x,y,angle,c,scale=1){return wrap(d('M0 0L29 -11L26 -3H49V3H26L29 11Z',c),'translate('+x+' '+y+') rotate('+angle+') scale('+scale+')')}
function pair(s,c){
 const special={'~':'M11 28Q16 19 26 26T41 23', '^':'M10 34L24 17L37 34','|':'M17 11V44'}
 return Array.from(s).map((ch,i)=>special[ch]?stroke(special[ch],c,4.4):text(ch,11,12+i*45,ch==='.'?23:28,c,36)).join('')
}
function add(id,row,x,y,color,label,w=1,h=1,section='base',shape='standard',art=undefined){
 const clear=['glass','mist','lagoon'].includes(color),ink=[W,S,'glass'].includes(color)?C:I
 const width=100+151.19*(w-1),height=115+151.19*(h-1)
 if(typeof art==='function')art=art(ink,width,height)
 if(art===undefined)art=label?text(label,10,46,19,ink,width-15):''
 const file=art?'art/'+id+'.svg':null
 if(file)fs.writeFileSync(path.join(out,id+'.svg'),'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+width+' '+height+'" width="'+width+'" height="'+height+'">'+art+'</svg>\n')
 keys.push({id,row,x,y,w,h,section,shape,label:label||'',color,art:file,material:clear?'translucent polymer':'PBT',process:clear?'printed':'dye-sublimation'})
 return x+w
}
const y=1.375
add('Escape',4,0,0,L,'Esc')
for(let i=0;i<12;i++)add('F'+(i+1),4,2+i+Math.floor(i/4)*.5,0,i>=4&&i<8?B:W,'F'+(i+1))
;['PrintScreen','ScrollLock','Pause'].forEach((code,i)=>add(code,4,15.5+i,0,W,['Print','Scroll','Pause'][i]))
for(let i=0;i<13;i++){
 const ch='~!@#$%^&*()_+'[i]+String.fromCharCode(96).concat('1234567890-=')[i]
 add(({0:'Backquote',11:'Minus',12:'Equal'})[i]||'Digit'+ch[1],4,i,y,i?S:B,ch,1,1,'base','standard',c=>pair(ch,c))
}
add('Backspace',4,13,y,S,'Backspace',2,1,'base','standard',c=>arrow(9,56,0,c,.85)+text('Backspace',54,46,19,c,157))
add('Tab',3,0,y+1,S,'Tab',1.5,1,'base','standard',c=>arrow(14,22,0,c,.82)+stroke('M13 13V31M56 78V97',c,3.6)+text('Tab',10,44,20,c)+arrow(54,88,180,c,.82))
add('CapsLock',2,0,y+2,B,'Caps Lock',1.75)
add('Enter',2,12.75,y+2,W,'Flight over a stave',2.25,1,'base','standard',(c,w)=>music(w))
function shift(id,x,yy,w,sec='base'){
 add(id,1,x,yy,L,'Shift',w,1,sec,'standard',c=>w===1?text('Shift',10,47,19,c,81):stroke('M9 53L27 33L45 53H36V77H18V53Z',c,3.5)+text('Shift',54,46,19,c,88))
}
shift('ShiftLeft',0,y+3,2.25);shift('ShiftRight',12.25,y+3,2.75)
const big=(s,c)=>text(s,10,10,32,c,46)
const birds={Y:bird(32,49,59,2,C,-9),F:bird(29,47,62,0),L:bird(37,46,53,1,C,-14)}
;[[1.5,'QWERTYUIOP',[['BracketLeft','{['],['BracketRight','}]'],['Backslash','|\\']]], [1.75,'ASDFGHJKL',[['Semicolon',':;'],['Quote','"\'']]], [2.25,'ZXCVBNM',[['Comma','<,'],['Period','>.'],['Slash','?/']]]].forEach(([x,s,p],j)=>{
 for(const ch of s)x=add('Key'+ch,3-j,x,y+1+j,ch==='Q'?L:W,ch,1,1,'base','FJ'.includes(ch)?'homing':'standard',c=>big(ch,c)+(birds[ch]||''))
 for(const [id,label] of p)x=add(id,3-j,x,y+1+j,id==='Quote'?B:S,label,id==='Backslash'?1.5:1,1,'base','standard',c=>pair(label,c))
})
const nav=['Insert','Home','PageUp','Delete','End','PageDown']
const nlabel=['Insert','Home','PgUp','Delete','End','PgDn']
nav.forEach((id,i)=>add(id,i<3?4:3,15.5+i%3,y+Math.floor(i/3),L,nlabel[i]))
;[['Up',1,3,90],['Left',0,4,0],['Down',1,4,-90],['Right',2,4,180]].forEach(([name,x,dy,a])=>add('Arrow'+name,1,15.5+x,y+dy,S,name,1,1,'base','standard',c=>wrap(arrow(-22,0,a===0?0:0,c,.9),'translate(34 34) rotate('+a+')')))
function bottom(yy,seven){
 let x=0
 ;['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight'].forEach((id,i)=>{
  const w=seven?[1.5,1,1.5,7,1.5,1,0,1.5][i]:[1.25,1.25,1.25,6.25,1.25,1.25,1.25,1.25][i]
  if(w)x=add(id+(seven?'Tsangan':''),1,x,yy,(seven?[B,S,S,W,S,S,L,B]:[B,L,S,W,S,S,L,B])[i],['Control','Super','Alt','','Alt','Super','Fn','Control'][i],w,1,seven?(i===3?'space':'compat'):'base',i===3?'space':'standard')
 })
}
bottom(y+4,false)
;['NumLock','NumpadDivide','NumpadMultiply','NumpadSubtract'].forEach((id,i)=>add(id,4,19+i,y,[L,B,S,S][i],['Num','÷','×','−'][i],1,1,'pad','standard',c=>text(['Num','÷','×','−'][i],11,i?38:46,i?29:19,c,80)))
for(let i=0;i<10;i++){
 const num='7894561230'[i]
 add('Numpad'+num,Math.max(1,3-Math.floor(i/3)),19+i%3,y+1+Math.floor(i/3),({6:L,3:B})[num]||W,num,num==='0'?2:1,1,'pad',num==='5'?'homing':'standard',c=>big(num,c))
}
add('NumpadAdd',3,22,y+1,S,'+',1,2,'pad','standard',c=>text('+',12,119,28,c))
add('NumpadEnter',1,22,y+3,L,'Enter',1,2,'pad','standard',c=>text('Enter',9,114,20,c,83)+arrow(12,167,0,c,1)+stroke('M59 167H77V149',c,3.7))
add('NumpadDecimal',1,21,y+4,W,'.',1,1,'pad','standard',c=>d('M11 24a6 6 0 1 0 12 0a6 6 0 1 0 -12 0',c))
if(keys.length!==104)throw Error('Base')
const yy=8
;[['Delete4',4,10.5,0,'Delete'],['End4',4,11.5,0,'End'],['PageDown4',4,12.5,0,'PgDn'],['PageUp3',3,11,1,'PgUp'],['PageUp2',2,10,2,'PgUp'],['PageDown2',2,11,2,'PgDn'],['End1',1,11.5,3,'End'],['PageDown1',1,12.5,3,'PgDn'],['Fn1',1,14,5,'Fn']].forEach(([id,r,x,d,l])=>add(id,r,x,yy+d,L,l,1,1,'compat'))
function saveKit(){
 const mounted={}
 for(const key of layout.keys){
  const id=({End:'End4',Delete:'Delete4',PageUp:'PageUp3',PageDown:'PageDown2',Fn:'Fn1'})[key.code]||key.code
  const src=keys.find(k=>k.id===id)
  if(!src||src.w!==key.u||src.h!==key.v||src.row!==[4,4,3,2,1,1][key.row])throw Error(id)
  mounted[key.code]=id
 }
 save('kit.json',{id:'tut-flying-bird',name:'土酱飞鸟',palette,artRoot:'2d',material:'PBT',process:'dye-sublimation',source:'originals/土酱飞鸟.png',keys})
 save('qk100-map.json',mounted)
 save('presentation.json',{initial:'all',finish:'原厂高度拟合 · 细砂 PBT 与透色增补',mounted:{},closeup:['KeyF','KeyL','KeyY','Enter','KeyQ']})
 console.log('total',keys.length,'print',keys.filter(k=>k.art).length,'mounted',Object.keys(mounted).length)
}


// Compatibility and alternate rows. Coordinates are kit presentation units.
function extra(id,r,x,dy,col,l,w=1,h=1,shape='standard',a,section='compat'){
 add(id,r,x,yy+dy,col,l,w,h,section,shape,a)
}
extra('CapsStepped',2,0,2,B,'Caps Lock',1.75,1,'stepped')
;[['Y',3,4,1],['F',2,1.75,2],['L',2,2.75,2],['B',1,6,3]].forEach(([s,r,x,i])=>extra('Plain'+s,r,x,i,W,s,1,1,'standard',c=>big(s,c)))
extra('EnterBlue',2,7.75,2,B,'Enter',2.25,1,'standard',c=>arrow(12,56,0,c)+stroke('M60 56H85V41',c,4)+text('Enter',94,43,21,c))
extra('EnterISO',3,12,1,B,'Enter',1.5,2,'iso',c=>text('Enter',76,60,21,c,90)+arrow(77,110,0,c)+stroke('M123 110H145V91',c,4))
let dx=0
;[2,1.75,1.25,1].forEach((u,i)=>{shift('CompatShift'+i,dx,yy+3,u,'compat');dx+=u})
bottom(yy+4,true)
extra('Split225',1,4,5,W,'',2.25,1,'space',null,'space')
extra('Split275',1,6.25,5,W,'',2.75,1,'space',null,'space')
extra('Ctrl1',1,12,5,B,'Ctrl')
extra('Alt1',1,13,5,S,'Alt')
const cherry='#c74d5e', moss='#94c3a9'
const star=(x,y,s,c=cherry)=>wrap(d('M0 -10L3 -3L10 0L3 3L0 10L-3 3L-10 0L-3 -3Z',c),'translate('+x+' '+y+') scale('+s+') rotate(33)')
const sprig=(x,y,s,r,c)=>wrap(stroke('M0 50Q-3 22 5 0',c,2.7)+d('M3 10Q18 1 9 -9Q-1 -4 3 10 M2 21Q-14 19 -12 6Q-3 7 2 21 M0 30Q2 14 15 16Q14 29 0 30 M0 41Q-16 38 -16 23Q-1 26 0 41 M0 49Q1 35 14 33Q16 44 0 49',c),'translate('+x+' '+y+') rotate('+r+') scale('+s+')')
const treble=c=>stroke('M38 68C17 38 88 52 60 79C43 93 6 72 40 42C65 22 58 8 52 10C37 14 41 36 50 62L61 91Q63 107 44 99',c,6)+d('M47 88a7 7 0 1 0 1 14a7 7 0 1 0 -1 -14',c)
const logo=(c,c2=c)=>sprig(31,13,.58,46,c2)+sprig(74,99,.59,215,c2)+text('Flying',28,23,23,c,69,'Segoe Script')+text('Bird',8,57,23,c,64,'Segoe Script')
const ornament=(id,r,x,dy,col,a,w=1)=>extra(id,r,x,dy,col,id,w,1,'standard',a,'novel')
;['red',B,W].forEach((col,i)=>ornament('FlyingBird'+i,4,i,0,col,logo(i===2?cherry:I,i===2?C:I)))
ornament('Score',4,3,0,W,wrap(stroke('M40 24V83M53 24V83M66 24V83M32 30H72M32 77H72',C,3)+d('M48 36a8 8 0 1 0 .1 0 M61 59a8 8 0 1 0 .1 0',C),'rotate(23 50 54)')+star(17,73,.8)+star(82,23,.75))
ornament('Clef',4,4,0,W,treble(C)+star(78,53,1))
ornament('Quaver',4,5,0,W,note(18,20,79)+star(73,76,1.2))
ornament('Beamed',4,6,0,W,note(16,21,83,2)+star(15,22,.82)+star(86,92,.65))
;[0,3,1,2].forEach((i,j)=>ornament('Swallow'+j,4-j,13.5,j,W,bird(7,15,86,i,C,[-10,7,-9,8][j])))
ornament('Tutkeys',1,11,5,S,stroke('M17 91L26 46H36C14 2 42 -8 49 45C58 -7 84 1 62 46H73L82 91ZM27 54H72',C,4))
;[sprig(30,25,.96,-30,'#eab4bb'),note(34,22,45,1,'#aaccdc')+star(25,45,.6,'#d9e8d1'),sprig(58,20,.85,33,'#b9dec4'),sprig(64,29,.89,36,'#cee4bf')+star(48,30,1.7,'#edacc2')+star(25,63,.95,'#fce393')].forEach((art,i)=>ornament('Pastel'+i,1,i,5,W,art))
// Transparent keys use a common printed mask and a separate tinted shell.
;['mist','lagoon','glass'].forEach((col,i)=>ornament('TintBird'+i,4,15.5+i,0,col,c=>bird(10,19,80,0,c,-12)))
ornament('TintLogo',4,18.5,0,'lagoon',logo(I))
;[['Hash',4,19.5,0,'#3'],['At',4,20.5,0,'@2'],['Left',3,16.5,1,'{['],['Right',3,17.5,1,'}]',1.5],['Caret',2,16.5,2,'^6'],['Quote',2,17.5,2,'"\''],['Period',1,19.5,3,'>.'],['Slash',1,20.5,3,'?/']].forEach(([id,r,x,y,l,w=1])=>extra('Tint'+id,r,x,y,id==='Quote'?'mist':'glass',l,w,1,'standard',c=>pair(l,c),'novel'))
ornament('TintTreble',3,15.5,1,'mist',treble(I))
ornament('TintBeamed',2,15.5,2,'mist',note(13,18,87,2,I))
ornament('TintEnter',2,18.5,2,'lagoon',sprig(39,19,.77,32,I)+text('Flying Bird',41,34,39,I,208,'Segoe Script')+sprig(263,90,.8,233,I),2.25)
ornament('TintNote',1,15.5,3,'mist',note(24,21,78,0,I))
ornament('TintFlowers',1,16.5,3,'mist',sprig(76,30,1.1,42,I)+star(25,57,1.6,I)+star(47,27,1.4,I))
ornament('TintFeather',1,17.5,3,'mist',sprig(33,24,1.2,-24,I))
ornament('TintDove',1,18.5,3,'mist',bird(8,20,80,2,I,5))
ornament('TintLeaves',1,21.5,3,'mist',sprig(36,16,1.31,-13,I)+sprig(89,18,1.16,27,I)+sprig(111,62,1.14,62,I),1.25)
;[6.25,7].forEach((w,i)=>extra('TintSpace'+i,1,15.5,4+i,'mist','',w,1,'space',null,'space'))
if(new Set(keys.map(k=>k.id)).size!==keys.length)throw Error('duplicate id')
saveKit()
