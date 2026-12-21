// F • revised millimetre section lofts from 01-top, 03-front, 06-SIDE, 07-14 and 21-stem.
// Frame is the switch plate's local frame. X right, Y up, Z toward the user.
// Inherits the 61 key layout, dishes and existing glyph atlas from E.
const pitch=19.05;
const rows=[
 [['Escape',1,'Esc'], ...'1234567890'.split('').map((v,i)=>['Digit'+v,1,'!@#$%^&*()'[i],v]),['Minus',1,'_','-'],['Equal',1,'+','='],['Backspace',2,'←']],
 [['Tab',1.5,'Tab'],...'QWERTYUIOP'.split('').map(v=>['Key'+v,1,v]),['BracketLeft',1,'{','['],['BracketRight',1,'}',']'],['Backslash',1.5,'|','\\']],
 [['CapsLock',1.75,'Caps Lock'],...'ASDFGHJKL'.split('').map(v=>['Key'+v,1,v]),['Semicolon',1,':',';'],['Quote',1,'"',"'"],['Enter',2.25,'Enter']],
 [['ShiftLeft',2.25,'Shift'],...'ZXCVBNM'.split('').map(v=>['Key'+v,1,v]),['Comma',1,'<',','],['Period',1,'>','.'],['Slash',1,'?','/'],['ShiftRight',2.75,'Shift']],
 [['ControlLeft',1.25,'Ctrl'],['MetaLeft',1.25,'Win'],['AltLeft',1.25,'Alt'],['Space',6.25,''],['AltRight',1.25,'Alt'],['ContextMenu',1.25,'Menu'],['ControlRight',1.25,'Ctrl'],['Fn',1.25,'Fn']]
];
// Ridge height at centre depth, slope of crown, deck width and depth, depth offset,
// transverse bowl depth. Heights are relative to plate, not to desk.
const sections=[
 [16.93,0.002,11.84,14.21,-.97,.59],
 [14.49,0.053,11.82,14.34,-.78,.61],
 [13.65,0.108,11.79,14.41,-.68,.63],
 [14.20,0.205,11.84,14.41,-.59,.61],
 [14.23,0.205,11.79,14.37,-.39,.62]
];
function profile(r,u){
 let [h,tilt,t,d,off,bowl]=sections[r];
 const ext=(u-1)*pitch,space=u>6;
 if(space){h=14.48;tilt=.044;t=12.22;d=14.41;off=-.13;bowl=0;}
 const width=t+ext;
 const height=(x,z)=>h+tilt*(z-off)-bowl*(1-Math.min(1,(2*x/width)**2))+(space?.68*(1-((z-off)*2/d)**2):0);
 return {r,u,h,tilt,width,d,off,base:18.12+ext,skirtD:18.06,space,height};
}

// The solid's upper and lower rims share X samples. This gives a ruled curved top
// and an open hollow skirt instead of a flat face spanning the dish.
function rim(w,d,r,n=4,l=1,x=0,z=0){
 const a=[],b=[];r=Math.min(r,d*.5-.001,w*.5-.001);
 const push=(X,Z)=>{a.push([x+X,z+Z]);b.unshift([x+X,z-Z])};
 for(let i=0;i<=n;i++){const q=i*Math.PI/2/n;push(w/2-r+r*Math.cos(q),d/2-r+r*Math.sin(q))}
 for(let i=1;i<l;i++)push((w/2-r)*(1-2*i/l),d/2);
 for(let i=0;i<=n;i++){const q=i*Math.PI/2/n;push(-w/2+r-r*Math.sin(q),d/2-r+r*Math.cos(q))}
 return a.concat(b);
}
class Stock{
 constructor(){this.p=[];this.i=[];this.c=[];}
 vert(x,y,z,a=1){const v=this.p.length/3;this.p.push(x,y,z);this.c.push(1,1,1,a);return v}
 ring(outline,y,a=1){return outline.map(([X,Z])=>this.vert(X,typeof y==='function'?y(X,Z):y,Z,a))}
 wall(A,B){for(let j=0;j<A.length;j++){const k=(j+1)%A.length;this.i.push(A[j],B[j],A[k],A[k],B[j],B[k])}}
 lid(R,inv=false){
   for(let i=0;i<R.length/2-1;i++){
     let a=R[i],b=R[i+1],c=R[R.length-1-i],d=R[R.length-2-i];
     this.i.push(...(inv?[a,b,c,c,b,d]:[a,c,b,c,d,b]));
   }
 }
 loft(levels,closed=true){
   const rings=levels.map(([p,y,o])=>this.ring(p,y,o));
   for(let j=1;j<rings.length;j++)this.wall(rings[j-1],rings[j]);
   if(closed){this.lid(rings[0],true);this.lid(rings.at(-1))}
   return rings;
 }
 block(x,y,z,w,h,d,r=.16,f=.045,n=3){
   f=Math.min(f,w/4,h/3,d/4,r*.8);const a=y-h/2,b=y+h/2;
   const A=rim(w-2*f,d-2*f,r-f,n,1,x,z),B=rim(w,d,r,n,1,x,z);
   this.loft([[A,a],[B,a+f],[B,b-f],[A,b]]);
   return this;
 }
 frame(x,y,z,w,h,d,t,r=.6,f=.055,n=3){
   const a=y-h/2,b=y+h/2,R=Math.max(.12,r-.68*t);
   const make=(s,c)=>rim(w-2*s,d-2*s,c,n,1,x,z);
   const P=make(0,r),I=make(t,R);
   const Q=this.loft([[make(f,r-f),a],[P,a+f],[P,b-f],[make(f,r-f),b],[make(t-f,R+f),b],[I,b-f],[I,a+f],[make(t-f,R+f),a]],false);
   this.wall(Q.at(-1),Q[0]);return this;
 }
 geometry(T,alpha=false){
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(this.p,3));
   if(alpha)g.setAttribute('color',new T.Float32BufferAttribute(this.c,4));
   g.setIndex(this.i);g.computeVertexNormals();return g;
 }
}
function cover(T,S,isModifier){
 const g=new Stock(),n=S.space?16:1,m=20,offset=3.79;
 // Space bar has an additional convex surface in the direction of typing.
 const cut=(w,d,r,o)=>{
    const loop=rim(w,d,r,5,m,0,o);
    if(n===1)return loop;
    const right=[],left=[];
    for(let j=1;j<n;j++){
       const z=(d/2-r)*(1-2*j/n);
       left.push([-w*.5,o+z]);right.push([w*.5,o-z]);
    }
    const h=loop.length/2;
    return loop.slice(0,h).concat(left,loop.slice(h),right);
 };
 const layer=(w,d,r,o,y,a)=>[cut(w,d,r,o),y,a];
 const top=(grow,drop,a)=>layer(S.width+grow*2,S.d+grow*2,1.01+grow*.72,S.off,(x,z)=>S.height(x,z)-drop,a);
 const foot=(cut,y,a)=>layer(S.base-2*cut,S.skirtD-2*cut,Math.max(.56,1.05-cut*.52),0,y,a);
 let rr=g.loft([
   foot(.16,offset,.97),foot(.046,offset+.038,.97),foot(0,offset+.15,.98),foot(.011,offset+.38,.99),
   top(.34,.38,.96),top(.27,.186,.89),top(.18,.073,.83),top(.086,.018,.77),top(0,0,.69)
 ],false);
 let cavity=g.loft([
   top(-.80,1.12,.46),top(-.68,1.28,.45),foot(1.08,offset+.29,.48),
   foot(1.075,offset+.1,.66),foot(.96,offset,.85)
 ],false);
 // Convex depth curvature uses strip subdivision on the long space bar.
 function crown(R,rev,drop,a){
   if(n===1){g.lid(R,rev);return}
   const count=R.length/2-n+1;
   let prev=R.slice(0,count);
   for(let k=1;k<=n;k++){
     const next=prev.map((v,i)=>{
       const A=R[i],B=R[R.length-n-i];
       if(k===n)return B;
       if(i===0)return R[R.length-k];
       if(i===count-1)return R[count-1+k];
       const x=g.p[A*3],z=g.p[A*3+2]*(1-k/n)+g.p[B*3+2]*k/n;
       return g.vert(x,S.height(x,z)-drop,z,a);
     });
     for(let j=1;j<prev.length;j++){
       const [v,w,q,b]=[prev[j-1],prev[j],next[j-1],next[j]];
       g.i.push(...(rev?[v,w,q,q,w,b]:[v,q,w,q,b,w]));
     }
     prev=next;
   }
 }
 crown(rr.at(-1),false,0,.70);crown(cavity[0],true,1.12,.46);g.wall(cavity.at(-1),rr[0]);
 // Depth falloff through frosted walls, plus a faint mould texture. The small
 // print patch stays separate so it never inherits this roughness or opacity.
 const uv=[];
 for(let i=0;i<g.p.length/3;i++){
   const [x,y,z]=g.p.slice(3*i,3*i+3);
   const a=4*i+3,radial=Math.min(1,(x/(S.width*.5))**2),nearRim=Math.max(0,Math.min(1,(y-offset)/(S.height(x,z)-offset)));
   const level=.61+.39*nearRim,shade=level*(1-.047*(1-radial));
   g.c[a-3]=shade;g.c[a-2]=shade;g.c[a-1]=shade;
   if(isModifier)g.c[a]=Math.min(.995,g.c[a]+.16);
   uv.push((x+y*.87)/10,(z+y*.71)/10);
 }
 const result=g.geometry(T,true);result.setAttribute('uv',new T.Float32BufferAttribute(uv,2));return result;
}
// Socket outlines and keys have compatible clearance at the stem centre.
function plus(x,z,W,T){
 const m=W/2,s=T/2;
 return [[m,s],[s,s],[s,m],[-s,m],[-s,s],[-m,s],[-m,-s],[-s,-s],[-s,-m],[s,-m],[s,-s],[m,-s]].map(([a,b])=>[x+a,z+b]);
}
function sockets(T,S,anchors){
 const g=new Stock();
 for(const x of anchors){
   const bot=6.06,top=(X,Z)=>S.height(X,Z)-1.01;
   const A=plus(x,0,4.37,1.38),B=plus(x,0,4.56,1.51);
   const disk=(r)=>A.map(([a,b])=>{const u=Math.atan2(b,a-x);return [x+r*Math.cos(u),r*Math.sin(u)]});
   const rr=g.loft([[disk(2.63),bot],[disk(2.77),bot+.14],[disk(2.77),top],[A,top],[A,bot+.18],[B,bot]],false);
   g.wall(rr.at(-1),rr[0]);
 }
 return g.geometry(T);
}
function switchSet(T){
 const clear=new Stock(),base=new Stock(),edge=new Stock(),core=new Stock(),shadow=new Stock();
 // 21-stem. The front lens and two side clips are separate from the raised central collar.
 base.block(0,.12,0,13.92,1.02,13.96,.77,.13,4);
 edge.frame(0,.59,0,14.21,.49,14.32,.48,.75,.062);
 clear.frame(0,.91,0,13.79,.71,13.84,.89,.69,.095);
 clear.frame(0,2.43,-.18,10.18,2.76,10.04,.64,1.04,.09,2);
 clear.frame(0,3.91,-.11,9.58,.37,9.64,.40,.95,.065,2);
 shadow.frame(0,1.06,0,9.34,.4,9.24,.52,.8);
 for(const s of [-1,1]){
   for(const a of [-1,1]){
     const Q=(x,w,d,r)=>rim(w,d,r,2,1,x*s,4.96*a);
     clear.loft([[Q(5.55,2.55,3.57,.24),1.14],[Q(5.37,2.14,3.13,.23),1.65],[Q(4.83,1.07,1.60,.17),3.44],[Q(4.78,.96,1.43,.14),3.55]]);
     clear.block(s*6.02,.96,a*5.4,1.51,1.18,1.79,.21);
     edge.block(s*5.86,1.71,a*5.33,.27,.3,1.61,.09);
     edge.block(s*2.72,3.75,a*4.74,.51,.63,.49,.24,.065,5);
   }
   // Two discrete clips and the small central land are visible above the plate lip.
   // Section through the hook: seating chamfer, undercut, then a sloping return.
   const F=(x,w,d,z=-.13)=>rim(w,d,.11,2,1,x*s,z);
   clear.loft([[F(5.66,1.19,6.66),1.14],[F(5.56,1.03,6.35),1.67],
               [F(5.18,.41,5.16),3.13],[F(5.13,.35,4.99),3.32]]);
   for(const a of [-1,1]){
     const z=a*2.65-.13;
     clear.loft([[F(6.46,.81,1.24,z),.97],[F(6.46,.81,1.24,z),1.55],
       [F(6.39,.91,1.21,z),1.96],[F(6.17,1.12,1.21,z),2.06],
       [F(6.05,1.02,1.20,z),2.58],[F(5.4,.74,1.12,z),3.53],[F(5.22,.57,.99,z),3.65]]);
     edge.loft([[F(6.49,.23,.91,z),2.30],[F(6.43,.23,.91,z),2.54],
                [F(5.69,.23,.86,z),3.45],[F(5.59,.20,.73,z),3.53]]);
     shadow.block(s*6.08,2.16,z-.72*a,.62,.21,.18,.05,.025,2);
     clear.block(s*6.54,1.50,z+1.08*a,.57,1.72,.33,.10,.053,2);
   }
   clear.block(s*6.42,1.84,-.13,.70,1.31,3.58,.16,.075);
   edge.block(s*6.57,2.53,-.13,.38,.23,3.55,.09,.04);
   shadow.block(s*6.1,1.71,-.13,.45,.55,3.35,.11,.035,2);
   clear.block(s*5.57,2.76,-.13,.49,.57,3.46,.08);
   edge.block(s*5.62,2.78,-.13,.32,.57,.69,.095);
   edge.block(s*6.73,1.23,-.13,.27,.33,4.17,.09);
 }
 clear.block(0,1.65,-5.73,8.45,1.67,2.09,.31,.075);
 edge.block(0,1.71,-5.79,5.08,1.84,.74,.19);
 // Curved optical window on the south edge, arch carried through the prism.
 const lens=(x)=>1.1+1.06*(1-Math.pow(x/4.06,2));
 const lip=rim(8.08,1.90,.19,3,22,0,5.86);
 clear.loft([[lip,.89],[lip,(x)=>lens(x)+.01]]);
 const strip=rim(8.08,.21,.06,2,22,0,6.79);
 edge.loft([[strip,(x)=>lens(x)-.11],[strip,lens]]);
 const arc=rim(7.94,.51,.14,2,22,0,6.39);
 shadow.loft([[arc,(x)=>lens(x)-.48],[arc,(x)=>lens(x)-.16]]);
 for(const s of [-1,1]){
   clear.block(4.05*s,1.91,6.08,1.01,2.18,1.77,.21,.09);
   edge.block(4.26*s,1.96,6.87,.44,2.07,.25,.11,.06);
   shadow.block(3.69*s,1.83,6.65,.22,1.74,.29,.08);
 }
 clear.frame(0,2.60,5.89,7.88,.94,1.87,.32,.41,.075);
 clear.block(0,2.61,5.13,7.92,.77,.51,.22);
 edge.block(0,2.41,5.08,2.20,.59,.68,.14);
 // Four shallow circular recesses terminate in the floor of the dust ring.
 core.block(0,2.5,0,8.14,4.93,8.14,.81,.09,2);
 core.frame(0,6.78,0,8.50,3.92,8.27,.63,.87,.092,2);
 const c=core.loft([[plus(0,0,4.16,1.20),4.93],[plus(0,0,4.16,1.20),8.71],[plus(0,0,3.97,.99),8.86]],false);
 for(const r of [c[0],c[2]]){
   const center=core.vert(0,r===c[0]?4.93:8.86,0);
   for(let k=0;k<r.length;k++){
     const j=(k+1)%r.length;
     if(r===c[0])core.i.push(center,r[k],r[j]);else core.i.push(center,r[j],r[k]);
   }
 }
 const relief=new Stock();
 for(const s of [-1,1])for(const a of [-1,1]){
    relief.block(s*2.2,4.976,a*2.04,1.06,.05,1.06,.526,.011,5);
    core.frame(s*2.2,5.01,a*2.04,1.27,.11,1.27,.117,.63,.026,5);
 }
 return {clear:clear.geometry(T),base:base.geometry(T),edge:edge.geometry(T),shadow:shadow.geometry(T),core:core.geometry(T),relief:relief.geometry(T)};
}

// The legends ride on a curved patch of the crown. Atlas generated in memory, no font files.
function atlas(T,cells){
 const side=256,N=8,canvas=document.createElement('canvas');
 canvas.width=canvas.height=side*N;
 const c=canvas.getContext('2d');
 for(let j=0;j<cells.length;j++){
   const {code,S,label,second}=cells[j];
   c.save();c.translate((j%N+.5)*side,(Math.floor(j/N)+.5)*side);
   const w=S.width-.4,d=S.d-.4;
   // Space only needs a compact printed mark at its left end.
   const W=S.space?13:w;
   c.scale(side/W,side/d);
   c.fillStyle=c.strokeStyle='#fffefb';c.lineCap='round';c.lineJoin='round';
   function text(str,x,z,size,weight=600){
     c.font=weight+' '+size*20+'px "Arial", sans-serif';
     c.save();c.scale(1/20,1/20);
     const M=c.measureText(str);
     c.fillText(str,x*20-M.actualBoundingBoxLeft*-1,z*20+.5*(M.actualBoundingBoxAscent-M.actualBoundingBoxDescent));
     c.restore();
   }
   const line=(p,t,fill=false)=>{
     c.lineWidth=t;c.beginPath();for(const [a,b] of p)c.lineTo(a,b);
     if(fill){c.closePath();c.fill()}else c.stroke();
   };
   const x=-W*.5+1.13;
   const arrow=(x,z,s=1)=>{
     line([[x,z],[x+s*4.15,z]],.34);line([[x,z],[x+s*1.65,z-.82],[x+s*1.3,z],[x+s*1.65,z+.82]],.17,true)
   };
   if(code==='Space'){
     c.fillStyle='#ff786c';for(let i=-1;i<=1;i++)line([[i*1.66-.86,1.43],[i*1.66-.18,-1.43],[i*1.66+.84,-1.43],[i*1.66+.16,1.43]],.12,true);
   }else if(second){
     text(label,x,-3.11,4.03);text(second,x,2.67,4.07);
   }else if(code.startsWith('Key')){
     text(label,x,-3.61,5.55);
     if('WASD'.includes(label)){c.strokeStyle='#43d4e4';line([[-3.18,4.69],[3.18,4.69]],.52)}
   }else if(code.startsWith('Shift')){
     const ox=x+2.34;
     line([[ox-1.19,2.31],[ox+1.19,2.31],[ox+1.19,.03],[ox+2.36,.03],[ox,-2.31],[ox-2.36,.03],[ox-1.19,.03],[ox-1.19,2.31]],.43);
     text(label,x+5.66,0,3.12);
   }else if(code==='Enter'){
     arrow(x,.54);line([[x+4.15,.54],[x+4.15,-1.1]],.36);text(label,x+5.38,.02,3.17);
   }else if(code==='Tab'){
     arrow(x+.05,-3.20,1);arrow(x+4.2,3.25,-1);line([[x,-4.21],[x,-2.19]],.29);line([[x+4.24,2.24],[x+4.24,4.26]],.29);
     text(label,x,-.03,3);
   }else if(code==='Backspace'){arrow(x,-.31);line([[x+4.15,-.31],[x+6.23,-.31]],.32)}
   else text(label,x,0,code==='CapsLock'?2.94:3.07);
   c.restore();
 }
 const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;
 tex.anisotropy=8;tex.name='F / stock white legends';
 return tex;
}
function ink(T,S,index){
 const nx=24,nz=S.space?12:1;
 const a=new Stock(),uv=[],w=S.space?13:S.width-.4,d=S.d-.4;
 for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){
   const x=(i/nx-.5)*w+(S.space?-S.width/2+8.24:0),z=S.off+(j/nz-.5)*d;
   const v=a.vert(x,S.height(x,z)+.034,z);
   uv.push((index%8+i/nx)/8,1-(Math.floor(index/8)+j/nz)/8);
   if(i&&j)a.i.push(v-nx-2,v-1,v,v-nx-2,v,v-nx-1);
 }
 const g=a.geometry(T);
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 return g;
}

function mould(T){
 const N=128,canvas=document.createElement('canvas');
 canvas.width=canvas.height=N;
 const c=canvas.getContext('2d'),p=c.createImageData(N,N);
 let a=1537;
 for(let i=0;i<p.data.length;i+=4){
   a=(Math.imul(a,1664525)+1013904223)>>>0;
   p.data[i]=a&255;p.data[i+1]=a>>16&255;p.data[i+2]=255;p.data[i+3]=255;
 }
 c.putImageData(p,0,0);const tex=new T.CanvasTexture(canvas);
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.name='F / frosted microstructure';return tex;
}
export function keys(THREE){
 const T=THREE,group=new T.Group(),items=[];
 group.name='F | 61 independent switches';
 const cells=[];
 rows.forEach((row,r)=>{
    let mark=-7.5;
    for(const [code,u,label,second] of row){
      const x=(mark+u/2)*pitch,z=(r-2)*pitch;
      cells.push({x,z,r,u,code,label,second,S:profile(r,u)});mark+=u;
    }
    if(mark!==7.5)throw Error('Row width mismatch');
 });
 const labelTexture=atlas(T,cells);
 const text=new T.MeshStandardMaterial({name:'F / printed legend',map:labelTexture,alphaTest:.15,roughness:.56,emissiveMap:labelTexture,emissive:0xffffff,emissiveIntensity:.56,transparent:true});
 const solid=(name,color,roughness=.4,metalness=.03,opts={})=>new T.MeshStandardMaterial({name:'F / '+name,color,roughness,metalness,...opts});
 const frosted=(name,color,amount,roughness=.36,opts={})=>new T.MeshPhysicalMaterial({
   name:'F / '+name,color,roughness,metalness:0,clearcoat:.12,clearcoatRoughness:.38,ior:1.50,
   transparent:true,opacity:amount,depthWrite:true,vertexColors:true,...opts
 });
 const grain={normalMap:mould(T),normalScale:new T.Vector2(.069,.069)};
 const mats={
   letter:frosted('frosted clear rose',0xf0e0dd,.894,.356,grain),
   modifier:frosted('frosted blush',0xffdfd9,.962,.39,grain),
   mint:frosted('frosted seafoam',0x80ddd7,.992,.36,grain),
   coral:frosted('frosted coral',0xffad97,.992,.38,grain),
   socket:solid('cap post',0xe5d9d5,.36,.01,{transparent:true,opacity:.33}),
   stem:solid('box slider',0xbcc3b8,.225),
   base:solid('lower housing',0x9faaa8,.33,.50),
   clear:frosted('polished shell',0xc9d5d3,.39,.091,{vertexColors:false,clearcoat:.87,clearcoatRoughness:.11}),
   edge:solid('lens edges',0xeef3f0,.105,.71),
   shadow:solid('housing groove',0x363937,.32,.35),
   relief:solid('blind pockets',0x80837b,.39),
   stabilizer:solid('stabilizer carriage',0xe6ddd8,.39),
   wire:solid('balancer',0xbcc1be,.21,.81)
 };
 const seat=new T.Group();seat.name='F | switch housings';group.add(seat);
 const shared=switchSet(T),geos=new Map();
 function draw(holder,name,geo,material,order=0){
    const m=new T.Mesh(geo,material);m.name=name;m.renderOrder=order;
    m.receiveShadow=!material.transparent;
    m.castShadow=!material.transparent;holder.add(m);return m;
 }
 for(const [index,cell] of cells.entries()){
   const {code,x,z,S,r,u}=cell;
   const cap=new T.Group(),stem=new T.Group(),housing=new T.Group();
   cap.name='F cap '+code;stem.name='F box '+code;housing.name='F housing '+code;
   for(const obj of [cap,stem,housing])obj.position.set(x,0,z);
   group.add(cap,stem);seat.add(housing);
   const type=code==='Escape'||code==='Fn'?'mint':code==='Enter'?'coral':u>1?'modifier':'letter';
   const key=r+'|'+u+'|'+type;
   let parts=geos.get(key);
   if(!parts){
     const span=u<2?0:S.space?50:11.94;
     parts={body:cover(T,S,type!=='letter'),socket:sockets(T,S,span?[0,-span,span]:[0])};
     if(span){
       const fixed=new Stock(),moving=new Stock(),wire=new Stock();
       for(const a of [-span,span]){
         fixed.frame(a,2.41,0,7.83,4.77,9.2,.96,.87,.14);
         fixed.block(a,.41,0,8.79,.77,10.31,.63);
         fixed.block(a,1.38,4.34,7.48,1.65,2.37,.66);
         moving.block(a,3.12,0,5.81,5.38,6.14,.87,.11);
         moving.block(a,7.19,0,4.08,3.04,1.18,.13);
         moving.block(a,7.19,0,1.18,3.04,4.08,.13);
         wire.block(a,1.71,4.53,1.04,1.04,4.32,.44,.3);
       }
       wire.block(0,1.71,6.25,2*span,1.04,1.04,.39,.33);
       parts.fixed=fixed.geometry(T);parts.moving=moving.geometry(T);parts.wire=wire.geometry(T);
     }
     geos.set(key,parts);
   }
   draw(cap,'Skirt, dish and inner return',parts.body,mats[type],5);
   draw(cap,'Stem sockets',parts.socket,mats.socket,3);
   draw(cap,'Printed crown',ink(T,S,index),text,7);
   if(code==='KeyF'||code==='KeyJ'){
     const ridge=new Stock();
     const z=S.off+4.61;
     const p=rim(3.79,.59,.285,4,12,0,z);
     ridge.loft([[p,(X,Z)=>S.height(X,Z)-.045],[p,(X,Z)=>S.height(X,Z)+.112],[rim(3.65,.44,.211,4,12,0,z),(X,Z)=>S.height(X,Z)+.21]]);
     const geom=ridge.geometry(T,true);geom.setAttribute('uv',new T.Float32BufferAttribute(ridge.p.filter((_,i)=>i%3!==1),2));
     draw(cap,'Home bump',geom,mats.letter,6);
   }
   if(parts.fixed){
     draw(housing,'Stabilizer guides',parts.fixed,mats.stabilizer);
     draw(housing,'Wire',parts.wire,mats.wire);
     draw(stem,'Satellite stems',parts.moving,mats.stem);
   }
   for(const key of ['clear','base','edge','shadow'])draw(housing,key,shared[key],mats[key],key==='clear'?2:0);
   draw(stem,'Cross and collar',shared.core,mats.stem);
   draw(stem,'Four pockets',shared.relief,mats.relief);
   items.push({code,cap,stem,housing,x,z,u,row:r});
 }
 return {group,items};
}
