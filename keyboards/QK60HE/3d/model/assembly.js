import {buildCase, PITCH_ANGLE} from './case.js';
import {fitSwitches} from './switches.js';
import {buildCaps} from '../../../../keycaps/QK60HE-Frost/3d/model/caps.js';
import arrangement from '../builds/stock-frost/layout.json';
import {createPetLighting} from '../../../../../src/three/pet-light.js';
import {fitStudioReflections,createFrameStudio} from './surface.js';

// Three broad reflectors give the milky plastic and the bare metal plate
// different reflections as the camera moves around the physical objects.
const room = {
  typing: {env:.46,turn:.35,key:1.22,pos:[-135,325,168],panels:[1.5,1.25,.24]},
  front:  {env:.43,turn:.23,key:1.13,pos:[-172,320,122],panels:[1.4,1.25,.20]},
  left:   {env:.35,turn:.49,key:1.40,pos:[-195,190,-178],panels:[.82,1.25,.21]},
  badge:  {env:.35,turn:2.20,key:1.68,pos:[119,293,-74],panels:[.82,1.25,.21]},
  top:    {env:.45,turn:.48,key:1.12,pos:[-150,315,44],panels:[.95,1.75,.18]},
  rear:   {env:.65,turn:.53,key:1.71,pos:[-150,-188,-144],panels:[.61,1.35,.115],studio:true},
  backPanel:{env:.48,turn:.2,key:1.05,pos:[125,182,-174],panels:[.85,2.1,.48]},
  rightFront:{env:.44,turn:.29,key:1.14,pos:[152,215,205],panels:[1.1,1.45,.25]},
  grazeFront:{env:.27,turn:.18,key:1.9,pos:[-282,83,69],panels:[.85,.55,.12]},
  grazeDeck:{env:.31,turn:.30,key:1.76,pos:[-202,66,-94],panels:[.72,.8,.12]},
  grazeSide:{env:.30,turn:.56,key:1.85,pos:[-58,69,-225],panels:[.65,1.0,.12]},
  grazeBack:{env:.27,turn:.18,key:1.8,pos:[241,67,-72],panels:[.55,1.15,.18]},
  grazeBase:{env:.55,turn:-.38,key:1.65,pos:[-240,-96,53],panels:[.5,.65,.075],studio:true},
  free:   {env:.52,turn:.43,key:1.34,pos:[-150,312,85],panels:[1.4,1.55,.50]},
};

export async function buildQK60HE(THREE, assembly) {
  const layout=arrangement.keys.map(k=>({...k,x:k.centerXmm,z:k.centerZmm}));
  await buildCase(THREE,assembly,layout);
  fitStudioReflections(THREE,assembly);
  const keys=await buildCaps(THREE,assembly,layout);
  fitSwitches(THREE,assembly,keys,layout);
  assembly.rotation.x=PITCH_ANGLE;
  return {
    keys, travel:3.4, pressAxis:new THREE.Vector3(0,1,0),
    createLighting:(T,renderer,scene,size)=>createPetLighting(T,renderer,scene,size,room,createFrameStudio),
    viewPresets:{
      front:{direction:[.17,.57,1.35],rollDegrees:-2},
      left:{direction:[-1.48,.43,.62],rollDegrees:4},
      rear:{direction:[.28,-.82,-1.06],rollDegrees:8}
    }
  };
}
