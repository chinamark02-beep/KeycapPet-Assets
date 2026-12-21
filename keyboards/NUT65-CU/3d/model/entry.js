import {startPet} from '../../../../../src/three/pet.js';
import {buildCaps} from '../../../../keycaps/NUT65-CU-Owner-Set/3d/model/caps.js';
import {buildNutCase,RakeDeg} from './case.js';

startPet(async (THREE, assembly) => {
  buildNutCase(THREE,assembly);
  const keys = await buildCaps(THREE,assembly);
  assembly.rotation.x=THREE.MathUtils.degToRad(RakeDeg);
  return {keys,pressAxis:new THREE.Vector3(0,1,0),travel:3.6};
});
