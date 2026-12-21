import {startPet} from '../../../../../src/three/pet.js';
import {buildCase, CASE_PITCH} from './case.js';
import {buildCaps} from '../../../../keycaps/Kick75-nSA/3d/model/caps.js';
import {prepareKickContacts} from './contact.js';
import {createKickStudio,KICK_EXPOSURE} from './studio.js';

startPet(async (THREE, assembly) => {
  buildCase(THREE, assembly);
  const keys = buildCaps(THREE, assembly);
  await assembly.userData.capsReady;
  assembly.rotation.x = THREE.MathUtils.degToRad(CASE_PITCH);
  return {keys, pressAxis: new THREE.Vector3(0, 1, 0), travel: 3,
    createLighting:createKickStudio,exposure:KICK_EXPOSURE,prepareSurfaces:prepareKickContacts};
});
