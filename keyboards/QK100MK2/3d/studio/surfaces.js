// Independent preview content. The clock and the 5x5 glyphs are procedural.
export function texture(T,kind){
 const c=document.createElement('canvas')
 c.width=432
 c.height=792
 const g=c.getContext('2d')
 const tex=new T.CanvasTexture(c)
 tex.colorSpace=T.SRGBColorSpace
 tex.anisotropy=4
 function r(x,y,w,h,d,color){
  g.fillStyle=color;g.beginPath();g.roundRect(x,y,w,h,d);g.fill()
 }
 function line(p,color,width){
  g.lineCap=g.lineJoin='round';g.strokeStyle=color;g.lineWidth=width;g.beginPath()
  p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.stroke()
 }
 function label(s,size,x,y,c){
  g.font='bold '+size+'px Arial';g.fillStyle=c;g.textAlign='center';g.fillText(s,x,y)
 }
 const pink='#ea7898',violet='#8d83d5'
 function draw(down,mode,clock,detail=0,ttl=0,letter='Q'){
  let grad=g.createLinearGradient(0,0,160,792)
  grad.addColorStop(0,mode?'#f3f3f3':'#dceaff');grad.addColorStop(1,mode?'#e3e3e3':'#ffe4ea')
  g.fillStyle=grad;g.fillRect(0,0,432,792)
  if(mode===2){
   g.fillStyle='#fff0d6';g.fillRect(0,0,432,792)
   r(26,36,380,134,26,'#c77762')
   label(ttl?String(ttl)+' s':'60 s',68,216,125,'#fff')
   const f='#a36b50'
   for(let x of [115,317]) r(x-46,239,92,92,46,f)
   r(66,261,300,233,109,'#d39a70')
   for(let x of [161,271]) r(x,329,16,24,8,'#4e2f22')
   r(167,366,99,74,37,'#fff0d6')
   r(201,377,30,23,11,'#4e2f22')
   r(103,508,226,188,42,'#925843')
   label(ttl?letter:'GO',86,216,630,'#fff')
   label('ANIMAL MARKET',29,216,750,'#794a39')
  }else if(mode===1){
   if(detail===0){
   r(21,24,390,249,57,'#211a26')
   label(clock,78,157,118,'white');label('2.4G',43,330,205,'#ef5672')
   r(300,70,76,36,8,'#53ee98')
   line([[70,184],[70,210],[132,210],[132,181]],'#4f9fed',9)
      }else if(detail===1){
    r(126,19,180,68,29,'#211a26')
    label(clock,46,216,70,'#fff')
   }
   r(29,321,199,199,99,'#319be5')
   line([[298,401],[368,570]],pink,41);line([[254,519],[413,452]],pink,41)
   label('QwertyKeys',48,207,720,'#27202b')
  }else{
   for(let i=0;i<13;i++){
    let x=[47,374,53,355][i%4],y=41+29*i
    g.save();g.translate(x,y);g.rotate(.12*i)
    g.fillStyle=['#fea074',pink,violet,'#60d9ef'][i%4];g.beginPath()
    for(let v=0;v<10;v++){const u=v*Math.PI/5,l=v%2?6:13;g.lineTo(Math.cos(u)*l,Math.sin(u)*l)}
    g.fill();g.restore()
   }
   r(85,37,262,262,131,'#eca6c5');r(96,48,240,240,120,'#d9c3fa');r(108,60,216,216,108,'#fffbfa')
   label(clock,55,216,153,'#e65378');r(144,185,144,10,5,'#c195ca')
   line([[159,277],[184,242],[197,247],[235,209],[251,216],[237,243],[201,263],[186,260]],'#ee9ad2',9)
   r(173,230,24,19,8,'#f96ac2')
   const dy=down?15:0
   g.save();g.translate(0,dy)
   g.beginPath();g.moveTo(50,535);g.quadraticCurveTo(22,457,79,414);g.lineTo(95,344);g.lineTo(155,389)
   g.quadraticCurveTo(211,370,258,389);g.lineTo(334,337);g.lineTo(354,412);g.quadraticCurveTo(407,446,377,543)
   g.closePath();g.fillStyle='#fff';g.fill();g.strokeStyle=pink;g.lineWidth=7;g.stroke()
   for(let x of [149,274]){
    if(down) line([[x-11,460],[x,453],[x+11,460]],pink,9)
    else r(x-7,442,14,26,7,pink)
    r(x-26,472,53,17,8,'#ffdae2')
   }
   for(const x of [121,290]){g.fillStyle='#ffb5ce';g.beginPath();g.moveTo(x,414);g.lineTo(x+8,389);g.lineTo(x+23,408);g.fill()}
   line([[189,468],[201,477],[212,470],[222,477],[235,468]],pink,6)
   g.restore()
   g.save();g.transform(1,.25,-.55,1,87,508)
   r(0,14,315,102,14,'#8979cb');r(0,0,315,97,15,'#63bae6')
   for(let y=0;y<4;y++)for(let x=0;x<10;x++)r(11+30*x,8+21*y,26,17,4,(down&&x===3&&y===1)?'#ff788a':'#dbf9ff')
   g.restore()
   for(let i=0;i<2;i++){let y=(down===i+1)?541:501
    r(i*233+64,y,68,66,32,pink);r(i*233+71,y+6,54,53,25,'#fff')}
   r(33,656,79,52,24,'#eb7ba0');r(42,650,64,42,19,'#ffabb7')
   r(95,662,22,19,7,'#ef6582');r(71,637,19,19,9,'#ffb0c2')
   g.save();g.transform(1,.32,-.92,.8,228,687);r(0,0,72,89,11,violet);r(8,9,56,63,4,'#e2f3ff');r(30,75,12,10,5,'white');g.restore()
   for(let x of [98,137,172])line([[x,744],[x+8,729],[x+17,744]],violet,6)
  }
  tex.needsUpdate=true
 }
 if(kind==='screen')draw(0,0,'12:30')
 return {tex,draw}
}
const glyphs={
 A:[14,17,31,17,17],B:[30,17,30,17,30],C:[15,16,16,16,15],D:[30,17,17,17,30],E:[31,16,30,16,31],F:[31,16,30,16,16],G:[15,16,23,17,14],H:[17,17,31,17,17],I:[14,4,4,4,14],J:[15,2,2,18,12],K:[17,18,28,18,17],L:[16,16,16,16,31],M:[17,27,21,17,17],N:[17,25,21,19,17],O:[14,17,17,17,14],P:[30,17,30,16,16],Q:[14,17,17,19,15],R:[30,17,30,18,17],S:[31,16,31,1,31],T:[31,4,4,4,4],U:[17,17,17,17,14],V:[17,17,17,10,4],W:[17,17,21,27,17],X:[17,10,4,10,17],Y:[17,10,4,4,4],Z:[31,2,4,8,31],
 0:[14,19,21,25,14],1:[4,12,4,4,14],2:[14,17,6,8,31],3:[30,1,14,1,30],4:[18,18,31,2,2],5:[31,16,30,1,30],6:[14,16,30,17,14],7:[31,1,2,4,4],8:[14,17,14,17,14],9:[14,17,15,1,14],
 ArrowUp:[4,14,21,4,4],ArrowDown:[4,4,21,14,4],ArrowRight:[4,2,31,2,4],ArrowLeft:[4,8,31,8,4],Enter:[1,5,9,31,8],Space:[0,0,0,17,31],heart:[10,31,31,14,4],all:[31,31,31,31,31]}
export function glyph(code){
 return glyphs[code.replace(/^(Digit|Key|Numpad)/,'')]||glyphs.heart
}