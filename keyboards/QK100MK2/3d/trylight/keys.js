import {keyset as fit} from '../edition3/keys.js'
import {unzlibSync} from 'three/addons/libs/fflate.module.js'
import maps from './textures.json'
import spec from './map.json'

function pixels(tile){
 const raw=unzlibSync(Uint8Array.from(atob(tile.data),c=>c.charCodeAt(0)))
 return new Uint8ClampedArray(raw.buffer,raw.byteOffset,raw.byteLength)
}
// Caps retain the Mk2's tested socket, shell and row contours. Print & lacquer
// data come from the library GLB. Remap only the inside of its 1/32 UV gutter.
export function keyset(T,layout){
 const set=fit(T,layout)
 set.name='QK100 Mk2 · Ancore Light'
 const source=set.children[0].children[0].material
 const tex=source.map,c=tex.image.getContext('2d')
 const tile=document.createElement('canvas')
 const m=spec.lacquer
 const grain=new T.DataTexture(new Uint8Array(pixels(maps[0]).buffer),maps[0].w,maps[0].h)
 grain.wrapS=grain.wrapT=T.RepeatWrapping
 grain.magFilter=T.LinearFilter;grain.minFilter=T.LinearMipMapLinearFilter
 grain.generateMipmaps=true;grain.channel=1;grain.needsUpdate=true
 const paint=new T.MeshPhysicalMaterial({map:tex,roughnessMap:grain,metalnessMap:grain,
  roughness:m.roughness,metalness:m.metalness,clearcoat:m.clearcoat,clearcoatRoughness:m.clearcoatRoughness,
  vertexColors:true,envMapIntensity:1.33})
 paint.name='Ancore Light · metallic lacquer'
 tex.name='Ancore Light · transferred GLB prints'
 c.setTransform(tex.image.width/420,0,0,tex.image.height/136,0,0)
 c.fillStyle='#e7cfd4';c.fillRect(0,0,420,136);c.imageSmoothingQuality='high'
 for(const part of set.children){
  const k=part.userData,sourceCap=spec.links[k.code],mesh=part.children[0],g=mesh.geometry
  k.libraryId=sourceCap.id
  const w=k.u*19.05,h=k.v*19.05
  c.fillStyle=sourceCap.paint;c.fillRect(k.x-w/2,k.y-h/2,w,h)
  const detail=maps[sourceCap.texture]
  if(detail){
   tile.width=detail.w;tile.height=detail.h
   tile.getContext('2d').putImageData(new ImageData(pixels(detail),detail.w,detail.h),0,0)
   const width=[11.93,11.93,12.17,12.19,12.19,12.19][k.row]+19.05*(k.u-1)
   const length=k.v===2?(k.row===2?33.45:33.27):[14.46,14.46,14.47,14.54,14.32,14.32][k.row]
   const offset=k.v===2?(k.row===2?1.54:1.67):[1.44,1.44,1.50,1.52,1.63,1.63][k.row]
   c.drawImage(tile,detail.w/32,detail.h/32,detail.w*30/32,detail.h*30/32,k.x-width/2,k.y-offset-length/2,width,length)
  }
  const p=g.attributes.position,uv=new Float32Array(p.count*2)
  for(let i=0;i<p.count;i++){
   uv[i*2]=(p.getX(i)+.36*p.getZ(i))/m.grainTileMm
   uv[i*2+1]=(-p.getY(i)+.83*p.getZ(i))/m.grainTileMm
  }
  g.setAttribute('uv1',new T.BufferAttribute(uv,2))
  mesh.material=paint
 }
 tex.needsUpdate=true;source.dispose()
 paint.onBeforeCompile=s=>{
  s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 an=inverseTransformDirection(normal,viewMatrix);
    vec3 ar=inverseTransformDirection(reflect(-geometryViewDir,normal),viewMatrix);
    float top=smoothstep(.47,.89,an.z);
    float lobe=pow(max(0.,dot(ar,normalize(vec3(-.58,.33,.82)))),22.);
    float kicker=pow(max(0.,dot(ar,normalize(vec3(.36,.36,.89)))),19.);
    vec3 coat=(.16+.43*lobe+.26*kicker)*diffuseColor.rgb;
    outgoingLight=outgoingLight+coat*(.69+.31*top)+vec3(.045,.04,.041)*(lobe+kicker);
    outgoingLight*=mix(1.0,1.31,smoothstep(.7,.96,-an.y));
    float high=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b));
    if(high>.535)outgoingLight*=(.535+.416*(1.-exp(-max(0.,high-.535)/.507)))/high;
    #include <opaque_fragment>`)
 }
 return set
}