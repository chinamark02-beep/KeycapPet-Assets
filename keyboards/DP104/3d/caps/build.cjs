// Rebuild all three sets from verified ANSI positions and the DP104 printing design.
// Node, @napi-rs/canvas optional for contact sheet only, Sharp for PNG antialiasing.
const {createAncoreGeometry}=require('../../../../../src/three/ancore/geometry.js')
const {keys}=require('../layout.json'),T=require('three')
const fs=require('fs'),path=require('path'),sharp=require('sharp'),crypto=require('crypto')
const out=(f,obj)=>fs.writeFileSync(path.join(__dirname,f),JSON.stringify(obj,null,2)+'\n')
const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex')
const ids='grey silver blue'.split(' ')
const palettes={
 grey:{shell:'#565a62',alpha:'#84878b',ink:'#f9f9f8',black:'#201e21',red:'#e9524a',orange:'#f79551',apricot:'#f9b95a',yellow:'#f5c44c',aqua:'#42aedd',numInk:'#756e76'},
 silver:{shell:'#a59c93',alpha:'#f2f0ec',ink:'#29262a',white:'#fbf9f8',tan:'#d39b61'},
 blue:{shell:'#d3dbef',alpha:'#f0f6f8',ink:'#494b56',pink:'#eed9e5'}
}
const math=['NumLock','NumpadDivide','NumpadMultiply','NumpadSubtract']
const left=['Tab','CapsLock','ShiftLeft','ControlLeft','MetaLeft','AltLeft']
function tint(id,code){
 const p=palettes[id], op=math.indexOf(code)
 let base='alpha', ink='ink'
 if(id==='grey'){
  if(left.includes(code)||code.startsWith('Arrow')||/^(F[5678]|PrintScreen|Pause|ScrollLock|Insert|Home|PageUp|PageDown|Delete|End|Backspace|ShiftRight|ControlRight|AltRight|MetaRight|ContextMenu|Enter|NumpadAdd)$/.test(code))base='shell'
  if(op!==-1){base=['red','orange','apricot','yellow'][op];ink=op?'numInk':'black'}
  if(code==='Escape'){base='red';ink='black'}
  if(code==='NumpadEnter')base='aqua'
 }else if(id==='silver'){
  if(left.includes(code)||code==='Backquote'||code.startsWith('Arrow')||op!==-1){base='shell';ink='white'}
  if(['Enter','Escape','NumpadEnter'].includes(code))base='tan'
  if(code==='Enter')ink='white'
 }else{
  if(left.includes(code)||code.startsWith('Arrow')||op!==-1||/^F[5678]$/.test(code))base='shell'
  if(['Enter','Escape','NumpadEnter','Space'].includes(code))base='pink'
 }
 return {base:p[base],ink:p[ink],group:base}
}
// Rounded single-line alphabet. The base glyph is 24 wide and 28 high.
const abc={
 A:'M1 28L12 0L23 28M5 19H19',
 B:'M3 28V0H13C24 0 24 13 13 13H3M13 13C26 13 26 28 13 28H3',
 C:'M22 4C15 -3 1 -1 1 14S15 31 22 24',
 D:'M2 0H8Q23 0 23 14T8 28H2Z',
 E:'M22 0H3V28H22M3 13H19',
 F:'M22 0H3V28M3 13H19',
 G:'M23 5C15 -5 1 -1 1 14S17 32 23 24V16H13',
 H:'M2 0V28M22 0V28M2 14H22',
 I:'M4 0V28',
 J:'M19 0V19C19 31 2 31 2 20',
 K:'M3 0V28M22 0L3 18M12 10L23 28',
 L:'M3 0V28H21',
 M:'M1 28V0L13 19L25 0V28',
 N:'M2 28V0L22 28V0',
 O:'M12 0C-4 0 -4 28 12 28S28 0 12 0Z',
 P:'M3 28V0H13C25 0 25 16 13 16H3',
 Q:'M12 0C-4 0 -4 28 12 28S28 0 12 0ZM16 21L23 28',
 R:'M3 28V0H13C25 0 25 16 13 16H3M13 16L22 28',
 S:'M21 5C18 -3 2 -1 2 7C2 17 22 11 22 21C22 29 6 31 1 23',
 T:'M1 0H23M12 0V28',
 U:'M2 0V18C2 32 22 32 22 18V0',
 V:'M1 0L12 28L23 0',
 W:'M0 0L7 28L16 5L25 28L32 0',
 X:'M1 0L23 28M1 28L23 0',
 Y:'M1 0L12 15L23 0M12 15V28',
 Z:'M2 0H22L2 28H22',
 0:'M11 0C-3 0 -3 28 11 28S25 0 11 0Z',
 1:'M4 4L10 0V28',
 2:'M2 7C3 -3 20 -3 20 6C20 15 4 17 2 28H20',
 3:'M2 6Q3 0 11 0C22 0 22 12 12 13C24 13 23 28 11 28Q2 28 2 21',
 4:'M17 28V0L1 19H22',
 5:'M20 0H4L3 13C18 4 28 25 13 28Q5 29 2 23',
 6:'M16 0L5 13C-4 24 12 34 19 25C26 16 15 5 5 13',
 7:'M2 0H21Q12 12 8 28',
 8:'M11 13C0 13 0 0 11 0C22 0 22 13 11 13C-2 13 -2 28 11 28C24 28 24 13 11 13Z',
 9:'M7 28L18 15C27 4 11 -6 4 3C-3 12 8 23 18 15',
 a:'M20 9V28M20 18.5C20 6 2 6 2 18.5C2 31 20 31 20 18.5Z',
 c:'M18 12C12 6 2 9 2 18S11 31 18 25',
 d:'M20 0V28M20 18.5C20 6 2 6 2 18.5C2 31 20 31 20 18.5Z',
 e:'M2 18H20C20 6 2 6 2 18S15 30 19 25',
 f:'M6 28V6Q6 0 12 0M2 9H11',
 g:'M20 9V29Q20 40 5 35M20 18.5C20 6 2 6 2 18.5C2 31 20 31 20 18.5Z',
 h:'M2 0V28M2 18C2 6 18 6 18 17V28',
 i:'M2 1V1.2M2 9V28',
 k:'M2 0V28M18 9L2 23M10 16L18 28',
 l:'M2 0V28',
 m:'M2 28V9M2 18C2 6 16 6 16 17V28M16 18C16 6 30 6 30 17V28',
 n:'M2 28V9M2 18C2 6 18 6 18 17V28',
 o:'M11 9C-1 9 -1 28 11 28S23 9 11 9Z',
 p:'M2 9V37M2 18.5C2 6 20 6 20 18.5C20 31 2 31 2 18.5Z',
 r:'M2 9V28M2 18Q2 9 12 9',
 s:'M16 12C14 7 3 8 3 14C3 20 16 16 16 23C16 29 5 30 2 25',
 t:'M6 2V28M2 9H10',
 u:'M18 9V28M18 18C18 31 2 31 2 20V9',
 w:'M0 9L6 28L13 11L20 28L26 9',
 y:'M1 9L10 28M18 9L7 36',
 b:'M2 0V28M2 18.5C2 6 20 6 20 18.5C20 31 2 31 2 18.5Z',
 x:'M2 9L18 28M2 28L18 9',
 '=':'M1 8H21M1 20H21','-':'M2 9H20','+':'M1 14H23M12 3V25',
 '/':'M2 28L20 0','?':'M2 6C4 -3 19 -2 19 6C19 12 11 11 11 19M11 27V28',
 '!':'M5 0V17M5 27V28','^':'M1 15L13 2L25 15','~':'M0 17Q5 6 14 14T28 10',
 '#':'M9 1L5 26M20 1L16 26M2 9H25M0 18H23',
 '$':'M19 7C18 1 2 1 2 8C2 16 20 10 20 19C20 26 4 27 1 20M11 -1V28',
 '%':'M3 28L23 0M6 0C0 0 0 11 6 11S12 0 6 0M20 17C14 17 14 28 20 28S26 17 20 17',
 '*':'M12 2V24M1 7L23 19M1 19L23 7',
 '&':'M24 28L7 12C-4 0 18 -6 15 6C13 12 1 12 1 21C1 32 21 30 23 16',
 '(':'M9 0Q-1 14 9 28',')':'M3 0Q13 14 3 28',
 '[':'M10 0H4V28H10',']':'M3 0H9V28H3',
 '{':'M12 0C3 0 10 14 2 14C10 14 3 28 12 28','}':'M2 0C11 0 4 14 12 14C4 14 11 28 2 28',
 '>':'M1 4L19 14L1 24','<':'M19 4L1 14L19 24',
 '.':'M4 14V15',',':'M5 15L3 20',':':'M4 8V9M4 23V24',';':'M5 8V9M5 22L3 27',
 '"':'M2 2V10M11 2V10',"'":'M2 2V10',
 '@':'M18 8L17 17C17 23 28 19 25 9C22 -5 0 -2 0 14Q0 28 15 27M17 12C16 4 6 8 6 15C6 21 16 21 17 12Z'
}
abc[String.fromCharCode(96)]='M3 4L7 9'
const widths={A:25,B:24,C:25,D:25,E:23,F:22,G:26,H:25,I:9,J:22,K:24,L:23,M:27,N:25,O:25,P:24,Q:25,R:24,S:24,T:24,U:25,V:25,W:33,X:25,Y:25,Z:25,a:22,b:22,c:20,d:22,e:22,f:14,g:22,h:20,i:5,k:20,l:5,m:32,n:20,o:22,p:22,r:13,s:18,t:12,u:20,w:27,x:21,y:20}
const wrap=(c,m)=>'<g transform="'+m+'">'+c+'</g>'
const move=(c,x,y,sc=1)=>wrap(c,'translate('+x+' '+y+') scale('+sc+')')
const fill=(d,c)=>'<path fill="'+c+'" fill-rule="evenodd" d="'+d+'"/>'
const stroke=(d,c,w)=>'<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round"/>'
const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
function letters(msg,x,y,h,ink,weight=4,max=1e4,centered=false){
 let size=0,content=''
 for(const ch of msg){
  if(!abc[ch])throw Error('Missing glyph '+ch)
  content+=move(stroke(abc[ch],ink,weight),size,0)
  size+=(widths[ch]||23)+6.25
 }
 const sy=h/28,sx=Math.min(max/(size-6.25),sy)
 return wrap(content,'translate('+(x-(centered?sx*(size-6.25)/2:0))+' '+y+') scale('+sx+' '+sy+')')
}
// Flat spot-colour drawings of the two brand marks and the 5 × 5 dot legends.
function wordmark(ink,i){
 const t=fill('M1 0H29V10H21V34H9V10H1Z',ink)
 +dot(39,6,6,i)+fill('M33 14H45V34H33Z',ink)
 +fill('M77 12V20H63C58 20 58 26 63 26H77V34H62C44 34 44 12 62 12Z',ink)
 +fill('M82 0H93V16H96L100 11H112L105 22L113 34H99L95 27H93V34H82Z',ink)
 +fill('M119 7H131V12H135V21H131V34H119V21H115V12H119Z',ink)
 +fill('M140 12H151V24H155V12H166V40H155V33Q140 32 140 23Z',ink)
 +fill('M171 12H186C206 12 205 34 186 34H182V41H171ZM182 19V27H185C192 27 192 19 185 19Z',ink)
 +fill('M233 27H223L233 21C226 5 204 10 204 23Q204 34 219 34H233ZM215 24C212 18 218 15 222 19Z',ink)
 return wrap(t,'translate(43 37) skewX(-20) scale(1 .97)')
}
function print(id,code,c,w,h){
 const heavy=id==='grey'
 const red=heavy?'#ed323c':c,yellow=heavy?'#ffcd4f':c,blue=heavy?'#20abef':c,green=heavy?'#50c75c':c
 function label(msg,x=14,y=51,max=w-23,middle=false,sy=15.8){
  return letters(msg,x,y,sy,c,heavy?5.4:4.18,max,middle)
 }
 function pixels(x,y,pattern,ink=c,more=ink,r=3.1,p=12.3){
  let v=''
  for(const [iy,line] of pattern.split('/').entries()){
   for(const [ix,mark] of [...line].entries())if(mark!=='-')v+=dot(x+ix*p,y+iy*p,r,mark==='2'?more:ink)
  }
  return v
 }
 if(code==='Space')return ''
 if(code==='Escape')return move(fill('M0 0H30L27 12H24L18 36H6L12 12H-3ZM34 0H43V12H55V22H43V36H31V11ZM43 36H55V47H43Z',c),24,36)
 if(code==='Enter')return wordmark(c,red)
 if(code==='Backquote' || code.startsWith('Digit') || ['Minus','Equal','BracketLeft','BracketRight','Comma','Period','Slash','Semicolon','Quote'].includes(code)){
  let pair={
   Backquote:['~',String.fromCharCode(96)],Minus:['_','-'],Equal:['+','='],BracketLeft:['{','['],BracketRight:['}',']'],Comma:['<',','],Period:['>','.'],Slash:['?','/'],Quote:['"',"'"],Semicolon:[':',';']
  }[code]
  if(!pair)pair=[')!@#$%^&*('[Number(code.slice(-1))],code.slice(-1)]
  return pair.map((char,index)=>{
   if(char==='_')return stroke('M16 27H45',c,3.5)
   if(char==='.'){return dot(20,81,3.1,c)}
   const weight=char==='@'||char==='#'?3.2:heavy?5.2:4.15
   const shift='{}[]'.includes(char)?-3:char==='1'?3:0
   return letters(char,16+shift,index?69:18,26,c,weight)
  }).join('')
 }
 if(code.startsWith('Key'))return letters(code.slice(-1),15,11,29,c,heavy?5.2:4.25)
 if(/^Numpad\d$/.test(code))return letters(code.slice(-1),15,12,28,c,heavy?5.2:4.4)
 if(code==='NumpadDecimal')return dot(21,20,3.55,c)
 if(code==='NumpadAdd')return letters('+',15,h/2-11,30,c,4.8)
 if(code==='NumpadEnter')return label('Enter',15,h/2-15,72,false,17)+pixels(19,h/2+10,'-1--1/11111')
 if(code==='Backslash')return pixels(17,20,'1/1/1/-/1/-1/--1',c,c,3.2,12.75)
 if(code==='Backspace')return pixels(18,52,'-1/1111',yellow)+label('Backspace',70,50,165)
 if(code==='Tab')return pixels(23,15,'-1/1111',blue)+pixels(23,90,'1111/--1',green)+label('Tab',20,51)
 if(code==='CapsLock')return pixels(20,39,'111/1/222/222',yellow,red)+label('Caps',60,36)+label('Lock',60,66)
 if(code.startsWith('Shift')){
  const swap=code==='ShiftRight'
  return pixels(18,34,'--1/-1-2/11-22/-1-2/-112',swap?yellow:red,swap?red:yellow)+label('Shift',82,51)
 }
 if(code.startsWith('Arrow')){
  if(code==='ArrowUp')return pixels(32,20,'1/11/1/1/1',green)
  if(code==='ArrowDown')return pixels(32,20,'1/1/1/11/1',blue)
  if(code==='ArrowLeft')return pixels(26,63,'-1/11111',yellow)
  return pixels(26,63,'---1/11111',red)
 }
 if(math.includes(code)){
  const icon=math.indexOf(code)
  const sym=[stroke('M38 70V54M38 47L62 70M62 62V47',c,5),stroke('M38 59H62',c,5)+dot(50,47,3.2,c)+dot(50,71,3.2,c),stroke('M40 69L60 49M40 49L46 55M54 63L60 69',c,5),stroke('M38 59H62',c,5)][icon]
  return pixels(25,34,'11111/1---1/1---1/1---1/11111',c,c,3.25,12.5)+sym
 }
 if(/^F\d/.test(code))return label(code,15,51,72,false,16)
 let name={Control:'Control',Alt:'Alt',Meta:'Win',ContextMenu:'Fn',PageUp:'PgUp',PageDown:'PgDn',PrintScreen:'Print',ScrollLock:'Scroll'}[code.replace(/Left|Right/,'')]||code
 return w<105?label(name,w/2,51,w-16,true,15.7):label(name,15,51,w-23,false,16)
}
async function generate(){
 const shapeCache=new Map(),prints={},specs={}
 for(const id of ids){
  const dir=path.join(__dirname,'2d','art',id)
  fs.mkdirSync(dir,{recursive:true})
  prints[id]={}
  specs[id]=[]
  for(const key of keys){
   const {code,row,w,h}=key
   const shape=code==='Space'?'space':['KeyF','KeyJ'].includes(code)?'homing':'standard'
   const ref=[w,h,row,shape].join('/')
   if(!shapeCache.has(ref))shapeCache.set(ref,createAncoreGeometry(T,{...key,shape}))
   const g=shapeCache.get(ref)
   if(g.userData.provenance!=='source-cad')throw Error('Missing CAD: '+code)
   const [x1,z1,x2,z2]=g.userData.topBounds
   const a=Math.round((x2-x1)*8.25),b=Math.round((z2-z1)*8.25)
   const style=tint(id,code),v=print(id,code,style.ink,a,b)
   let png='',art=null
   const item={...key,...style,shape,cad:g.userData.sourceModel,art:null}
   if(v){
    const wrap=content=>'<svg xmlns="http://www.w3.org/2000/svg" width="'+a*3+'" height="'+b*3+'" viewBox="0 0 '+a+' '+b+'">'+content+'</svg>'
    const svg=wrap(v)
    art=code+'.svg'
    fs.writeFileSync(path.join(dir,art),svg+'\n')
    item.art='2d/art/'+id+'/'+art
    const buffer=await sharp(Buffer.from(wrap('<rect width="100%" height="100%" fill="'+style.base+'"/>'+v))).removeAlpha().png({compressionLevel:9}).toBuffer()
    item.pngSha256=hash(buffer)
    png=buffer.toString('base64')
   }
   specs[id].push(item)
   prints[id][code]={profile:[w,h,row].join('/'),base:style.base,png}
  }
 }
 out('manifest.json',{keyCount:keys.length,units:'mm',palettes,keys:specs})
 out('print.json',prints)
 console.log('Keycaps',keys.length,'moulds',shapeCache.size)
}
generate().catch(e=>{console.error(e);process.exitCode=1})
