import {startPet} from '../../../../../src/three/pet.js';
import {buildCase} from './case.js';
import {buildCaps} from '../../../../keycaps/EVO80-Owner-Mix/3d/model/caps.js';

startPet(async (THREE, assembly) => {
  buildCase(THREE, assembly);
  const keys = buildCaps(THREE, assembly);
  await assembly.userData.capsReady;
  return {
    keys,
    pressAxis: new THREE.Vector3(0, Math.cos(7*Math.PI/180), Math.sin(7*Math.PI/180)),
    travel: 3.5,
    reflectionKey: 'Escape',
  };
});
