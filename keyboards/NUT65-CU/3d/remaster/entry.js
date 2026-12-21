import {printAtlas} from '../../../../../src/three/duo/legends.js';
import {tuneCaps,studioLights} from '../../../../../src/three/duo/appearance.js';
import {startPet} from '../../../../../src/three/pet.js';
import {buildCaps} from '../../../../keycaps/NUT65-CU-Owner-Set/3d/model/caps.js';
import {buildNutCase,RakeDeg} from './case.js';

startPet(async (THREE, assembly) => {
  buildNutCase(THREE,assembly);
  const keys = await buildCaps(THREE,assembly);
  assembly.rotation.x=THREE.MathUtils.degToRad(RakeDeg);
  await printAtlas(THREE,keys,'NUT65-CU');
  tuneCaps(THREE,keys,'NUT65-CU');
  return {createLighting:studioLights,exposure:1.05,keys,pressAxis:new THREE.Vector3(0,1,0),travel:3.6};
});
