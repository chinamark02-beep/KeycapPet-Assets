import { ATLAS_SIZE, ATLAS_SVG, KEY_SPECS } from "./caps-data.js";

import { CHERRY_PITCH, cherryProfile, cherryTopPoint, createCherryGeometry } from "../../../../../src/three/cherry-profile.js";
import { applyPbtGrain, createPbtGrain } from "../../../../../src/three/pbt-grain.js";
import spiral from "../../2d/esc-spiral.json";

const CASE_ANGLE = 7 * Math.PI/180;
const COS_ANGLE = Math.cos(CASE_ANGLE);
const SKIRT_BELOW_DECK = 1.45;
const EVO_ROWS = ["R1", "R1", "R2", "R3", "R4", "R4"];

// The owner's finish map marks the ivory alphas as bare matte plastic.
// Dye-sublimated legends share the surrounding surface; ink lives in base colour.
const DYE_SUB_PBT = {
  metalness: 0, roughness: 0.90, ior: 1.5, specularIntensity: 0.85, clearcoat: 0,
};
const METALLIC_PAINT = {
  // Conductive pigment tints the wider base reflection. The binder adds a
  // distinct, neutral highlight over it as a softbox crosses the cap.
  metalness: 0.59, roughness: 0.32, clearcoat: 0.44, clearcoatRoughness: 0.24,
};

export function profileForEvoKey(key) {
  const row = EVO_ROWS[key.row];
  const widthU = key.w/72;
  if (key.code === "Space") return cherryProfile(row, widthU, {surface:"convex"});
  if (key.code === "KeyF" || key.code === "KeyJ") return cherryProfile(row,widthU,{homing:true});
  return cherryProfile(row, widthU);
}

function remapLegendUV(geometry, tile) {
  const [x,y,width,height] = tile;
  const [atlasWidth,atlasHeight] = ATLAS_SIZE;
  const uv = geometry.attributes.uv;
  for (let i=0; i<uv.count; i++) {
    const u = (x + uv.getX(i)*width)/atlasWidth;
    const v = 1-(y+(1-uv.getY(i))*height)/atlasHeight;
    uv.setXY(i,u,v);
  }
}

function embossedCrown(THREE, p, gold) {
  // Fit the insert to the existing CAD R1 crown and preserve the shell.
  const w = p.width * 0.89, d = p.depth * 0.87;
  const g = new THREE.PlaneGeometry(w, d, 224, 224);
  g.rotateX(-Math.PI / 2);
  const pos = g.attributes.position;
  const relief = new Float32Array(pos.count);
  const turn = Math.PI*2, pitch = d*spiral.pitch, halfWidth = d*spiral.width*.5;
  const start = spiral.startAngleDegrees * Math.PI/180;
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    const z = pos.getZ(i);
    // Rounded rectangular plaque. Compress the last few corner vertices
    // inside the corner arc. The raised thread ends just inside the rim.
    const corner = 0.70;
    const rim = Math.max(0, Math.abs(z) - d/2 + corner);
    const half = w / 2 - corner + Math.sqrt(Math.max(0, corner*corner - rim*rim));
    x *= half / (w/2);
    const dx=x-w*(spiral.centerX-.5), dz=z-d*(spiral.centerY-.5);
    const radius=Math.hypot(dx,dz);
    const angle=((Math.atan2(dz,dx)-start)%turn+turn)%turn;
    const phase=radius/pitch-angle/turn;
    const winding=Math.max(0,Math.round(phase));
    // r = pitch * (theta / tau + winding). The phase changes continuously
    // across a turn, unlike a field of nested circular rings.
    const offset=pitch*(phase-winding);
    const distance=Math.min(Math.abs(offset),radius);
    const radial = Math.min(distance/halfWidth,1);
    // Rounded arch with zero slope at its foot and crest. Fade into the
    // perimeter so the outer windings have closed shoulders at the rim.
    const distanceToRim = Math.min(half-Math.abs(x),d*.5-Math.abs(z));
    const edge = Math.min(1,Math.max(0,distanceToRim/.22));
    relief[i] = spiral.reliefHeightMillimeters * .5*(1+Math.cos(Math.PI*radial))
      * edge*edge*(3-2*edge);
    const strikeFace = cherryTopPoint(p,x,z);
    pos.setXYZ(i,x,strikeFace.y+.065+relief[i],strikeFace.z);
  }
  g.computeVertexNormals();
  g.setAttribute('relief',new THREE.BufferAttribute(relief,1));
  // The thread and backing share the same conductor. Its highlight and
  // shadow come from these normals and the studio rig, with no dark ink.
  const insert = new THREE.Mesh(g, gold);
  insert.name = "Escape embossed gold spiral";
  insert.castShadow = true;
  insert.receiveShadow = true;
  return insert;
}

async function makeAtlas(THREE) {
  const image = new Image();
  // Data URI also works when the validation viewer is opened as a local file.
  image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(ATLAS_SVG);
  await image.decode();
  const canvas = document.createElement("canvas");
  [canvas.width, canvas.height] = ATLAS_SIZE;
  canvas.getContext("2d").drawImage(image, 0, 0);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  map.name = "EVO80 original vector legend atlas";
  return map;
}

export function buildCaps(THREE, scene) {
  const grain = createPbtGrain(THREE);
  const caps = KEY_SPECS.map(key => {
    const p = profileForEvoKey(key);
    const matte = key.cap === "ivory";
    const plated = key.cap === 'gold';
    const material = plated ? new THREE.MeshStandardMaterial({
      color: new THREE.Color().setRGB(0.98, 0.72, 0.255), metalness: 1, roughness: 0.235,
    }) : new THREE.MeshPhysicalMaterial({
      color: key.color, ...(matte ? DYE_SUB_PBT : METALLIC_PAINT),
    });
    const finish = plated ? 'gold plated' : matte ? 'matte PBT' : 'metallic paint';
    material.name = key.code + ' / ' + finish;
    const geometry = createCherryGeometry(THREE,p);
    remapLegendUV(geometry,key.tile);
    if (matte) applyPbtGrain(THREE, geometry, material, grain, p, key.code);
    const body = new THREE.Mesh(geometry, material);
    body.castShadow = true;
    body.receiveShadow = true;
    body.name = key.code + " cap";
    const obj = new THREE.Group();
    const x = (key.x + key.w/2 - 679) * CHERRY_PITCH / 72;
    const z = (key.y + key.h/2 - 239.5) * CHERRY_PITCH / 70 * COS_ANGLE;
    const deck = 18 + Math.tan(CASE_ANGLE) * (68.2 - z);
    obj.name = key.code;
    obj.rotation.x = CASE_ANGLE;
    obj.position.set(x, deck-SKIRT_BELOW_DECK*COS_ANGLE, z-SKIRT_BELOW_DECK*Math.sin(CASE_ANGLE));
    obj.add(body);
    if (plated) obj.add(embossedCrown(THREE, p, material));
    obj.userData.code = key.code;
    obj.userData.matrix = key.matrix;
    obj.userData.cherryRow = p.row;
    obj.userData.widthU = p.widthU;
    obj.userData.capType = key.code === "Escape" ? "embossed-novelty" :
      key.code === "Space" ? "convex-spacebar" : "cylindrical";
    obj.userData.capSurface = p.surface;
    obj.userData.sourceModel = p.sourceModel;
    obj.userData.provenance = p.provenance;
    obj.userData.finish = finish;
    scene.add(obj);
    return {obj, code: key.code, name: key.label?.replaceAll("\n"," ") || key.code};
  });
  // Keep transient browser objects out of scene.userData during glTF export.
  const ready = makeAtlas(THREE).then(map => {
    for (const {obj} of caps) {
      // All surfaces of the plated key reflect gold, including the skirt,
      // underside, stem and spiral. Its relief needs no printed atlas.
      if (obj.userData.finish === 'gold plated') continue;
      const material = obj.children[0].material;
      material.color.set(0xffffff);
      material.map = map;
      material.needsUpdate = true;
    }
  });
  Object.defineProperty(scene.userData, "capsReady", {
    value: ready, configurable: true, enumerable: false,
  });
  return caps;
}
