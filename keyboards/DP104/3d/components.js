import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'

// Feature coordinates measured from s14 and 05/16/17, projected onto the top deck.
export function fitPanel(T,root,cfg,finish){
 const silver=finish==='silver',grey=finish==='grey'
 const g=new T.Group();root.add(g);g.name='DP104 • controls'
 const material=(name,color,metalness=.69,roughness=.33,extra={})=>{
   const mat=new T.MeshStandardMaterial({color,metalness,roughness,...extra})
   mat.name=name;return mat
 }
 const seam=material('Panel / gaskets','#141316',0,.62), glass=material('Panel / smoked diffuser','#14141a',.08,.27)
 const metal=material('Panel / control rails',grey?'#373b41':silver?'#d4b59f':'#dce9f5')
 const chrome=material('Panel / machined edge',grey?'#99969a':silver?'#d4c5b8':'#dae3ef',.85,.21)
 const frame=material('Panel / frame',grey?'#17191e':silver?'#d3c2b6':'#d3dae6',.78,.31)
 const red=material('Panel / accent',finish==='blue'?'#efbdd2':'#e3423c')
 const ivory=material('Panel / natural',grey?'#c6c7cd':silver?'#f1ede7':'#adc9e1')
 const rail=material('Panel / rail perimeter',grey?'#2b2d33':silver?'#b99987':'#bccbd7')
 const lamp=material('Dot.Glow / status','#ff6a2b',.1,.31,{emissive:'#ef3015',emissiveIntensity:1.3})
 const gap=material('Panel / small cut',grey?'#280c12':silver?'#83634a':'#7089a1',.28,.47)
 const xmat=grey?red:silver?ivory:metal
 const mk=(label,geo,mat,x,y,z)=>{
   const o=new T.Mesh(geo,mat);o.name=label;o.position.set(x,y,z);g.add(o);return o
 }
 const box=(label,m,x,y,z,w,h,d,r=.13)=>mk(label,new RoundedBoxGeometry(w,h,d,3,r),m,x,y,z)
 function path(x,z,w,d,r){
   const p=new T.Shape(),l=x-w/2,t=-z+d/2
   p.moveTo(l+r,t);p.lineTo(l+w-r,t)
   p.absarc(l+w-r,t-r,r,Math.PI/2,0,true)
   p.lineTo(l+w,t-d+r);p.absarc(l+w-r,t-d+r,r,0,-Math.PI/2,true)
   p.lineTo(l+r,t-d);p.absarc(l+r,t-d+r,r,-Math.PI/2,-Math.PI,true)
   p.lineTo(l,t-r);p.absarc(l+r,t-r,r,Math.PI,Math.PI/2,true)
   return p
 }
 function cut(p,x,z,r){
   const hole=new T.Path();hole.absarc(x,-z,r,0,2*Math.PI,false);p.holes.push(hole)
 }
 function extrude(label,p,m,y,h,bevel=.095,segments=5){
   const obj=mk(label,new T.ExtrudeGeometry(p,{depth:h-2*bevel,bevelEnabled:bevel>0,bevelThickness:bevel,bevelSize:bevel,bevelSegments:2,curveSegments:segments}),m,0,y-h+bevel,0)
   obj.rotation.x=-Math.PI/2
   return obj
 }
 const esc=cfg.openings.find(k=>k.name==='esc')
 const surround=path(esc.x,esc.z,esc.w-.68,esc.d-.62,1.48)
 surround.holes.push(path(-204.7875,-48.4,19.42,19.40,1.15))
 // A separate lip and a recessed shadow behind the five perforation rows.
 for(let i=0;i<4;i++)for(let j=0;j<5;j++)cut(surround,-191.15+.68*i,-46.67+.67*j,.217)
 extrude('Esc / drilled collar',surround,xmat,.4,1.28,.055,6)
 box('Esc / return',gap,-191.25,-1.38,-48.4,5.6,1.22,18,.34)
 for(const z of [-54.55,-42.05])box('Esc / split '+z,gap,-191.56,.402,z,6.68,.005,.074,.002)
 const navX=104.775,z=7.98
 box('Nav / curved step',rail,navX,-2.59,9.8,57.46,5.68,10.77,2.7)
 box('Nav / cove',seam,navX,-1.18,7.85,57.2,3.42,5.80,.51)
 box('Nav / cap A',metal,82.70,.52,z,12.71,.84,5.23,.29)
 box('Nav / cap B',metal,125.95,.52,z-.42,14.4,.84,4.38,.28)
 const grille=path(103.9,z,29.39,5.25,.42)
 for(let i=0;i<30;i++)for(let j=0;j<5;j++)cut(grille,90.38+.93*i,z-1.85+.93*j,.201)
 extrude('Nav / perforated bridge',grille,metal,.972,.38,.039,4)
 for(let i=0;i<2;i++){
   const x=79.02+4.71*i
   box('Nav / keyway '+i,seam,x,1.036,z,3.26,.52,3.65,.32)
   box('Nav / button '+i,i?red:ivory,x,1.58,z,2.88,1.31,3.16,.55)
   box('Nav / slit '+i,seam,129.64,.98,z-1.18+i*1.56,6,.12,1.02,.05)
   box('Nav / telltale '+i,lamp,129.64,1.088,z-1.18+i*1.56,5.48,.18,.56,.085)
 }
 const dx=176.2125,dz=-50.4
 box('Matrix / housing',seam,dx,-2.58,dz,76.93,5.18,23.18,1.34)
 let mask=path(dx,dz,76.54,22.78,1)
 mask.holes.push(path(dx,dz,73.78,19.79,.94))
 extrude('Matrix / surround',mask,frame,1.28,1.61,.146,9)
 box('Matrix / diffuser',glass,166.76,.38,dz,54.47,1.23,18.85,.50)
 // 24 by 8 LED wells behind a regular fine-pitch mask. Keep lit and unlit groups separate.
 const type=[
 ['1110','1001','1001','1001','1001','1001','1110'],
 ['1110','1001','1001','1110','1000','1000','1000'],
 ['0100','1100','0100','0100','0100','0100','1110'],
 ['0110','1001','1001','1001','1001','1001','0110'],
 ['1001','1001','1001','1111','0001','0001','0001']]
 const dots=[[],[]],pads=[[],[]],sockets=material('Dot.Glow / red pixels','#e33928',0,.38,{emissive:'#ff1501',emissiveIntensity:2})
 const low=material('Dot / idle','#323038',.12,.38)
 const aura=material('Dot / reflection','#78251e',0,.54,{emissive:'#ae1708',emissiveIntensity:.47})
 const pitch=2.035
 let lit=0
 for(let row=0;row<8;row++)for(let col=0;col<24;col++){
   const x=166.76+(col-11.5)*pitch,zz=dz+(row-3.5)*pitch
   const active=Number(row<7&&type[Math.floor(col/5)][row][col%5]==='1')
   lit+=active
   if(active)pads[1].push(new T.PlaneGeometry(1.786,1.786).rotateX(-Math.PI/2).translate(x,1.003,zz))
   for(let u=-1;u<=1;u++)for(let v=-1;v<=1;v++)dots[active].push(new T.CircleGeometry(active?.245:.168,12).rotateX(-Math.PI/2).translate(x+u*.665,1.021,zz+v*.665))
 }
 mk('Matrix / backscatter',mergeGeometries(pads[1]),aura,0,0,0)
 for(let i=0;i<2;i++){
   const o=mk(i?'Matrix / lit':'Matrix / rest',mergeGeometries(dots[i]),i?sockets:low,0,0,0)
   o.userData={cells:i?lit:192-lit,mask:'3x3',message:'DP104'}
 }
 const badgeX=203.25
 box('Matrix / cartridge',seam,badgeX,.488,dz,17.98,1.25,18.51,.62)
 box('Matrix / plaque',metal,badgeX,1.39,dz,16.57,1.11,16.66,.45)
 box('Matrix / plaque inset',rail,badgeX,1.98,dz-4.05,15.39,.11,7.68)
 for(let i=0;i<6;i++)box('Matrix / stepped cut '+i,gap,badgeX-2.58,1.953,dz+1.17+i*1.02,8.49,.027,.134,.012)
 const tri=new T.Shape()
 tri.moveTo(badgeX-7.42,-dz-1.26)
 tri.lineTo(badgeX-1.46,-dz-7.24);tri.lineTo(badgeX-7.42,-dz-7.24);tri.closePath()
 extrude('Matrix / steel triangle',tri,chrome,2.47,.55,.066)
 const disc=(name,mat,r,y,h)=>mk(name,new T.CylinderGeometry(r,r+.05,h,48),mat,badgeX+4.22,y,dz+3.63)
 disc('Matrix / encoder lip',chrome,2.39,2.072,.28)
 disc('Matrix / encoder slot',seam,2.09,2.229,.09)
 disc('Matrix / switch',red,1.91,2.454,.67)
 const relief=grey?metal:chrome
 // Raised segmented "104" and the three small milled lines at the left.
 for(let i=0;i<3;i++)box('104 / slot '+i,seam,196.62,2.053,dz-5.19+i*.946,1.22,.055,.27)
 for(const [idx,rows] of ['1110 0110 0110 0110 1111','1111 1001 1001 1001 1111','1001 1001 1111 0001 0001'].entries()){
   const shape=rows.split(' ')
   for(let y=0;y<5;y++)for(let x=0;x<4;x++)if(shape[y][x]==='1')
    box('104 / raised '+idx+'.'+x+'.'+y,relief,198.60+(idx*4.888+x)*.917,2.48,dz-6.34+y*1.035,.922,1.04,1.039,.052)
 }
}
