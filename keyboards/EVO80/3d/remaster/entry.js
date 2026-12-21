import {printAtlas} from '../../../../../src/three/duo/legends.js';
import {tuneCaps,studioLights} from '../../../../../src/three/duo/appearance.js';
import {startPet} from '../../../../../src/three/pet.js';
import {buildCase} from './case.js';
import {buildCaps} from '../../../../keycaps/EVO80-Owner-Mix/3d/model/caps.js';

startPet(async (THREE, assembly) => {
  buildCase(THREE, assembly);
  const keys = buildCaps(THREE, assembly);
  await assembly.userData.capsReady;
  // Owner artwork is independent from the full Ancore kit. Retain its
  // dye-sub alphas, gold relief and vectors; match only the lacquer pigments.
  await printAtlas(THREE,keys,'EVO80',{
    '#cf3234':'#912c42', '#c63738':'#902d42', '#f3e7de':'#e8cbd9',
    '#c5bda2':'#a89c99', '#53616b':'#64799c', '#922e27':'#86253e'
  });
  tuneCaps(THREE,keys,'EVO80');
  for(const {obj} of keys) {
    if(obj.userData.finish!=='metallic paint') continue;
    const m=obj.children[0].material;
    m.color.set(0xffffff);
    m.metalness=.58;
    m.roughness=.304;
    m.clearcoat=.5;
    m.clearcoatRoughness=.214;
    m.normalScale.setScalar(.095);
  }
  return {createLighting:studioLights,exposure:1.05,
    keys,
    pressAxis: new THREE.Vector3(0, Math.cos(7*Math.PI/180), Math.sin(7*Math.PI/180)),
    travel: 3.5,
    reflectionKey: 'Escape',
  };
});
