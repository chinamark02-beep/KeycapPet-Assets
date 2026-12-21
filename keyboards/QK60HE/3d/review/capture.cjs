// Capture the original camera fits from a QK60 HE inspect.js --inspect build.
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {createRequire} = require('node:module');
const scene = createRequire(path.resolve(__dirname, '../../../../../src/three/package.json'));
const {chromium} = scene('playwright-core');

async function capture(input, folder, manifest) {
  if (!input || !folder) throw Error('Usage: node capture.cjs inspector.html output_directory [camera-list.json]');
  const views = manifest ? JSON.parse(fs.readFileSync(manifest,'utf8')) : require('./rear-corners.json');
  fs.mkdirSync(folder, {recursive: true});
  const browser = await chromium.launch({executablePath: process.env.KEYCAPPET_BROWSER});
  try {
    const page = await browser.newPage({offline: true, viewport: {width: 900, height: 660}});
    await page.goto(pathToFileURL(path.resolve(input)).href);
    await page.waitForFunction(() => window.qkDetail, null, {timeout: 120000});
    for (const {view, camera} of views) {
      const data = await page.evaluate(f => {
        const q = window.qkDetail, T = q.THREE;
        const [w, h] = f.sensor;
        const width = f.width, height = Math.round(width * f.crop[3] / f.crop[2]);
        const camera = new T.PerspectiveCamera(f.fov, w / h, 20, 2800);
        // The stored direction points from the board toward the camera.
        camera.position.copy(q.board.localToWorld(new T.Vector3(...f.position)));
        camera.up.set(...f.up).transformDirection(q.board.matrixWorld);
        const outward = new T.Vector3(...f.direction).transformDirection(q.board.matrixWorld);
        camera.lookAt(camera.position.clone().sub(outward));
        camera.setViewOffset(w, h, ...f.crop);
        camera.updateMatrixWorld();
        q.lights(f.light);
        // Match the badge preset even on a baseline predating that preset.
        if (f.key) {
          const scale = new T.Box3().setFromObject(q.board).getSize(new T.Vector3()).x / 357;
          const lamp = q.scene.children.find(child => child.isDirectionalLight);
          lamp.position.fromArray(f.key.position).multiplyScalar(scale);
          lamp.intensity = f.key.intensity;
          q.scene.environmentRotation.y = f.key.turn;
        }
        q.renderer.setDrawingBufferSize(width, height, 1);
        q.renderer.shadowMap.needsUpdate = true;
        q.draw(camera, width, height);
        return q.renderer.domElement.toDataURL('image/png').split(',')[1];
      }, camera);
      fs.writeFileSync(path.join(folder, view), Buffer.from(data, 'base64'));
    }
  } finally {
    await browser.close();
  }
}

capture(...process.argv.slice(2)).catch(error => {
  console.error(error);
  process.exitCode = 1;
});
