// Browser half of stock_finish.cjs. Use the production atlas builders so
// font fitting, homing details and letter placement follow the source kits.
import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {GLTFExporter} from 'three/examples/jsm/exporters/GLTFExporter.js';
import {buildCaps as evo80} from './EVO80-Owner-Mix/3d/model/caps.js';
import {buildCaps as kick} from './Kick75-nSA/3d/model/caps.js';
import {buildCaps as nut} from './NUT65-CU-Owner-Set/3d/model/caps.js';
import {keyset} from '../keyboards/QK100MK2/3d/edition3/keys.js';
import layout from '../keyboards/QK100MK2/3d/studio/layout.json';
import colors from '../keyboards/QK100MK2/3d/perspective/colors.json';
import {applyStockFinish} from './stock_finish.js';
import {studio} from './stock_finish_review.js';

async function original(kit){
  if(kit.startsWith('DP104-')||kit.startsWith('EVO75-')){
    const src=await new GLTFLoader().loadAsync('/source.glb');
    let root=src.scene.children[0];
    if(kit.startsWith('EVO75-')){
      const tray=meshes(root).find(m=>m.userData.role==='key').parent;
      assert(tray.children.every(k=>k.userData.role==='key'),'mixed EVO75 tray');
      tray.updateWorldMatrix(true,false);
      tray.removeFromParent();
      tray.matrixWorld.decompose(tray.position,tray.quaternion,tray.scale);
      root=tray;
    }
    // Preserve original punctuation stripped from animation paths by GLTFLoader.
    root.traverse(o=>{if(o.userData.name) o.name=o.userData.name;});
    return root;
  }
  if(kit.startsWith('QK100MK2-')){
    const tint=kit.split('-')[1].toLowerCase(), config=colors[tint];
    const data=structuredClone(layout);
    if(config) for(const k of data.keys) Object.assign(k,config.keys[k.code],{bounce:tint});
    const root=keyset(T,data);
    root.rotation.x=-Math.PI/2;
    root.scale.setScalar(.001);
    return root;
  }
  const root=new T.Group();
  const builder={'EVO80-Owner-Mix':evo80,'Kick75-nSA':kick,'NUT65-CU-Owner-Set':nut}[kit];
  const keys=await builder(T,root);
  await root.userData.capsReady;
  for(const {obj,code} of keys) obj.userData.code=code;
  root.scale.setScalar(.001);
  return root;
}

function assert(test,what){
  if(!test) throw new Error(what);
}

function meshes(root){
  const result=[];
  root.traverse(o=>{if(o.isMesh) result.push(o);});
  return result;
}

// Compare decoded RGBA in the same UV convention. Saved CanvasTextures are
// vertically inverted by the exporter. GLB input is already in glTF order.
function pixels(texture){
  const {width,height}=texture.image;
  const canvas=document.createElement('canvas');
  canvas.width=width;
  canvas.height=height;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  if(texture.flipY){ctx.translate(0,height);ctx.scale(1,-1);}
  ctx.drawImage(texture.image,0,0);
  return ctx.getImageData(0,0,width,height).data;
}

function same(a,b,epsilon,label){
  assert(a.length===b.length,label+' length');
  for(let i=0;i<a.length;i++) assert(Math.abs(a[i]-b[i])<=epsilon,label);
}

function compare(source,output){
  const a=meshes(source), b=meshes(output), checkedMaps=new Map();
  assert(a.length===b.length,'mesh count');
  let triangles=0;
  source.updateMatrixWorld(true);
  output.updateMatrixWorld(true);
  a.forEach((m,i)=>{
    const dest=b[i], mat=dest.material, src=m.material;
    const label=m.name+' ';
    same(m.matrixWorld.elements,dest.matrixWorld.elements,1e-7,label+'transform');
    for(const name of ['position','normal','uv','color','uv1']){
      const before=m.geometry.attributes[name], after=dest.geometry.attributes[name];
      if(!before) continue;
      same(before.array,after.array,name==='normal'?1e-5:0,label+name);
    }
    same(m.geometry.index.array,dest.geometry.index.array,0,label+'indices');
    triangles+=m.geometry.index.count/3;
    assert(mat.roughnessMap?.channel===1&&mat.normalMap?.channel===1,label+'surface maps');
    assert(mat.userData.stockFinish===src.userData.stockFinish,label+'finish');
    assert(!!mat.map===!!src.map,label+'pigment');
    same(mat.color.toArray(),src.color.toArray(),1e-6,label+'color');
    if(src.map && checkedMaps.get(src.map)!==mat.map){
      same(pixels(src.map),pixels(mat.map),0,label+'legend RGBA');
      checkedMaps.set(src.map,mat.map);
    }
  });
  return {meshes:a.length,triangles,checkedAtlases:checkedMaps.size};
}

export async function build(kit,expected,review){
  const root=await original(kit);
  root.name=kit;
  assert(root.children.length===expected,kit+' key count '+root.children.length);
  assert(new Set(root.children.map(o=>o.userData.code)).size===expected,'key codes');
  const render=review&&studio(kit);
  if(render) await render(root,'before');
  const counts=applyStockFinish(T,kit,root.children);
  const bytes=await new GLTFExporter().parseAsync(root,{binary:true,onlyVisible:false});
  const reread=(await new GLTFLoader().parseAsync(bytes,'')).scene.children[0];
  const checks=compare(root,reread);
  if(render){
    await render(reread,'after');
    await render(reread,'reverse');
  }
  await fetch('/finished.glb',{method:'POST',body:bytes});
  return {keys:expected,counts,...checks};
}
