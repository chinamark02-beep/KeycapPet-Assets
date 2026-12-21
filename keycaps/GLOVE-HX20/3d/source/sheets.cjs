const fs=require('fs'),p=require('path'),sharp=require('sharp');
const out='outputs/HX20-EVO75', img=out+'/images/',ref='outputs/KeycapPet/library/keycaps/GLOVE-HX20/originals/',x='work/hx20/';
const catalog=JSON.parse(fs.readFileSync(out+'/layouts.json','utf8'));
const ink='#292626',code='#af372b',sub='#6d6662',paper='#f5f2ee';
let layers=[],W,H;
function page(w,h,headline,subhead,stripe){
 layers=[];W=w;H=h;
 draw(47,37,headline,47,ink,true);
 draw(49,101,subhead,26,sub);
 draw(w-48,52,stripe,25,code,true,'end');
}
function draw(x,y,txt,sz,c,b=false,align='start'){
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+Math.round(sz*1.5)+'"><text x="'+x+'" y="'+sz+'" font-family="Microsoft YaHei,Segoe UI,sans-serif" font-weight="'+(b?'bold':'normal')+'" font-size="'+sz+'" text-anchor="'+align+'" fill="'+c+'">'+txt+'</text></svg>';
 layers.push({input:Buffer.from(svg),left:0,top:y});
}
async function place(f,x,y,w,h,clip){
 let r=sharp(f);
 if(clip){const [left,top,width,height]=clip;r=r.extract({left,top,width,height})}
 layers.push({input:await r.resize(w,h,{fit:'cover'}).png().toBuffer(),left:x,top:y})
}
async function save(fname){
 await sharp({create:{width:W,height:H,channels:3,background:paper}}).composite(layers).removeAlpha().png({compressionLevel:6}).toFile(out+'/'+fname+'.png')
}
async function grid(view,lamp){
 const w=1280,h=580, gap=26, total=2*w+96+gap;
 page(total,151+(h+94)*3+23,'GLOVE   HX-20 R2     /     EVO75   阳极灰','固定 LED Alpha 与深棕空格       ·       五组 NOV 搭配与一组原配对照',(view=='typing'?'打字视角':'左前透视')+'     /     '+(lamp=='on'?'背光开启':'背光关闭'));
 for(const [idx,[i,n]] of Object.entries(catalog.variants).entries()){
  const tx=48+idx%2*(w+gap),ty=156+Math.floor(idx/2)*(h+94);
  draw(tx,ty,i,37,code,true);draw(tx+79,ty,n,34,ink,true);
  await place(img+i+'-'+view+'-'+lamp+'.png',tx,ty+62,w,h);
 }
 await save((view=='typing'?'Compare':'Studio')+(lamp=='on'?'':'-off'));
}
async function check(){
 const w=924,h=505,l=48,r=996;
 page(1968,1434,'HX-20    /    材质核对','左侧为实拍局部，右侧为 EVO75 上的 Blender 渲染。不同键盘的配列与光源有差异。','ABS      /      05');
 draw(l,157,'实拍  07 PNG     ·     通电时的点阵与红窗',27,code,true);
 draw(r,157,'第 5 轮试片     ·     背光开启',27,ink,true);
 await place(x+'alpha/crop.png',l,213,w,h,[156,53,868,475]);
 await place(x+'t5/images/01-qa-on.png',r,213,w,h,[258,350,1570,861]);
 draw(l,753,'实拍  03 JPG     ·     暗窗与半透回车',27,code,true);
 draw(r,753,'01   实拍混搭     ·     背光关闭',27,ink,true);
 await place(ref+'GLOVE HX20 (3).jpg',l,809,w,h,[173,303,736,402]);
 await place(img+'01-enter-off.png',r,809,w,h,[274,344,1034,566]);
 draw(l,1344,'8 颗深棕键面取样的 RGB 中位数',26,sub);
 draw(r,1344,'实拍  100 / 85 / 78       首轮  118 / 104 / 98       第 5 轮  98 / 85 / 78',25,ink,true);
 await save('Photo-check');
}
async function power(){
 page(2072,930,'HX-20    /    同一机位开关背光','01   实拍混搭      ·      白色点阵为丝印，灯光从键冠下沿与前壁的小窗透出。','EVO75    /    阳极灰');
 for(const [j,v] of ['off','on'].entries()){
  const xx=48+1000*j;
  draw(xx,160,j?'开启背光':'关闭背光',30,j?code:ink,true);
  await place(img+'01-macro-'+v+'.png',xx,220,976,664,[314,287,1194,812]);
 }
 await save('Light');
}
async function steps(){
 page(2218,775,'HX-20    /    五轮材质试片','8 颗深棕键面取样，数值为 RGB 中位数。灯光、反射与颜料共同决定图中的颜色。','LED   /   ALPHA');
 const data=JSON.parse(fs.readFileSync(x+'metrics.json'));
 for(let i=0;i<5;i++){
  let a=48+426*i, f=x+'t'+(i+1)+'/images/01-qa-on.png',z=(await sharp(f).metadata()).width/1900;
  draw(a,164,'0'+(i+1)+'     '+['初始材质','侧壁阴影','红窗与内栅','ABS 反光','最终配色'][i],26,i==4?code:ink,true);
  await place(f,a,221,414,420,[288,360,573,583].map(u=>Math.round(u*z)));
  draw(a,668,data['t'+(i+1)+'on']['alpha.top'].join('  /  '),27,ink,true);
 }
 draw(48,724,'参考照片的同组取样为 100 / 85 / 78。',22,sub);
 await save('Iterations');
}
(async()=>{if(process.argv[2]==='grid'){for (let v of ['typing','left'])for (let l of ['on','off'])await grid(v,l)}else{await check();await power();await steps()}})().catch(e=>{console.error(e);process.exitCode=1})
