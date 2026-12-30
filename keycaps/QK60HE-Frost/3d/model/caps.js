import {createAncoreGeometry} from '../../../../../src/three/ancore/geometry.js';
import kit from '../../kit.json';
import icons from '../../2d/icons.json';
import font from '../../../Kick75-nSA/2d/glyphs.json';
import finish from './frosted-pc.json';
import normalUrl from './mould-normal.png';
import roughnessUrl from './mould-roughness.png';
import {setMouldGrain} from './mould-geometry.js';

// The printed marks have their own transmission mask and keep their white
// paint above a rough refracting body, including when looking through the skirt.
function printTextures(T, key) {
  const canvas = document.createElement('canvas');
  canvas.width = Math.ceil(key.printWidth * 2);
  canvas.height = 200;
  const ctx = canvas.getContext('2d');
  ctx.scale(canvas.width / key.printWidth, 2);
  for (const [kind, value, x, y, scale, color, height = scale] of key.marks) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.translate(x, y);
    if (kind === 'stroke') {
      ctx.scale(scale, height);
      ctx.strokeStyle=color;
      ctx.lineJoin=ctx.lineCap='round';
      ctx.lineWidth=5.1;
      ctx.stroke(new Path2D(icons[value]));
    } else if (kind === 'icon') {
      ctx.scale(scale, height);
      ctx.fill(new Path2D(icons[value]), 'evenodd');
    } else {
      ctx.scale(scale / 100, height / 100);
      ctx.strokeStyle = color;
      ctx.lineJoin = 'round';
      ctx.lineWidth = 2.7;
      for (const char of value) {
        const [advance, outline] = font[char];
        if (outline) {
          const letters = new Path2D(outline);
          ctx.fill(letters);
          ctx.stroke(letters);
        }
        ctx.translate(advance, 0);
      }
    }
    ctx.restore();
  }
  const mask = document.createElement('canvas');
  mask.width = canvas.width;
  mask.height = canvas.height;
  const maskCtx = mask.getContext('2d');
  maskCtx.fillStyle = '#fff';
  maskCtx.fillRect(0, 0, mask.width, mask.height);
  maskCtx.globalCompositeOperation = 'destination-out';
  maskCtx.drawImage(canvas, 0, 0);
  maskCtx.globalCompositeOperation = 'destination-over';
  maskCtx.fillStyle = '#000';
  maskCtx.fillRect(0, 0, mask.width, mask.height);
  // The CAD skirt, return lip and interior all use the lower-left texel.
  // Light crosses these steep sections over a longer path than the crown.
  maskCtx.globalCompositeOperation = 'source-over';
  const skirt = Math.round(255 * finish.skirtTransmissionScale);
  maskCtx.fillStyle = `rgb(${skirt},${skirt},${skirt})`;
  maskCtx.fillRect(0, mask.height - 3, 3, 3);
  ctx.globalCompositeOperation = 'destination-over';
  ctx.fillStyle = kit.palette[key.color];
  ctx.fillRect(0, 0, key.printWidth, 100);
  if (key.color === 'clear') {
    ctx.resetTransform();
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = finish.clearSkirtTint;
    ctx.fillRect(0, canvas.height - 3, 3, 3);
  }
  const texture = new T.CanvasTexture(canvas), transmission = new T.CanvasTexture(mask);
  texture.colorSpace = T.SRGBColorSpace;
  texture.anisotropy = transmission.anisotropy = 4;
  return {map: texture, transmissionMap: transmission};
}

function thickness(T) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext('2d');
  const crown = Math.round(255 * finish.wallMm / finish.skirtOpticalPathMm);
  ctx.fillStyle = `rgb(${crown},${crown},${crown})`;
  ctx.fillRect(0, 0, 128, 128);
  ctx.fillStyle = '#fff';
  ctx.fillRect(0, 126, 2, 2);
  return new T.CanvasTexture(canvas);
}

// The switch is a few millimetres behind the frosted surface. Keep the
// optical footprint in millimetres when the viewer zooms or changes lenses.
function frostedTransmission(T,material) {
  // The backplate lies much farther from the mould than the top of the
  // dust guard. The guard therefore stays legible while light from the
  // sides of the switch is much more diffuse. Work in the cap's own frame
  // so the effective footprint follows the socket when viewed obliquely.
  const transmission=T.ShaderChunk.transmission_pars_fragment.replace(
    'float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );',
    `float viewDepth = -(viewMatrix * vec4(vWorldPosition, 1.)).z;
     float pxPerMm = .5 * transmissionSamplerSize.y * abs(projectionMatrix[1][1]);
     if (isPerspectiveMatrix(projectionMatrix)) pxPerMm /= max(viewDepth, .01);
     float scatter = applyIorToRoughness(roughness, ior);
     vec3 towardEye = isPerspectiveMatrix(projectionMatrix)
         ? normalize(cameraPosition - vWorldPosition) : vec3(0.,0.,1.) * mat3(viewMatrix);
     vec3 localDir = towardEye * mat3(modelMatrix);
     vec3 shell = (vWorldPosition - modelMatrix[3].xyz) * mat3(modelMatrix);
     vec2 contact = shell.xz - localDir.xz * max(0.,shell.y - 3.2) / max(.18,localDir.y);
     float radius = length(contact);
     float cavity = smoothstep(3.8, 6.2, max(abs(contact.x),abs(contact.y)));
     float lod = clamp(log2(1. + pxPerMm * mix(1.5,9.,cavity) * scatter * scatter), 0.,
                       max(0.,log2(max(transmissionSamplerSize.x,transmissionSamplerSize.y))-1.));`);
  const optics=transmission.replace(
    'return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );',
    `vec4 light = textureBicubic(transmissionSamplerMap, fragCoord.xy, lod);
     // The 5.50 mm CAD stem post is transmissive too. Three only captures
     // opaque surfaces behind the crown, so account for its extra path here.
     vec2 sampleStep = localDir.xz * .85 / max(.18,localDir.y);
     vec3 radii = vec3(length(contact - sampleStep),radius,length(contact + sampleStep));
     vec3 socket = 1. - smoothstep(vec3(2.35),vec3(3.15),radii);
     light.rgb *= exp(-.13 * dot(socket, vec3(1.)));
     return light;`);
  material.onBeforeCompile = shader=>{
    shader.fragmentShader=shader.fragmentShader
      .replace('#include <transmission_pars_fragment>',optics)
      .replace('#include <transmission_fragment>', `#include <transmission_fragment>
        // Fine bead scattering uses the same UVs and mip chain as the relief.
        float grain = texture2D(roughnessMap, vRoughnessMapUv).g - .816;
        float sparkle = smoothstep(.09,.16,grain);
        totalDiffuse *= 1. + (.57 * grain + .28 * sparkle) * min(1., 3. * material.transmission);
      `);
  };
  material.customProgramCacheKey=()=> 'qk60he-millimetre-frost-v2';
}

export async function buildCaps(T, assembly, layout) {
  const specs = new Map(kit.keys.map(key => [key.id, key]));
  const shapes = new Map();
  const loader = new T.TextureLoader();
  const thicknessMap = thickness(T);
  const [normalMap, roughnessMap] = await Promise.all([normalUrl, roughnessUrl].map(url => loader.loadAsync(url)));
  for (const map of [normalMap, roughnessMap]) {
    map.channel = 1;
    map.wrapS = map.wrapT = T.RepeatWrapping;
    map.anisotropy = 8;
  }
  return layout.map(({code, row, x, z, u}) => {
    const key = specs.get(code);
    if (!key || key.y !== row || key.w !== u) throw Error('QK60 HE physical layout mismatch: ' + code);
    const shape = [key.row, key.w, key.shape].join('/');
    if (!shapes.has(shape)) shapes.set(shape, setMouldGrain(T, createAncoreGeometry(T, key), finish.grainTileMm));
    const obj = new T.Group();
    obj.name = code;
    obj.position.set(x, 1.2, z);
    obj.userData = {code, finish: 'frosted-pc/' + key.color, widthU: key.w};
    const {roughness, normalScale} = {...finish, ...finish.byColor[key.color]};
    const material = new T.MeshPhysicalMaterial({
      name: 'Frosted PC · ' + key.color, ...printTextures(T, key),
      transmission: 1 - finish.opacityByColor[key.color], ior: finish.ior,
      thickness: finish.skirtOpticalPathMm, thicknessMap, attenuationDistance: finish.attenuationDistanceMm,
      attenuationColor: kit.palette[key.color], roughness,
      roughnessMap, normalMap, normalScale: new T.Vector2(normalScale, normalScale),
      sheen: key.color === 'clear' ? 1 : 0,
      sheenColor: finish.clearSheenColor, sheenRoughness: finish.sheenRoughness,
      metalness: finish.metalness, clearcoat: finish.clearcoat, clearcoatRoughness: finish.clearcoatRoughness,
    });
    frostedTransmission(T,material);
    const body = new T.Mesh(shapes.get(shape), material);
    body.name = code + ' · moulded PC keycap';
    body.userData.keycapShell = true;
    body.receiveShadow = true;
    obj.add(body);
    assembly.add(obj);
    return {code, obj, name: code};
  });
}
