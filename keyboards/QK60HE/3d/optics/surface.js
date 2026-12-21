// Review pass: no light-dependent paint or manual outline over the finished image.
// One code per trimmed OCC face. In this pass alpha is a face tag, not transmission.
import * as T from 'three';
const P={outer:0xf5b9bc, crown:0xffcfd1, return:0xeaa2ac, lower:0xe3a3b7, web:0xc983a1, bevel:0xff902f,
 throat:0x9575cf, deep:0x63539d, rim:0xb496e6, foam:0x293955, engraving:0x468ca1, plate:0xc5f5e5, guide:0x8fd9d1,
 spring:0xe4a352, latch:0xffc362, fastener:0x90aabb, socket:0x415d77, gasket:0x63547e, backing:0x465384};
function range(g,k,n){
 let x0=1e4,x1=-1e4,z0=1e4,z1=-1e4,h0=1e4,h1=-1e4,d0=1e4,d1=-1e4,nx=0,ny=0,nz=0;
 const {position:p,normal:r}=g.attributes;
 for(let i=k;i<k+n;i++){
  const x=Math.abs(p.getX(i)),y=p.getY(i),z=p.getZ(i),d=23.4653-y-.096289*z;
  x0=Math.min(x0,x);x1=Math.max(x1,x);z0=Math.min(z0,z);z1=Math.max(z1,z);
  h0=Math.min(h0,y);h1=Math.max(h1,y);d0=Math.min(d0,d);d1=Math.max(d1,d);
  nx+=r.getX(i)*Math.sign(p.getX(i));ny+=r.getY(i);nz+=r.getZ(i)
 }
 return {x0,x1,h0,h1,z0,z1,d0,d1,x:(x0+x1)/2,d:(d0+d1)/2,h:(h0+h1)/2,z:(z0+z1)/2,nx:nx/n,ny:ny/n,nz:nz/n};
}
function faceTone(m,a,mark){
 const {x0,x1,h0,h1,z0,z1,d0,d1,x,d,z,h,nx,ny,nz}=a;
 const dx=x1-x0,dh=h1-h0,dz=z1-z0;
 const name=m.id,mat=m.material;
 if(mat==='silver')return P.fastener;
 if(name==='Apron_lining')return P.deep;
 if(mat==='steel'||/hex|screw|floorstud/.test(name))return P.socket;
 if(mat==='foam')return P.foam;
 if(mat==='dark'||mat==='rubber')return P.backing;
 if(name.startsWith('Mount_plate_edge'))return x0>143.85&&x<144.047?P.engraving:P.plate;
 if(mat==='opal')return P.plate;
 if(name.startsWith('Mount_'))return name.includes('support')?P.gasket:P.guide;
 if(name.includes('gasket'))return P.gasket;
 if(mat==='insert')return nx>.95?P.latch:P.spring;
 if(name.includes('cooling_plate')&&nz<-.9&&z>-57.4)return P.deep;
 if(name.includes('nameplate')||name.includes('cooling_plate'))return mark?P.bevel:P.latch;
 if(mat==='mirror')return P.deep;
 if(name==='floor_foundation'&&ny>.93&&Math.abs(h-4.53)<.1)return P.deep;
 if(name==='Apron_sill')return nz<0?P.throat:P.lower;
 if(name==='Apron_front'&&h0>4.4&&h1<10.6&&x0>117&&z1<51.8)return P.deep;
 if(name==='Apron_front'&&h0>4.4&&h1<10.6&&x0>117&&z0<51.8&&dz>3)return P.throat;
 if(m.kind==='apron'&&name!=='Apron_front'&&h0>15.98&&ny>.55&&ny<.85&&nz>.36&&dh<1.28)return P.bevel;
 if(mark)return P.bevel;
 if(m.kind==='side'){
   if(name.includes('lintel')){
     if(nx>.98&&dx<.04&&Math.abs(x-146.10)<.04)return P.web;
     if(nx>.98&&dx<.04&&Math.abs(x-146.44)<.06)return P.lower;
     if(nx>.32&&nx<.93&&dx<.56&&x>145.87)return P.bevel;
     if(nx>.96&&x>146.42)return P.outer;
     if(x0>146.65&&d0<1.0&&d1>4.3)return P.return;
     if(ny>.92&&d<.3)return P.crown;
     if(x0>145.85&&dx<.6)return P.rim;
     return P.throat;
   }
   if(name.includes('clevis')){
     if(x0>145.35&&x1<148.96&&z0>53.2&&dx>1.5&&dh<4.3&&dz<4.3)return P.throat;
     if(z1<53.7&&z0>41.2&&h1<16.1&&h0>4.7&&dx>1.0)return P.throat;
   }
   if(name.includes('hood')){
     if(z0<-53&&d0< -1.38&&d1< -1.20&&nx>.3&&ny>.48)return P.bevel;
     if(z0<-55&&dx>1.9&&nz<-.45&&dh>8)return 0xdf94a2;
     if(z0<-54&&dx<.9&&nz<-.28&&dh>9&&nx>.23)return 0xf1aeb6;
     if(Math.abs(x-147.61)<.018&&dx<.025)return P.deep;
     if(x0>148.69&&h0>9.8&&h1<26.9&&z1<-42&&nx>.3)return P.bevel;
     if(x0>147.58&&h0>9.8&&h1<26.9&&z1<-42)return P.throat;
     if(z0>-44&&z1<-27&&h0>16.5&&h1<28.8&&dx>1.2)return P.throat;
     if(x0>148.30&&nx>.37&&nx<.94&&dx<.72&&h1<29)return P.bevel;
   }
   if(ny>.91&&d<2.75)return P.crown;
   if(name.includes('clevis')&&dx<1.6&&d0<.1&&d1<.9&&nx>0.21&&ny>.28)return P.bevel;
   if(nx<-.25)return P.deep;
   if(nx<.41&&d>3&&h>3.6&&dx>1.3&&z0>-54&&z1<53)return P.throat;
   return nx>.88?P.outer:P.return;
 }
 if(name==='Apron_front'){
   if(h0>4.3&&h1<10.73&&z0>49.7&&z1<60.195)return z1<56.5?P.deep:P.throat;
   if(h0>4.0&&h1<10.92&&z0>49.6&&z1>=60.195&&dz>.5)return P.throat;
   if(nz<-.88)return P.deep;
 }
 if(name==='floor_lettered_weight'&&Math.abs(ny)<.85)return P.throat;
 if(name.startsWith('rear_type_c'))return P.fastener;
 if(name==='rear_cover'&&nz>-.45&&h>6&&h<23)return P.throat;
 if(ny>.80)return P.crown;
 return mat==='rose'?P.lower:(Math.abs(nx)>.98||Math.abs(nz)>.98||ny<-.94)?P.outer:P.return;
}
export function mapFaces(m,g){
 const tags=new Uint8Array(g.attributes.position.count*4);
 const marks=new Set(m.facets.map(q=>q[0]));let offset=0;
 for(const [j,n] of m.faces.entries()){
  const a=range(g,offset,n),tone=faceTone(m,a,marks.has(offset));
  const id=1+((j*107+m.id.charCodeAt(5)*13+m.id.length*47)%249);
  for(let k=offset;k<offset+n;k++){
   tags[k*4]=tone>>>16;tags[k*4+1]=(tone>>>8)&255;tags[k*4+2]=tone&255;tags[k*4+3]=id;
  }offset+=n;
 }
 if(offset!==g.attributes.position.count)throw Error('Bad CAD ranges '+m.id);
 return new T.BufferAttribute(tags,4,true)
}
export const stock=new T.ShaderMaterial({
 vertexShader:`attribute vec4 review; varying vec4 tint; varying vec3 n;
 void main(){tint=review;n=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec4 tint;varying vec3 n;
 void main(){vec3 a=normalize(n);float f=.975+.029*a.y-.014*abs(a.z); gl_FragColor=vec4(tint.rgb*f,tint.a);}`
});
export function keyMap(kit){
 const map=new Map(),pool=new Map();
 kit.group.traverse(o=>{
   if(!o.isMesh)return;
   const orig=o.material,key=o.name;
   if(!pool.has(key)){
     const color=({'clear':0x43c6df,'edge':0x86e5f3,'shadow':0x2d708f,'base':0x317ea4,'Stabilizer guides':0x30acb7,'Satellite stems':0x177b8d,'Stem sockets':0x37868b,'Wire':0x556993,'Four pockets':0x1e585a,'Cross and collar':0x3094ad})[key]||0x99e1ea;
     const cap=key==='Skirt, dish and inner return'||key==='Home bump',label=key==='Printed crown';
     const shade=new T.ShaderMaterial({
      defines:{KEYTOP:+cap,LABEL:+label},uniforms:{swatch:{value:new T.Color(color).convertLinearToSRGB()},atlas:{value:orig.map||null}},
      vertexShader:`varying vec3 n;varying vec2 loc;void main(){n=normal;loc=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader:`varying vec3 n;varying vec2 loc;uniform vec3 swatch;uniform sampler2D atlas;
      void main(){
       #if LABEL == 1
        if(texture2D(atlas,loc).a<.48)discard;
        gl_FragColor=vec4(1.);
       #else
        vec3 a=normalize(n);float f=.964+.046*a.y-.026*abs(a.x);
        float tag=.58;
        #if KEYTOP == 1
         tag=a.y>.655?.22:((abs(a.x)>.36&&abs(a.z)>.36)?.86:.42);
        #endif
        gl_FragColor=vec4(swatch*f,tag);
       #endif
      }`
     });
     pool.set(key,shade);
   }
   map.set(o,[orig,pool.get(key)]);
 });return map;
}
