// A shallow projection follows each face of the mould including the inner wall.
// Split only the CAD vertices on projection seams, retaining the supplied normals.
export function setMouldGrain(T, geometry, tileMm) {
  const p = geometry.attributes.position;
  const data = {position: [], normal: [], uv: [], uv1: []};
  const remap = new Map(), indices = [];
  const a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3();
  const src = geometry.index.array;
  for (let i = 0; i < src.length; i += 3) {
    a.fromBufferAttribute(p, src[i]);
    b.fromBufferAttribute(p, src[i + 1]).sub(a);
    c.fromBufferAttribute(p, src[i + 2]).sub(a);
    b.cross(c);
    const [nx, ny, nz] = [Math.abs(b.x), Math.abs(b.y), Math.abs(b.z)];
    const axis = ny >= nx && ny >= nz ? 1 : nx > nz ? 0 : 2;
    for (let j = 0; j < 3; j++) {
      const v = src[i + j], id = v * 3 + axis;
      if (!remap.has(id)) {
        for (const k of ['position', 'normal', 'uv']) {
          const attr = geometry.attributes[k], start = v * attr.itemSize;
          for (let n = 0; n < attr.itemSize; n++) data[k].push(attr.array[start + n]);
        }
        const x = p.getX(v), y = p.getY(v), z = p.getZ(v);
        const u = axis === 0 ? z : x, w = axis === 1 ? -z : y;
        data.uv1.push(u / tileMm, w / tileMm);
        remap.set(id, remap.size);
      }
      indices.push(remap.get(id));
    }
  }
  for (const [key, values] of Object.entries(data)) {
    geometry.setAttribute(key, new T.Float32BufferAttribute(values, key.startsWith('uv') ? 2 : 3));
  }
  geometry.setIndex(indices);
  return geometry;
}
