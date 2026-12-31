import { KEY_SPECS, ATLAS_SVG, ATLAS_SIZE } from "./caps-data.js";
import { NSA_PITCH, nsaProfile, nsaTopY, createNsaGeometry } from "./nsa-profile.js";
import {applyKickGrain,createKickGrain} from './mould-grain.js';

const SCALE = NSA_PITCH/72;
const HOMING_KEYS = new Set(["KeyF","KeyJ","ArrowUp"]);
// The vector atlas stores the owner's layout and inks sampled under room
// light. Keep its paths, and fit pigment reflectance under the Kick75 studio.
const pigments={
  '#d7d5c7':'#e7e7e8', '#929084':'#bfc7c6', '#319457':'#55ba4d',
  '#1d5092':'#4078d9', '#d3a34e':'#fec700', '#727669':'#797f85',
  '#f0efe2':'#f7f7f7', '#f2f2df':'#f7f7f7', '#676354':'#74797c',
};
const studioAtlas=ATLAS_SVG.replace(/#[0-9a-f]{6}/gi,s=>pigments[s.toLowerCase()]||s);

export function profileForKickKey(key) {
  return nsaProfile(key.w/72,{
    surface: key.code === "Space" ? "convex" : "dished",
    homing: HOMING_KEYS.has(key.code),
  });
}

function remapAtlas(geometry,tile) {
  const coords = geometry.attributes.uv;
  const [left,top,width,height] = tile;
  const [atlasW,atlasH] = ATLAS_SIZE;
  for (let i=0; i<coords.count; i++) {
    const u=coords.getX(i), v=coords.getY(i);
    // Non-printing faces sample the solid tile bleed without crossing glyphs.
    const x = u<0 ? left-4 : left+u*width;
    const y = v<0 ? top-4 : top+(1-v)*height;
    coords.setXY(i,x/atlasW,1-y/atlasH);
  }
}

async function legendAtlas(THREE) {
  const image = new Image();
  image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(studioAtlas);
  await image.decode();
  const sheet = document.createElement("canvas");
  [sheet.width,sheet.height] = ATLAS_SIZE;
  sheet.getContext("2d").drawImage(image,0,0);
  const texture = new THREE.CanvasTexture(sheet);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  texture.name = "Kick75 calibrated vector legends";
  return texture;
}

function homingBar(THREE,p,material,code) {
  const radius = 0.31;
  const g = new THREE.CapsuleGeometry(radius,3.9-2*radius,5,20);
  g.rotateZ(Math.PI/2);
  g.scale(1,.72,1);
  const bar = new THREE.Mesh(g,material);
  const z = p.depth/2 - 12.8*SCALE + p.rearOffset;
  bar.position.set(0,nsaTopY(p,0,z)-.035,z);
  bar.name = code + " homing bar";
  bar.castShadow = bar.receiveShadow = true;
  return bar;
}

/** Add the 80 independently movable nSA caps in case-local millimetres. */
export function buildCaps(THREE,assembly) {
  const grain=createKickGrain(THREE);
  const caps = KEY_SPECS.map(key => {
    const p = profileForKickKey(key);
    const material = new THREE.MeshPhysicalMaterial({color:pigments[key.color]||key.color,
      roughness:.495,metalness:0,ior:1.49,specularIntensity:.78});
    material.name = key.code + " PBT";
    const geometry = createNsaGeometry(THREE,p);
    remapAtlas(geometry,key.tile);
    applyKickGrain(THREE,geometry,material,grain,p,(key.x+key.w/2)*SCALE,(key.y+key.h/2)*SCALE);
    const shell = new THREE.Mesh(geometry,material);
    shell.name = key.code + " shell";
    shell.castShadow = shell.receiveShadow = true;
    const obj = new THREE.Group();
    obj.name = key.code;
    obj.position.set((key.x + key.w/2 - 630)*SCALE, 0, (key.y + key.h/2 - 270)*SCALE);
    obj.add(shell);
    if (p.homing) {
      const barMaterial=material.clone();
      barMaterial.normalMap=null;
      obj.add(homingBar(THREE,p,barMaterial,key.code));
    }
    obj.userData = {
      code:key.code, profile:"NuPhy nSA", layoutRow:key.row, widthU:p.widthU,
      capType: p.homing ? "homing" : p.surface === "convex" ? "convex-spacebar" : "standard",
      capSurface:p.surface, dimensionsMm:{
        topWidth:p.width,topDepth:p.depth,topRadius:p.corner,
        skirtWidth:p.baseWidth,skirtDepth:p.baseDepth,skirtRadius:p.baseCorner,
        height:p.height,centreDish:p.surface === "dished" ? p.dish : 0,
        centreRise:p.surface === "convex" ? p.spaceRise : 0,
      },
      provenance:"NuPhy WOB/BOW nSA chart: uniform 5.5 mm; owner-photo plan measurements; fitted strike dish, space crown, wall transitions and interior.",
    };
    assembly.add(obj);
    return {obj,code:key.code,name:key.legend.replaceAll("\n"," ") || key.code};
  });
  const ready = legendAtlas(THREE).then(texture => {
    for (const {obj} of caps) {
      const material = obj.children[0].material;
      material.color.set(0xffffff);
      material.map = texture;
      material.needsUpdate = true;
    }
  });
  Object.defineProperty(assembly.userData,"capsReady",{value:ready,configurable:true,enumerable:false});
  return caps;
}

/** Render the selected cap directly from its vector paths at inspection resolution. */
export async function focusTexture(THREE, code) {
  const {tile}=KEY_SPECS.find(key=>key.code===code);
  const margin=6;
  const [left,top,width,height]=tile;
  const w=width+margin*2, h=height+margin*2;
  const x=left-margin, y=top-margin;
  const scale=1536/Math.max(w,h);
  const xml=studioAtlas.replace(/^<svg[^>]*>/,
    `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${Math.round(w*scale)}" height="${Math.round(h*scale)}" viewBox="${x} ${y} ${w} ${h}" preserveAspectRatio="none">`);
  const image=new Image();
  image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(xml);
  await image.decode();
  const texture=new THREE.Texture(image);
  texture.colorSpace=THREE.SRGBColorSpace;
  texture.anisotropy=4;
  texture.repeat.set(ATLAS_SIZE[0]/w,ATLAS_SIZE[1]/h);
  texture.offset.set(-x/w,-(ATLAS_SIZE[1]-y-h)/h);
  texture.needsUpdate=true;
  return texture;
}
