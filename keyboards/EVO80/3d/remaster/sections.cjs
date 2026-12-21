// Model-derived color and depth passes. No photo pixels are sampled here.
const T=require('three'),fs=require('fs'),{createCanvas}=require('@napi-rs/canvas')
const {buildCase}=require('./case.js')
const scene=new T.Scene(),body=buildCase(T,scene)
const W=960,H=405,pad=16
const sheets=createCanvas(2*W+pad,4*H+3*pad),c=sheets.getContext('2d')
c.fillStyle='#fff';c.fillRect(0,0,sheets.width,sheets.height)
function rgb(hex){return [hex>>16,(hex>>8)&255,hex&255]}
function color(m){
 const n=m.name,role=m.material.name;
 if(/gasket|cavity|reveal|perimeter|bore/.test(role+' '+n))return 0x253455
 if(/lens/.test(n))return 0xb6f1db
 if(/bar field/.test(n))return 0x91dbeb
 if(/icon field/.test(n))return 0x67b2e3
 if(/bevel|chamfer|break|polished|roll/.test(n))return 0xfd8d32
 if(/EVO |contact/.test(n))return 0xffd075
 if(/Indicator|badge/.test(n))return 0x8261ad
 if(/pocket|channel|Socket|recess|Plate/.test(role+' '+n))return 0xb680ba
 if(/Foot|Feet/.test(n))return 0x829ab4
 if(/weight|maker|Weight/.test(n))return 0xe7c582
 if(/turned under|scooped/.test(n))return 0xb883a3
 return 0xf3baba
}
function draw(idx,direction,center,span,up,range){
 const dest=new T.Vector3(...center),cam=new T.OrthographicCamera(-span/2,span/2,H/W*span/2,-H/W*span/2,1,2000);
 cam.position.set(...direction).normalize().multiplyScalar(750).add(dest)
 cam.up.set(...up);cam.lookAt(dest);cam.updateMatrixWorld(true);
 const inv=cam.matrixWorldInverse;
 const depth=new Float32Array(W*H).fill(-Infinity),ids=new Int32Array(W*H).fill(-1),palette=[]
 for(const [k,m] of body.children.entries()){
  palette[k]=rgb(color(m))
  const pos=m.geometry.attributes.position
  const tri=m.geometry.index?.array||Array.from({length:pos.count},(_,i)=>i)
  const v=Array.from({length:pos.count},(_,i)=>{
   const a=new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(inv)
   return [W/2+a.x*W/span,H/2-a.y*W/span,750+a.z]
  })
  for(let i=0;i<tri.length;i+=3){
   const [x0,y0,z0]=v[tri[i]],[x1,y1,z1]=v[tri[i+1]],[x2,y2,z2]=v[tri[i+2]]
   const det=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
   if(det>=-1e-10)continue
   const l=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),r=Math.min(W-1,Math.floor(Math.max(x0,x1,x2)))
   const t=Math.max(0,Math.ceil(Math.min(y0,y1,y2))),b=Math.min(H-1,Math.floor(Math.max(y0,y1,y2)))
   for(let y=t;y<=b;y++)for(let x=l;x<=r;x++){
     const u=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/det,v=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/det;
     if(u< -1e-8||v< -1e-8||u+v>1.0000001)continue
     const h=z0+u*(z1-z0)+v*(z2-z0),id=y*W+x;
     if(h>depth[id]){depth[id]=h;ids[id]=k}
   }
  }
 }
 const filled=c.createImageData(W,H),height=c.createImageData(W,H)
 for(let i=0;i<ids.length;i++){
  const k=ids[i],edge=i>=W&&ids[i-W]!==k||i%W>0&&ids[i-1]!==k
  const [r,g,b]=k<0?[255,255,255]:edge?[22,22,38]:palette[k]
  filled.data.set([r,g,b,255],i*4)
    let h=depth[i]
  if(k>=0&&idx<3){
   const p=new T.Vector3((i%W-W/2)*span/W,(H/2-Math.floor(i/W))*span/W,h-750).applyMatrix4(cam.matrixWorld)
   h=idx===0?(p.y-18+(p.z-68.2)*Math.tan(Math.PI*7/180))*Math.cos(Math.PI*7/180):idx===1?1.62-p.y:-60.85-p.z
  }
  const l=k<0?255:Math.round(19+211*Math.min(1,Math.max(0,(h-range[0])/(range[1]-range[0]))))
  height.data.set([l,l,l,255],i*4)
 }
 c.putImageData(filled,0,idx*(H+pad));c.putImageData(height,W+pad,idx*(H+pad))
}
draw(0,[.29,1,.51],[145,26,4],68,[0,1,0],[-.47,.15])
draw(1,[.16,-1,.21],[0,1,39.25],42,[0,0,1],[-.1,.6])
draw(2,[.18,-.18,-1],[0,8,-60],42,[0,1,0],[-2.9,.7])
draw(3,[.9,-.47,-1],[147,17,-43],124,[0,1,0],[-24,44])
fs.writeFileSync(process.argv[2]||__dirname+'/sections.png',sheets.toBuffer('image/png'))
