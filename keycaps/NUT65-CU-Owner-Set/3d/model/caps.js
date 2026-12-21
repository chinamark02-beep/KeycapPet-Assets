import {cherryProfile,createCherryGeometry} from '../../../../../src/three/cherry-profile.js';
import atlas from './art-data.js';

const pitch = 19.05;
const scale = pitch / 90;
const centreX = 751;
const xMM = x => (x-centreX)*scale;
const zMM = y => (y-242)*pitch/84;
const rows = ['R1','R2','R3','R4','R4'];

export async function buildCaps(THREE, assembly) {
  const image=new Image();
  image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(atlas.svg);
  await image.decode();
  const sheet=document.createElement('canvas');
  sheet.width=atlas.width; sheet.height=atlas.height;
  sheet.getContext('2d').drawImage(image,0,0);
  const map=new THREE.CanvasTexture(sheet);
  map.colorSpace=THREE.SRGBColorSpace;
  map.anisotropy=4;
  const keys=atlas.keys.map(key=>{
    const profile=cherryProfile(rows[key.row],key.u,{
      surface:key.code==='Space'?'convex':'cylindrical',homing:['KeyF','KeyJ'].includes(key.code)
    });
    const geometry=createCherryGeometry(THREE,profile);
    const uv=geometry.attributes.uv, positions=geometry.attributes.position;
    const [left,top,w,h]=key.tile;
    for(let i=0;i<uv.count;i++){
      const u=uv.getX(i),v=uv.getY(i);
      if(u===0 && v===0){
        const wallU=THREE.MathUtils.clamp(.5+positions.getX(i)/(pitch*key.u),0,1);
        uv.setXY(i,(left+wallU*w)/atlas.width,1-(top-3)/atlas.height);
      }else uv.setXY(i,(left+u*w)/atlas.width,1-(top+(1-v)*h)/atlas.height);
    }
    const material=new THREE.MeshStandardMaterial({map,color:0xffffff,metalness:0,roughness:.83});
    const body=new THREE.Mesh(geometry,material);
    body.castShadow=body.receiveShadow=true;
    const obj=new THREE.Group();
    obj.add(body);
    obj.name=key.code;
    obj.position.set(xMM(key.x+key.w/2),.35,zMM(27+(key.row+.5)*84));
    assembly.add(obj);
    return {code:key.code,obj};
  });
  return keys;
}
